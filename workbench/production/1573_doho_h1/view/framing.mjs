import {Box3,Vector3} from 'three';

export const angles=[[0,0],[-4,-2],[90,0],[180,0],[45,35.26438968]];
const up = new Vector3(0,1,0);
const screen = (yaw,pitch)=>{
  const h=yaw*Math.PI/180,v=pitch*Math.PI/180;
  const front=new Vector3(Math.sin(h)*Math.cos(v),Math.sin(v),Math.cos(h)*Math.cos(v));
  const right=new Vector3().crossVectors(up,front).normalize();
  const vertical=new Vector3().crossVectors(front,right).normalize();
  return {front,right,vertical};
};

// 스킨을 반영한 정점을 카메라 평면으로 투영한다. 돌출된 검과 허리끈도 화면 안에 넣는다.
export function inspectModel(root){
  const total=new Box3(), face=new Box3(),p=new Vector3();
  let vertices=0,triangles=0;
  const mats=new Set(), parts=[];
  root.updateMatrixWorld(true);
  root.traverseVisible(obj=>{
    if(!obj.isMesh || !obj.geometry.attributes.position)return;
    const attr=obj.geometry.attributes.position;
    const count=attr.count;
    vertices+=count;
    triangles+=(obj.geometry.index?.count??count)/3;
    for(const mat of [obj.material].flat())mats.add(mat);
    if(obj.isSkinnedMesh)obj.skeleton.update();
    parts.push(obj);
  });
  if(!vertices)throw Error('표시할 메시가 없습니다');
  const xyz=new Float32Array(vertices*3);
  let i=0;
  for(const part of parts){
    const named=/^(face|얼굴|head[_ .-]?skin)(?:\b|[_.-])/i.test(part.name);
    const locals=new Box3();
    for(let j=0;j<part.geometry.attributes.position.count;j++){
      part.getVertexPosition(j,p).applyMatrix4(part.matrixWorld);
      total.expandByPoint(p); if(named)locals.expandByPoint(p);
      p.toArray(xyz,3*i++);
    }
    if(named)face.union(locals);
  }
  const height=total.max.y-total.min.y;
  if(!Number.isFinite(height)||height<1e-6)throw Error('모델 크기를 계산할 수 없습니다');
  const crown=new Box3(),feet=new Box3();
  const high=total.max.y-height*.052;
  for(let j=0;j<xyz.length;j+=3){
    if(xyz[j+1]>high)crown.expandByPoint(p.fromArray(xyz,j));
    if(xyz[j+1]<total.min.y+.04*height)feet.expandByPoint(p.fromArray(xyz,j));
  }
  const centre=crown.getCenter(new Vector3());
  centre.y=total.max.y-.092*height;
  centre.z+=height*.019;
  const span=face.getSize(new Vector3());
  if(span.y>height*.033 && span.y<height*.19 && span.x<height*.16){
    face.getCenter(centre);
    centre.y+=.013*height;
  }
  const size=total.getSize(new Vector3());
  const pivot=total.getCenter(new Vector3());
  // 전신을 회전할 때 필요한 수평 여백
  let radius=0;
  for(let j=0;j<xyz.length;j+=3){
    const dx=xyz[j]-pivot.x,dz=xyz[j+2]-pivot.z;
    radius=Math.max(radius,dx*dx+dz*dz);
  }
  const turns={width:2*Math.sqrt(radius),height:size.y,center:pivot};
  const views=angles.map(([yaw,pitch],mode)=>{
    const {front,right,vertical}=screen(yaw,pitch);
    if(mode===1)return {front,center:centre,width:height*.262,height:height*.247};
    const bounds=new Box3();
    const q=new Vector3();
    for(let j=0;j<xyz.length;j+=3){
      p.fromArray(xyz,j);
      bounds.expandByPoint(q.set(p.dot(right),p.dot(vertical),p.dot(front)));
    }
    const c=bounds.getCenter(new Vector3()),v=bounds.getSize(new Vector3());
    const center=right.multiplyScalar(c.x).addScaledVector(vertical,c.y).addScaledVector(front,c.z);
    return {front,center,width:v.x,height:v.y};
  });
  const stand=feet.getCenter(new Vector3());stand.y=total.min.y;
  const shoes=feet.getSize(new Vector3());
  return {turns,views,triangles,vertices,materials:mats.size,box:total,height,parts,stand,shoes};
}
export function fitZoom(view,aspect,h){
  return Math.min(aspect*h/view.width,h/view.height)*.929;
}
