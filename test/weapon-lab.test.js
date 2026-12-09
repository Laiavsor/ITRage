import {test} from 'node:test';
import assert from 'node:assert/strict';
import {DIRECTIONS, PROFILES, newWeaponState, requestWeapon, startAttack, advanceAttack, facingForVector, frameForState, runningAttackCell, runningAttackSource} from '../src/weapon-lab-core.js';

test('eight screen aim directions map to the atlas rows without mirroring', () => {
  const vectors = [[0,1],[1,1],[1,0],[1,-1],[0,-1],[-1,-1],[-1,0],[-1,1]];
  for (let row=0; row<8; row++) assert.equal(facingForVector(...vectors[row]), row, DIRECTIONS[row]);
  assert.equal(facingForVector(0,0,4), 4);
});
test('mace impact occurs once at the attack frame, including a large update', () => {
  const s = newWeaponState('mace');
  assert.equal(startAttack(s, 1, 0), true);
  assert.deepEqual(advanceAttack(s,.19), []);
  assert.equal(frameForState(s,false,0), 13);
  const events = advanceAttack(s,.21);
  assert.equal(events.length, 1);
  assert.equal(events[0].type, 'melee');
  assert.equal(events[0].row, 2);
  assert.equal(s.attack, null);
  assert.deepEqual(advanceAttack(s,1), []);
});
test('dual pistols fire the right and left shots at distinct recoil frames', () => {
  const s = newWeaponState('pistols');
  startAttack(s, 0, -1);
  assert.equal(frameForState(s,false,0), 12);
  assert.deepEqual(advanceAttack(s,.099), []);
  const first = advanceAttack(s,.001);
  assert.equal(first.length, 1); assert.equal(first[0].hand, 'right');
  assert.equal(frameForState(s,false,0), 13);
  const second = advanceAttack(s,.2);
  assert.equal(second.length, 1); assert.equal(second[0].hand, 'left');
  assert.equal(frameForState(s,false,0), 15);
  advanceAttack(s,.1);
  assert.equal(s.attack, null);
});
test('switch during attack queues until its events finish and aim is locked', () => {
  const s = newWeaponState('pistols');
  startAttack(s, 1, 0);
  assert.equal(startAttack(s, -1, 0), false);
  requestWeapon(s, 'mace');
  assert.equal(s.weapon, 'pistols'); assert.equal(s.pending, 'mace');
  const events = advanceAttack(s, 1);
  assert.deepEqual(events.map(e=>e.hand), ['right','left']);
  assert.ok(events.every(e=>e.weapon==='pistols' && e.dx===1 && e.dy===0));
  assert.equal(s.weapon, 'mace'); assert.equal(s.pending, null);
  assert.equal(requestWeapon(s, 'missing'), false);
  assert.equal(s.weapon, 'mace');
});
test('cancelling a queued swap and zero elapsed time do not trigger events', () => {
  const s = newWeaponState('mace');startAttack(s,1,1);
  requestWeapon(s,'pistols');requestWeapon(s,'mace');assert.equal(s.pending,null);
  assert.deepEqual(advanceAttack(s,0), []);
  assert.throws(()=>advanceAttack(s,-1), RangeError);
  assert.equal(PROFILES.mace.events.length,1);
  const guns = newWeaponState('pistols'); startAttack(guns,1,0);
  const two = advanceAttack(guns,.3); assert.equal(two.length,2);
  assert.equal(frameForState(guns,false,0),15);
});

test('mixed hands select distinct frames and events, and serialize safely', () => {
  const state=newWeaponState('mixed');
  assert.equal(startAttack(state,1,0,'offhand'),true);
  assert.equal(frameForState(state,false,0,0),16);
  assert.equal(startAttack(state,1,0,'main'),false);
  assert.deepEqual(advanceAttack(state,.1).map(e=>[e.type,e.hand,e.action]),[['shot','left','offhand']]);
  assert.equal(frameForState(state,false,0,0),17);
  advanceAttack(state,.3);
  assert.equal(startAttack(state,1,0,'main'),true);
  assert.equal(frameForState(state,false,0,0),12);
  assert.deepEqual(advanceAttack(state,.2).map(e=>[e.type,e.action]),[['melee','main']]);
  advanceAttack(state,.2);
  assert.equal(startAttack(state,1,0,'invalid'),false);
  requestWeapon(state,'pistols');
  assert.equal(startAttack(state,1,0,'offhand'),false);
});


test('moving attacks combine independent stride and action phases in the correct direction', () => {
  for (const [weapon,action] of [['mace','main'],['pistols','main'],['sword','main'],['rapier','main'],['swordshield','main'],['mixed','main'],['mixed','offhand']]) {
    const s=newWeaponState(weapon);
    assert.equal(runningAttackCell(s,0),null);
    assert.equal(startAttack(s,1,0,action),true); // East = row 2
    for (let upper=0; upper<4; upper++) {
      s.attack.elapsed=upper*.1;
      for (let stride=0; stride<8; stride++) {
        assert.deepEqual(runningAttackCell(s,(stride+.01)*.067), {column:(upper%2)*8+stride,row:4+Math.floor(upper/2)});
      }
    }
    assert.deepEqual(runningAttackCell(s,8.01*.067),runningAttackCell(s,.01*.067));
  }
});


test('skill is an explicit placeholder gesture with one visual event, not attack damage', () => {
  for (const weapon of ['mace','pistols','mixed','sword','rapier','swordshield']) {
    const s=newWeaponState(weapon);
    assert.equal(startAttack(s,1,0,'skill'),true);
    assert.equal(s.attack.action,'skill');
    assert.equal(frameForState(s,false,0),12);
    assert.equal(runningAttackSource(s),'main');
    const events=advanceAttack(s,1);
    assert.deepEqual(events.map(x=>x.type),['skill']);
    assert.equal(events[0].weapon,weapon);
    assert.equal(s.attack,null);
  }
});
test('mixed skill reuses the two existing hand actions sequentially on foot and on the run', () => {
  const s=newWeaponState('mixed'); startAttack(s,1,0,'skill');
  assert.equal(frameForState(s,false,0),12);
  assert.equal(runningAttackSource(s),'main');
  advanceAttack(s,.4);
  assert.equal(frameForState(s,false,0),16);
  assert.equal(runningAttackSource(s),'offhand');
  assert.deepEqual(runningAttackCell(s,0),{column:0,row:4});
  requestWeapon(s,'sword');
  assert.equal(s.weapon,'mixed');
  advanceAttack(s,.4);
  assert.equal(s.weapon,'sword');
});

test('all two-handed and asymmetric mixed profiles drive valid timelines', () => {
  for (const two of ['twopiercing','twoslashing','twoblunt','tworangedlight','tworangedheavy','twocasting']) {
    const s = newWeaponState(two);
    assert.equal(startAttack(s, 1, 0, 'main'), true);
    assert.equal(advanceAttack(s, 1).length, 1);
    assert.equal(startAttack(s, 1, 0, 'offhand'), false);
  }
  const cats = ['blunt','piercing','casting','ranged','slashing'];
  for (const m of cats) for (const o of cats) {
    if (m === o || (m === 'blunt' && o === 'ranged')) continue;
    const s = newWeaponState(`mix-${m}-${o}`);
    assert.equal(startAttack(s, 0, 1, 'offhand'), true);
    assert.equal(runningAttackSource(s), 'offhand');
    assert.equal(advanceAttack(s, .4).length, 1);
    assert.equal(startAttack(s, 0, 1, 'skill'), true);
    assert.equal(advanceAttack(s, .8).length, 1);
  }
});

test('paired category variants coordinate both hands under one action',()=>{
  for(const name of ['pair-blunt','pair-piercing','pair-casting','pair-slashing']) {
    const state=newWeaponState(name);
    assert.ok(startAttack(state,1,0));
    const first=advanceAttack(state,.11),second=advanceAttack(state,.20);
    assert.equal(first.length,1);assert.equal(first[0].hand,'right');
    assert.equal(second.length,1);assert.equal(second[0].hand,'left');
    assert.equal(startAttack(state,1,0,'offhand'),false);
  }
});
