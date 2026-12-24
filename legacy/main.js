import * as T from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import data from './district.json';
const scene=new T.Scene(),camera=new T.PerspectiveCamera(42,1,.5,4000),r=new T.WebGLRenderer({antialias:true});
document.body.appendChild(r.domElement);
scene.background=new T.Color(0x10242d);
const controls=new OrbitControls(camera,r.domElement);
controls.maxPolarAngle=1.42;controls.minDistance=40;controls.maxDistance=1800;controls.screenSpacePanning=false;
function render(){r.render(scene,camera)}
function resize(){camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix();r.setPixelRatio(Math.min(devicePixelRatio,2));r.setSize(innerWidth,innerHeight);render()}
window.onresize=resize;controls.addEventListener('change',render);
scene.add(new T.HemisphereLight(0xe2faff,0xffe0bd,1.65));
const sun=new T.DirectionalLight(0xffefd5,2.05);sun.position.set(-180,250,115);scene.add(sun);
function mesh(g,c){let m=new T.Mesh(g,new T.MeshLambertMaterial({color:c}));scene.add(m);return m}
mesh(new T.PlaneGeometry(1100,1100).rotateX(-Math.PI/2),0x44766c);
const asphalt=[];
for(const road of data.roads)for(let i=1;i<road.points.length;i++){
 const [a,b]=road.points[i-1],[x,y]=road.points[i],length=Math.hypot(x-a,y-b);
 asphalt.push(new T.PlaneGeometry(length+1,road.width).rotateX(-Math.PI/2).rotateY(Math.atan2(y-b,x-a)).translate((x+a)/2,.08,-(y+b)/2))
}
mesh(mergeGeometries(asphalt),0x233941);
const groups=[[],[],[],[]],ids=groups.map(()=>[]),targets=[];
for(const b of data.buildings){
 let s=new T.Shape(b.ring.map(([x,y])=>new T.Vector2(x,y)));
 const g=new T.ExtrudeGeometry(s,{depth:b.height,bevelEnabled:false}).rotateX(-Math.PI/2);
 const k=b.id==='crossroads'?3:b.height>6?2:b.height>4?1:0;
 groups[k].push(g);ids[k].push(b);
}
groups.forEach((gs,i)=>{
 if(!gs.length)return;
 let m=mesh(mergeGeometries(gs,true),[0xb2c7bc,0xd5d9c5,0x91b5b6,0xff942e][i]);
 m.userData.records=ids[i];targets.push(m);
 scene.add(new T.LineSegments(new T.EdgesGeometry(m.geometry),new T.LineBasicMaterial({color:i===3?0xffdb92:0x436066})))
});
const info=document.querySelector('#info');
function view(d){controls.target.set(0,0,0);camera.position.set(.32*d,.82*d,d);controls.update();info.hidden=true;render()}
document.querySelector('#home').onclick=()=>view(130);
document.querySelector('#overview').onclick=()=>view(780);
controls.addEventListener('start',()=>info.hidden=true);
let start; r.domElement.addEventListener('pointerdown',e=>start=[e.clientX,e.clientY]);
r.domElement.addEventListener('pointerup',e=>{
 if(!start||Math.hypot(e.clientX-start[0],e.clientY-start[1])>5)return;
 const ray=new T.Raycaster();ray.setFromCamera(new T.Vector2(2*e.clientX/innerWidth-1,1-2*e.clientY/innerHeight),camera);
 const hit=ray.intersectObjects(targets,false)[0];if(!hit)return;
 const idx=hit.object.geometry.groups.findIndex(g=>hit.faceIndex*3>=g.start&&hit.faceIndex*3<g.start+g.count);
 const b=hit.object.userData.records[idx];
 info.textContent=(b.id==='crossroads'?'Crossroads':b.id)+' · '+b.height+' m ('+b.estimatedBy+' estimate)';info.hidden=false;
});
resize();view(130);
