// node test.mjs · 임시 도형 두 개로 GLB, 카메라와 오프라인 묶음을 검사한다.
import { strict as assert } from 'node:assert';
import { execFileSync } from 'node:child_process';
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import * as THREE from 'three';
import { GLTFExporter } from 'three/addons/exporters/GLTFExporter.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { inspectModel,fitZoom } from './framing.mjs';

process.chdir(fileURLToPath(new URL('.',import.meta.url)));
await mkdir('.check',{recursive:true});
globalThis.FileReader=class {
  async readAsArrayBuffer(blob){this.result=await blob.arrayBuffer();this.onloadend()}
};
const samples = [];
for (let i=0;i<2;i++){
  const root = new THREE.Group();
  function component(name,color,x,y,z,w,h,d){
    const mesh=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),
      new THREE.MeshStandardMaterial({color,roughness:.83}));
    mesh.name=name;mesh.position.set(x,y,z);root.add(mesh);return mesh;
  }
  component('Base',0x7a4f4e,0,.7,0,.32,1.4,.24);
  component('Face',0xe0b292,.05,1.5,.02,.14,.18,.14);
  component('Headpiece',0x535460,.06,1.625,-.05,.14,.15,.16);
  if(!i)component('Fin',0x7e5232,-.41,1.2,.27,1.6,.05,.04);
  const motions=i?[new THREE.AnimationClip('idle',1,[new THREE.VectorKeyframeTrack(
    'Face.position',[0,.5,1],[.05,1.5,.02,.05,1.52,.02,.05,1.5,.02])])]:[];
  const exported=await new GLTFExporter().parseAsync(root,{binary:true,animations:motions});
  await writeFile('.check/test'+i+'.glb',new Uint8Array(exported));
  samples.push(Buffer.from(exported).toString('base64'));
  const data=await new GLTFLoader().parseAsync(exported,'');
  assert.equal(data.animations.length,i);
  const {views,height,vertices,triangles,materials,parts}=inspectModel(data.scene);
  assert.equal(triangles,12*(4-i));assert.equal(vertices,24*(4-i));assert.equal(materials,4-i);
  assert(Math.abs(height-1.70)<1e-5);assert(Math.abs(views[1].center.x-.05)<1e-5);
  for(const [j,frame] of views.entries()){
    for(const aspect of [.52,.9,1,1.61,3.2]){
      const cam=new THREE.OrthographicCamera(-height*aspect/2,height*aspect/2,height/2,-height/2,.002*height,32*height);
      cam.position.copy(frame.center).addScaledVector(frame.front,height*5);
      cam.lookAt(frame.center);cam.zoom=fitZoom(frame,aspect,height);
      cam.updateProjectionMatrix();cam.updateMatrixWorld();
      const p=new THREE.Vector3();
      for(const item of parts){
        if(j===1&&item.name!=='Face')continue;
        for(let k=0;k<item.geometry.attributes.position.count;k++){
          item.getVertexPosition(k,p).applyMatrix4(item.matrixWorld).project(cam);
          assert(Math.abs(p.x)<.931&&Math.abs(p.y)<.931&&Math.abs(p.z)<1);
        }
      }
    }
  }
}
const mockArt="iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVQIHWP4////fwAJ+wP9KobjigAAAABJRU5ErkJggg==";
await writeFile('.check/mock.png',Buffer.from(mockArt,'base64'));
execFileSync('python',['viewer.py','.check/test0.glb','.check/test1.glb','.check/mock.png','.check/out.html','--tripo','.check/test1.glb','--previous','.check/test0.glb','.check/test1.glb']);
const page=await readFile('.check/out.html','utf8');
assert(page.includes(mockArt));
assert.equal(page.split(samples[0]).length,3);
assert.equal(page.split(samples[1]).length,4);
assert(page.includes('기존 Tripo'));
assert(page.includes('Copyright © 2010-2025 three.js authors'));
assert(!page.includes('@@'));
assert(!page.includes('<script src='));
assert(!/\b(?:src|href)=["']https?:/i.test(page));
console.log('통과 · 정적 GLB와 동작 GLB · 시점 5종 × 화면 비율 5종 × 모델 2종 · 원본 파일과 라이선스 내장');
