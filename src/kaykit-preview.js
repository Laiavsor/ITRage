import * as THREE from './three-module.js';
import {GLTFLoader} from './three-gltf-loader.js';
const $=s=>document.querySelector(s),view=$('#viewport'),error=$('#error');
let renderer;
try{renderer=new THREE.WebGLRenderer({antialias:true,alpha:false});}catch(e){error.classList.remove('hidden');console.error('WebGL unavailable',e)}
if(renderer){
 renderer.setPixelRatio(Math.min(window.devicePixelRatio||1,2));renderer.outputColorSpace=THREE.SRGBColorSpace;view.append(renderer.domElement);
 const scene=new THREE.Scene();scene.background=new THREE.Color('#10191a');
 const camera=new THREE.OrthographicCamera(-2,2,2,-2,.1,100);
 scene.add(new THREE.HemisphereLight(0xdce9de,0x29211d,2));
 const light=new THREE.DirectionalLight(0xffddc2,2);light.position.set(-4,7,5);scene.add(light);
 const fill=new THREE.DirectionalLight(0x8cdbce,.65);fill.position.set(5,3,-4);scene.add(fill);
 const floor=new THREE.Mesh(new THREE.PlaneGeometry(12,12),new THREE.MeshStandardMaterial({color:0x202625,roughness:1}));floor.rotation.x=-Math.PI/2;floor.position.y=-.02;scene.add(floor);const grid=new THREE.GridHelper(12,24,0x59645b,0x34403b);grid.position.y=-.01;scene.add(grid);
 const files={'real-knight':'assets/quaternius-knight.glb',cyberpunk:'assets/quaternius-cyberpunk.glb',knight:'assets/kaykit-knight.glb',mage:'assets/kaykit-mage.glb',skeleton:'assets/kaykit-skeleton.glb'};
 const names={'real-knight':'QUATERNIUS / KNIGHT',cyberpunk:'QUATERNIUS / CYBERPUNK',knight:'KAYKIT / KNIGHT',mage:'KAYKIT / MAGE',skeleton:'KAYKIT / SKELETON WARRIOR'};
 const clips={idle:'Idle',walk:'Walking_A',run:'Running_A'};
 const loader=new GLTFLoader(),cache=new Map();let current=null,mixer=null,activeAction=null,selected='real-knight',motion='idle',generation=0;
 async function loadModel(id){
   const token=++generation;$('#clip-label').textContent='ЗАГРУЗКА...';error.classList.add('hidden');
   try{
    let gltf=cache.get(id);if(!gltf){gltf=await loader.loadAsync(files[id]);cache.set(id,gltf)}if(token!==generation)return;
    if(current)scene.remove(current);if(mixer)mixer.stopAllAction();current=gltf.scene;
    const hideKnight=new Set(['1H_Sword_Offhand','Rectangle_Shield','Round_Shield','Spike_Shield','2H_Sword']);
    const hideMage=new Set(['Spellbook','Spellbook_open','1H_Wand']);
    current.traverse(obj=>{if((id==='knight'&&hideKnight.has(obj.name))||(id==='mage'&&hideMage.has(obj.name)))obj.visible=false});
    current.position.set(0,0,0);current.scale.setScalar(1);current.updateMatrixWorld(true);
    const box=new THREE.Box3().setFromObject(current),size=box.getSize(new THREE.Vector3());if(size.y<=0)throw new Error('Empty model bounds');const scale=2.3/size.y;current.scale.setScalar(scale);current.updateMatrixWorld(true);const b2=new THREE.Box3().setFromObject(current),centre=b2.getCenter(new THREE.Vector3());current.position.set(-centre.x,-b2.min.y,-centre.z);scene.add(current);
    mixer=new THREE.AnimationMixer(current);activeAction=null;$('#model-label').textContent=names[id];play(motion);
   }catch(e){if(token!==generation)return;error.classList.remove('hidden');console.error('Unable to load asset',e)}
 }
 function play(name){if(!mixer||!cache.has(selected))return;const label=selected==='cyberpunk'?({idle:'CharacterArmature|Idle_Neutral',walk:'CharacterArmature|Walk',run:'CharacterArmature|Run',attack:'CharacterArmature|Gun_Shoot'})[name]:selected==='real-knight'?({idle:'HumanArmature|Idle',walk:'HumanArmature|Walking',run:'HumanArmature|Run',attack:'HumanArmature|Run_swordAttack'})[name]:name==='attack'?(selected==='mage'?'Spellcast_Shoot':'1H_Melee_Attack_Slice_Diagonal'):clips[name];const clip=THREE.AnimationClip.findByName(cache.get(selected).animations,label);if(!clip){$('#clip-label').textContent='АНИМАЦИЯ НЕ НАЙДЕНА';return}const next=mixer.clipAction(clip);next.reset().setLoop(THREE.LoopRepeat,Infinity).play();if(activeAction&&activeAction!==next)activeAction.crossFadeTo(next,.15,false);activeAction=next;$('#clip-label').textContent=label.toUpperCase();}
 for(const btn of document.querySelectorAll('[data-model]'))btn.addEventListener('click',()=>{selected=btn.dataset.model;document.querySelectorAll('[data-model]').forEach(b=>b.classList.remove('active'));btn.classList.add('active');loadModel(selected)});
 for(const btn of document.querySelectorAll('[data-motion]'))btn.addEventListener('click',()=>{motion=btn.dataset.motion;document.querySelectorAll('[data-motion]').forEach(b=>b.classList.remove('active'));btn.classList.add('active');play(motion)});
 let azimuth=.45,elevation=.20,zoom=1.85;const target=new THREE.Vector3(0,1.05,0);
 function reposition(){const dist=6;camera.position.set(Math.sin(azimuth)*Math.cos(elevation)*dist,target.y+Math.sin(elevation)*dist,Math.cos(azimuth)*Math.cos(elevation)*dist);camera.lookAt(target)}
 function resize(){const w=view.clientWidth,h=view.clientHeight;renderer.setSize(w,h,false);const ratio=w/h;camera.left=-zoom*ratio;camera.right=zoom*ratio;camera.top=zoom;camera.bottom=-zoom;camera.updateProjectionMatrix()}
 let dragging=false,lastX=0,lastY=0;renderer.domElement.addEventListener('pointerdown',e=>{dragging=true;lastX=e.clientX;lastY=e.clientY;renderer.domElement.setPointerCapture(e.pointerId)});renderer.domElement.addEventListener('pointermove',e=>{if(!dragging)return;azimuth-=(e.clientX-lastX)*.008;elevation=THREE.MathUtils.clamp(elevation+(e.clientY-lastY)*.006,-.1,1.05);lastX=e.clientX;lastY=e.clientY});renderer.domElement.addEventListener('pointerup',()=>dragging=false);renderer.domElement.addEventListener('pointercancel',()=>dragging=false);
 window.addEventListener('resize',resize);resize();reposition();loadModel(selected);let last=performance.now();function frame(now){const dt=Math.min((now-last)/1000,.05);last=now;if(mixer)mixer.update(dt);reposition();renderer.render(scene,camera);requestAnimationFrame(frame)}requestAnimationFrame(frame);
}
