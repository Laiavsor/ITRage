// Browser reconstruction of unity/ITRage/Assets/Scripts/Runtime/HeroRig.cs.
// Geometry, transforms, weapon attachments and motion equations mirror that code;
// browser lighting/camera/material rendering are deliberately not claimed as Unity output.
import * as THREE from './three-module.js';
const $ = s => document.querySelector(s), view = $('#viewport');
let renderer;
try {
  renderer = new THREE.WebGLRenderer({antialias:true, alpha:false});
} catch (error) {
  $('#error').classList.remove('hidden');
  console.error('WebGL preview unavailable', error);
}
if (renderer) {
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  view.append(renderer.domElement);
  const scene = new THREE.Scene(); scene.background = new THREE.Color('#111819');
  const camera = new THREE.OrthographicCamera(-2,2,2,-2,.1,100);
  const hemi = new THREE.HemisphereLight(0xd2e2db,0x36302a,2.0); scene.add(hemi);
  const light = new THREE.DirectionalLight(0xffc7a0,2.1); light.position.set(-4,7,5); scene.add(light);
  const fill = new THREE.DirectionalLight(0x7dd9d0,.7); fill.position.set(5,3,-4); scene.add(fill);
  const colors={armor:[.20,.16,.14],bronze:[.49,.32,.20],steel:[.29,.34,.32],teal:[.20,.72,.66],skin:[.64,.47,.36],hair:[.14,.11,.10],beard:[.16,.12,.10]};
  const mats={};for(const [key,rgb] of Object.entries(colors))mats[key]=new THREE.MeshStandardMaterial({color:new THREE.Color(...rgb),roughness:.78,metalness:.13});
  const box=new THREE.BoxGeometry(1,1,1), sphere=new THREE.SphereGeometry(.5,24,16);
  const rig=new THREE.Group();scene.add(rig);
  function shape(name,type,parent,pos,scale,material){const mesh=new THREE.Mesh(type==='sphere'?sphere:box,mats[material]);mesh.name=name;mesh.position.set(...pos);mesh.scale.set(...scale);parent.add(mesh);return mesh}
  function joint(name,parent,pos){const group=new THREE.Group();group.name=name;group.position.set(...pos);parent.add(group);return group}
  // Equivalent local positions and scales from HeroRig.Build().
  shape('Body','box',rig,[0,1.22,0],[.72,.9,.43],'armor');
  shape('Chestplate','box',rig,[0,1.28,.24],[.60,.55,.08],'bronze');
  shape('Core','box',rig,[0,1.31,.29],[.15,.20,.03],'teal');
  shape('Head','sphere',rig,[0,1.96,0],[.38,.43,.38],'skin');
  shape('Hair','box',rig,[0,2.13,-.02],[.37,.14,.36],'hair');
  shape('Beard','box',rig,[0,1.86,.15],[.26,.12,.08],'beard');
  const rightArm=joint('Right shoulder',rig,[.48,1.57,0]), leftArm=joint('Left shoulder',rig,[-.48,1.57,0]);
  function makeArm(arm){shape('Pauldron','sphere',arm,[0,0,0],[.38,.25,.38],'bronze');shape('Arm','box',arm,[0,-.34,0],[.25,.65,.26],'steel');shape('Gauntlet','box',arm,[0,-.62,0],[.28,.20,.29],'armor')}
  makeArm(rightArm);makeArm(leftArm);
  const rightLeg=joint('Right hip',rig,[.22,.79,0]),leftLeg=joint('Left hip',rig,[-.22,.79,0]);
  function makeLeg(leg){shape('Leg','box',leg,[0,-.34,0],[.26,.68,.28],'armor');shape('Boot','box',leg,[0,-.70,.08],[.29,.18,.43],'bronze')}
  makeLeg(rightLeg);makeLeg(leftLeg);
  const rightSocket=joint('Right hand socket',rightArm,[0,-.68,.05]),leftSocket=joint('Left hand socket',leftArm,[0,-.68,.05]);
  let rightWeapon,leftWeapon,weapon='sword',motion='idle',clock=0,walkClock=0;
  function equip(kind){weapon=kind;if(rightWeapon)rightSocket.remove(rightWeapon);if(leftWeapon)leftSocket.remove(leftWeapon);rightWeapon=joint('Weapon',rightSocket,[0,0,0]);leftWeapon=joint('Offhand',leftSocket,[0,0,0]);
    if(kind==='sword'){shape('Hilt','box',rightWeapon,[0,0,.14],[.12,.12,.37],'bronze');shape('Video card blade','box',rightWeapon,[0,0,.68],[.22,.10,.90],'teal');shape('Lion shield placeholder','box',leftWeapon,[-.12,.18,.10],[.52,.65,.12],'bronze');shape('Shield emblem','box',leftWeapon,[-.12,.18,.17],[.16,.20,.04],'teal')}
    else if(kind==='pistols'){for(const root of [rightWeapon,leftWeapon]){shape('Grip','box',root,[0,0,.04],[.14,.25,.15],'bronze');shape('Barrel','box',root,[0,.09,.27],[.18,.16,.48],'steel')}}
    else{shape('Terminal','box',rightWeapon,[0,.20,.15],[.52,.50,.12],'armor');shape('Display','box',rightWeapon,[0,.20,.22],[.42,.38,.03],'teal')}
  }
  equip('sword');
  const floor=new THREE.Mesh(new THREE.PlaneGeometry(12,12),new THREE.MeshStandardMaterial({color:0x202625,roughness:1}));floor.rotation.x=-Math.PI/2;floor.position.y=-.02;scene.add(floor);
  const grid=new THREE.GridHelper(12,24,0x59645b,0x34403b);grid.position.y=-.01;scene.add(grid);
  const target=new THREE.Vector3(0,1.05,0);let azimuth=.55,elevation=.29,zoom=2.0;
  function reposition(){const dist=6;camera.position.set(Math.sin(azimuth)*Math.cos(elevation)*dist,target.y+Math.sin(elevation)*dist,Math.cos(azimuth)*Math.cos(elevation)*dist);camera.lookAt(target)}
  function resize(){const w=view.clientWidth,h=view.clientHeight;renderer.setSize(w,h,false);const ratio=w/h;camera.left=-zoom*ratio;camera.right=zoom*ratio;camera.top=zoom;camera.bottom=-zoom;camera.updateProjectionMatrix()}
  let dragging=false,lastX=0,lastY=0;renderer.domElement.addEventListener('pointerdown',e=>{dragging=true;lastX=e.clientX;lastY=e.clientY;renderer.domElement.setPointerCapture(e.pointerId)});renderer.domElement.addEventListener('pointermove',e=>{if(!dragging)return;azimuth-=(e.clientX-lastX)*.008;elevation=THREE.MathUtils.clamp(elevation+(e.clientY-lastY)*.006,-.1,1.05);lastX=e.clientX;lastY=e.clientY});renderer.domElement.addEventListener('pointerup',()=>dragging=false);renderer.domElement.addEventListener('pointercancel',()=>dragging=false);
  for(const btn of document.querySelectorAll('[data-weapon]'))btn.addEventListener('click',()=>{document.querySelectorAll('[data-weapon]').forEach(b=>b.classList.remove('active'));btn.classList.add('active');equip(btn.dataset.weapon)});
  for(const btn of document.querySelectorAll('[data-motion]'))btn.addEventListener('click',()=>{document.querySelectorAll('[data-motion]').forEach(b=>b.classList.remove('active'));btn.classList.add('active');motion=btn.dataset.motion;clock=0});
  const rad=Math.PI/180;let last=performance.now();function frame(now){const dt=Math.min((now-last)/1000,.05);last=now;clock+=dt;const moving=motion==='walk'?1:0;walkClock+=dt*9*moving;const walk=Math.sin(walkClock)*32*moving;rightLeg.rotation.x=walk*rad;leftLeg.rotation.x=-walk*rad;const attack=motion==='attack'?(clock%1.2)/.30:0;const swing=motion==='attack'&&attack<=1?Math.sin(attack*Math.PI):0;let rx=-walk*.6,lx=walk*.6,ry=0;if(weapon==='sword'){rx-=70*swing;ry=70*swing}else if(weapon==='pistols'){rx=-75-15*swing;lx=-75+10*swing}else{rx=-55-20*swing;lx=-30}rightArm.rotation.set(rx*rad,ry*rad,0,'YXZ');leftArm.rotation.set(lx*rad,0,0,'YXZ');reposition();renderer.render(scene,camera);requestAnimationFrame(frame)}
  window.addEventListener('resize',resize);resize();reposition();requestAnimationFrame(frame);
}
