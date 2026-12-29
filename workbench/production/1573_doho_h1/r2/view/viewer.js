import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { inspectModel,fitZoom } from './framing.mjs';

const $=id=>document.getElementById(id);
const rendererCanvas=$('model'), mount=$('viewport');
const status=$('notice'), group=$('models'), switches=[...group.children];
const presetButtons=[...$('views').children];
const number=new Intl.NumberFormat('ko-KR');
const labels={guard:'방어',hit:'피격',die:'사망',cast:'시전',attack2:'베기 2',attack3:'베기 3',attack4:'베기 4',kick_spin:'회전 차기',skill_leap:'도약',skill_strike:'내려베기',skill_thrust:'찌르기',skill_whirl:'회전베기',idle_out:'대기 종료',idle:'대기',walk:'걷기',run:'달리기',attack:'베기',relaxed:'자연 자세',breath:'호흡',showcase:'원화 자세',turntable:'한 바퀴',pose:'자세'};
const scene=new THREE.Scene();
const camera=new THREE.OrthographicCamera(-1,1,1,-1,.01,50);
const models=switches.map(()=>({}));
let renderer,controls,modelId=-1,active=null,loading=0,view=0,ratio=1,aspect=1,playing=false;
let drawing=false,stamp=null,style='normal';

function message(text='',error=false){
  status.hidden=!text;
  status.textContent=text;
  status.classList.toggle('error',error);
}
function report(error){
  console.error(error);
  message('화면을 표시하지 못했습니다.\n'+String(error.message||error).slice(0,220),true);
}
function pressed(el,on){
  el.setAttribute('aria-pressed',String(!!on));
}
function manual(){
  for(const btn of presetButtons)pressed(btn,false);
}
function decode(text){
  const raw=atob(text),a=new Uint8Array(raw.length);
  for(let k=0;k<raw.length;k++)a[k]=raw.charCodeAt(k);
  return a;
}
function binary(index){
  const holder=models[index];
  if(!holder.blob){
    const b=$('binary'+index), data=decode(b.textContent.trim());
    holder.blob=new Blob([data],{type:'model/gltf-binary'});
    holder.href=URL.createObjectURL(holder.blob);
    holder.name=b.dataset.name;
    b.textContent='';
  }
  return holder;
}
function saveURL(index){
  const target=$('save'),model=binary(index);
  target.href=model.href;
  target.download=model.name;
}
async function parseModel(entry){
  const bytes=await entry.blob.arrayBuffer();
  const data=await new GLTFLoader().parseAsync(bytes,'');
  const root=data.scene;
  const bounds=inspectModel(root);
  const posed=!data.animations.length;
  // 동일한 구도의 부위별 카메라. 중립 모델은 T자에서 손이 향하는 쪽으로 본다.
  const close=(x,y,z,yaw,pitch,w,h)=>{
    const front=new THREE.Vector3().setFromSphericalCoords(1,Math.PI/2-pitch*Math.PI/180,yaw*Math.PI/180);
    bounds.views.push({front,center:new THREE.Vector3(x,y,z),width:w,height:h});
  };
  if(posed){
    close(.237,1.247,.069,9,4,.46,.49);
    close(-.294,1.410,.141,4,10,.205,.144);
    close(.143,1.043,.136,8,6,.207,.164);
  }else{
    close(.298,1.288,0,15,3,.419,.51);
    close(-.583,1.346,0,-38,17,.206,.16);
    close(.583,1.346,0,38,17,.206,.16);
  }
  close(0,.435,.03,7,6,posed?.73:.622,.454);
  close(0,.174,.04,10,7,posed?.861:.607,.392);
  const animations=data.animations;
  const mixer=animations.length ? new THREE.AnimationMixer(root) : null;
  const original=bounds.parts.map(o=>o.material);
  const palette=new Map();
  function unlit(m){
    if(!palette.has(m))palette.set(m,new THREE.MeshBasicMaterial({
      color:m.color??0xffffff,map:m.map,alphaMap:m.alphaMap,vertexColors:m.vertexColors,
      side:m.side,transparent:m.transparent,opacity:m.opacity,alphaTest:m.alphaTest
    }));
    return palette.get(m);
  }
  const raw=original.map(m=>Array.isArray(m)?m.map(unlit):unlit(m));
  const lines=new THREE.MeshBasicMaterial({color:0xf2d19f,wireframe:true,side:THREE.DoubleSide});
  return Object.assign(entry,{root,bounds,animations,mixer,original,raw,lines});
}
function appearance(kind){
  style=kind;
  pressed($('lines'),kind==='wire');
  pressed($('flat'),kind==='flat');
  mount.classList.toggle('lines',kind==='wire');
  if(!active)return;
  const m=active;
  m.bounds.parts.forEach((item,i)=>{
    item.material=kind==='wire'?m.lines:(kind==='flat'?m.raw[i]:m.original[i]);
  });
  draw();
}
function motionMargin(){
  if(view===1 || Number($('clips').value)<0)return 1;
  return view===4 || view===2 ? .81 : .91;
}
function chooseMotion(){
  if(!active)return;
  const clip=active.animations[Number($('clips').value)];
  if(active.mixer){
    active.mixer.stopAllAction();
    if(clip){active.mixer.clipAction(clip).reset().play();active.mixer.update(0)}
  }
  if(clip && view>=5)preset(0);
  playing=!!clip;
  applyBounds();
  $('pause').disabled=!clip;
  $('pause').textContent=playing?'일시정지':'재생';
  stamp=null;draw();
}
function motions(){
  $('motion').hidden=!active.animations.length;
  const selector=$('clips');
  selector.replaceChildren(new Option('기본 자세','-1'));
  active.animations.forEach((clip,i)=>{
    const label=labels[clip.name.toLowerCase()]??(clip.name||('동작 '+(i+1)));
    selector.add(new Option(label,String(i)));
  });
  selector.value='-1';
  chooseMotion();
}
async function select(index){
  const id=++loading;
  message('도호를 불러오고 있습니다');
  saveURL(index);
  switches.forEach((b,i)=>pressed(b,i===index));
  $('modelLabel').textContent=switches[index].textContent;
  const next=binary(index);
  $('size').textContent=(next.blob.size/1048576).toFixed(2)+' MiB';
  try{
    if(!next.job)next.job=parseModel(next);
    await next.job;
    if(id!==loading)return;
    if(active){active.mixer?.stopAllAction();scene.remove(active.root)}
    modelId=index;active=next;
    scene.add(next.root);
    $('tri').textContent=number.format(next.bounds.triangles);
    $('verts').textContent=number.format(next.bounds.vertices);
    $('mats').textContent=number.format(next.bounds.materials);
    motions();appearance(style);preset(view);message();
  }catch(err){
    next.job=null;
    if(id===loading)report(err);
  }
}
function resized(){
  if(!renderer)return;
  const w=mount.clientWidth,h=mount.clientHeight;
  if(!h||!w)return;
  renderer.setPixelRatio(Math.min(2,window.devicePixelRatio||1,3250/Math.max(w,h)));
  renderer.setSize(w,h,false);
  aspect=w/h;
  if(active)applyBounds();
  draw();
}
function applyBounds(){
  const dims=active.bounds,h=dims.height;
  camera.left=-h*aspect/2;camera.right=h*aspect/2;
  camera.top=h/2;camera.bottom=-h/2;
  camera.near=h*.002;camera.far=h*32;
  const focus=controls.autoRotate && view===0?dims.turns:dims.views[view];
  const base=fitZoom(focus,aspect,h)*motionMargin();
  controls.minZoom=base*.33;controls.maxZoom=base*8;
  camera.zoom=Math.min(controls.maxZoom,Math.max(controls.minZoom,base*ratio));
  camera.updateProjectionMatrix();
  controls.update();
}
function preset(i){
  if(!active)return;
  if(i>=5 && active.mixer && Number($('clips').value)>=0){
    $('clips').value='-1';chooseMotion();
  }
  view=i;ratio=1;
  controls.autoRotate=false;pressed($('turn'),false);
  const dims=active.bounds,frame=dims.views[i];
  controls.target.copy(frame.center);
  camera.position.copy(frame.center).addScaledVector(frame.front,dims.height*5);
  camera.up.set(0,1,0);camera.lookAt(frame.center);applyBounds();
  presetButtons.forEach((b,k)=>pressed(b,i===k));draw();
}
function zoom(factor){
  if(!active)return;
  ratio=THREE.MathUtils.clamp(ratio*factor,.33,8);
  applyBounds();draw();
}
function toggleRotation(){
  if(!active)return;
  controls.autoRotate=!controls.autoRotate;
  pressed($('turn'),controls.autoRotate);
  if(view===0 && controls.autoRotate){
    const offset=camera.position.clone().sub(controls.target);
    controls.target.copy(active.bounds.turns.center);
    camera.position.copy(controls.target).add(offset);
  }
  manual();applyBounds();stamp=null;draw();
}
function draw(){
  if(!renderer || !active || drawing || document.hidden)return;
  drawing=true;requestAnimationFrame(render);
}
const projected=new THREE.Vector3(),eye=new THREE.Vector3(),shadow=$('shadow');
function contact(){
  const {height:h,stand,shoes}=active.bounds;
  const direction=camera.getWorldDirection(eye);
  const sin=-direction.y;
  shadow.hidden=style==='wire'||playing||view===1||view>=5||sin<-.03;
  if(shadow.hidden)return;
  projected.copy(stand).project(camera);
  const width=Math.hypot(direction.z*shoes.x,direction.x*shoes.z)
        / Math.max(.25,Math.hypot(direction.x,direction.z));
  const metres=camera.zoom/h;
  shadow.style.left=(projected.x+1)*50+'%';
  shadow.style.top=(1-projected.y)*50+'%';
  shadow.style.width=(width+.21*h)*metres*100/aspect+'%';
  shadow.style.height=(.038+Math.max(0,sin)*.205)*h*metres*100+'%';
}
function render(now){
  drawing=false;
  const dt=stamp===null ? 0 : Math.min(.09,(now-stamp)/1000);
  stamp=now;
  if(playing)active.mixer?.update(dt);
  if(controls.autoRotate)controls.update(dt);
  renderer.render(scene,camera);contact();
  if(playing||controls.autoRotate)draw();
}
function setup(){
  $('art').parentElement.style.setProperty('--art','url("'+$('art').src+'")');
  saveURL(0);
  const gl=rendererCanvas.getContext('webgl2',{alpha:true,antialias:true,powerPreference:'high-performance'});
  if(!gl)throw Error('WebGL 2를 지원하는 그래픽 가속 브라우저에서 열어 주세요.');
  renderer=new THREE.WebGLRenderer({canvas:rendererCanvas,context:gl,alpha:true,antialias:true});
  renderer.setClearColor(0x000000,0);
  renderer.outputColorSpace=THREE.SRGBColorSpace;
  renderer.toneMapping=THREE.NoToneMapping;
  controls=new OrbitControls(camera,rendererCanvas);
  controls.enableDamping=false;controls.screenSpacePanning=true;
  controls.zoomToCursor=true;controls.rotateSpeed=.68;controls.autoRotateSpeed=.95;
  controls.addEventListener('change',()=>{
    if(active){
      const dims=active.bounds,focus=controls.autoRotate && view===0?dims.turns:dims.views[view];
      ratio=camera.zoom/(fitZoom(focus,aspect,dims.height)*motionMargin());
    }
    draw();
  });
  controls.addEventListener('start',()=>{
    if(controls.autoRotate){controls.autoRotate=false;pressed($('turn'),false)}
    manual();
  });
  const hemi=new THREE.HemisphereLight(0xfff9ed,0xd2c5c0,1.75);
  scene.add(hemi);
  for(const [color,strength,x,y,z] of [[0xfff1e2,1.43,-3,4,5],[0xdde7ff,.65,3,1,3],[0xffeccf,1.58,2.5,3,-3]]){
    const lamp=new THREE.DirectionalLight(color,strength);lamp.position.set(x,y,z);scene.add(lamp);
  }
  // 주변광의 반사 모양만 만든다. 원격 HDR이나 사진을 쓰지 않는다.
  if(gl.getExtension('EXT_color_buffer_float')){
    const rig=new RoomEnvironment(),pm=new THREE.PMREMGenerator(renderer);
    scene.environment=pm.fromScene(rig,.04,.1,100).texture;
    scene.environmentIntensity=.22;
    rig.dispose();pm.dispose();
  }
  const resize=new ResizeObserver(resized);resize.observe(mount);
  resized();window.addEventListener('resize',resized);
  document.addEventListener('visibilitychange',()=>{stamp=null;draw()});
  switches.forEach((b,i)=>b.onclick=()=>{if(i!==modelId||!status.hidden)select(i)});
  $('split').onclick=()=>{
    const solo=$('stage').classList.toggle('solo');
    $('reference').hidden=solo;
    $('split').setAttribute('aria-expanded',String(!solo));
    $('split').querySelector('span').textContent=solo?'원화 보기':'원화 숨기기';
    resized();
  };
  presetButtons.forEach((b,i)=>b.onclick=()=>preset(i));
  $('turn').onclick=toggleRotation;
  $('lines').onclick=()=>appearance(style==='wire'?'normal':'wire');
  $('flat').onclick=()=>appearance(style==='flat'?'normal':'flat');
  $('reset').onclick=()=>preset(0);
  $('minus').onclick=()=>zoom(1/1.2);$('plus').onclick=()=>zoom(1.2);
  $('pause').onclick=()=>{
    playing=!playing;
    $('pause').textContent=playing?'일시정지':'재생';
    stamp=null;draw();
  };
  $('clips').onchange=chooseMotion;
  rendererCanvas.addEventListener('dblclick',()=>preset(0));
  rendererCanvas.addEventListener('keydown',e=>{
    if(!active)return;
    if(e.key==='+'||e.key==='='){zoom(1.2);e.preventDefault();return}
    if(e.key==='-'){zoom(1/1.2);e.preventDefault();return}
    if(e.key==='Home'){preset(0);e.preventDefault();return}
    if(!['ArrowUp','ArrowDown','ArrowLeft','ArrowRight'].includes(e.key))return;
    e.preventDefault();manual();
    const spherical=new THREE.Spherical().setFromVector3(camera.position.clone().sub(controls.target));
    const step=Math.PI/18;
    if(e.key==='ArrowUp')spherical.phi-=step;
    if(e.key==='ArrowDown')spherical.phi+=step;
    if(e.key==='ArrowRight')spherical.theta+=step;
    if(e.key==='ArrowLeft')spherical.theta-=step;
    camera.position.setFromSpherical(spherical.makeSafe()).add(controls.target);
    controls.update();draw();
  });
  rendererCanvas.addEventListener('webglcontextlost',()=>message('그래픽 연결이 끊겼습니다. 화면을 다시 열어 주세요.',true));
  rendererCanvas.addEventListener('webglcontextrestored',()=>{message();draw()});
  select(0);
}
try{setup()}catch(e){report(e)}
