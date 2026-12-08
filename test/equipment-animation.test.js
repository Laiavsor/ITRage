import {test} from 'node:test';
import assert from 'node:assert/strict';
import {ONE_HAND, TWO_HAND, resolveEquipment, lookupAndrewPrototype} from '../src/equipment-animation.js';
const one = (category, visual) => ({kind:'one', category, ...(visual ? {visual} : {})});

test('every requested single, shield, paired, mixed and two-hand combination is classified', () => {
  const profiles = new Set();
  for (const main of ONE_HAND) {
    for (const off of [null, {kind:'shield'}, ...ONE_HAND.map(c=>one(c))]) {
      const result=resolveEquipment(one(main),off);
      assert.equal(result.ok,true);
      assert.equal(profiles.has(result.profile),false,result.profile);
      profiles.add(result.profile);
      if (off?.kind==='one') {
        assert.equal(result.mode, off.category===main ? 'paired' : 'mixed');
        assert.deepEqual(result.actions, off.category===main ? ['combined','skill'] : ['main','offhand','skill']);
      }
    }
  }
  for (const category of TWO_HAND) profiles.add(resolveEquipment({kind:'two',category}).profile);
  assert.equal(profiles.size,41);
});
test('same class pairs even when the actual weapon models differ', () => {
  const result=resolveEquipment(one('blunt','hammer'),one('blunt','mace'));
  assert.equal(result.profile,'pair:blunt');
  assert.equal(result.mode,'paired');
});
test('do not silently ignore invalid and unspecified equipment', () => {
  assert.equal(resolveEquipment(null).reason,'missing-main');
  assert.equal(resolveEquipment(one('unknown')).reason,'unknown-main');
  assert.equal(resolveEquipment(one('ranged'),one('unknown')).reason,'unknown-offhand');
  assert.equal(resolveEquipment({kind:'two',category:'blunt'}, {kind:'shield'}).reason,'two-hand-offhand-unspecified');
});
test('prototype artwork matches the actual baked weapons and never fabricates missing art', () => {
  const mace=one('blunt','mace'), gun=one('ranged','eightport');
  assert.equal(lookupAndrewPrototype(mace).art.id,'mace');
  assert.equal(lookupAndrewPrototype(one('slashing','sword')).art.id,'sword');
  assert.equal(lookupAndrewPrototype(one('piercing','rapier')).art.id,'rapier');
  assert.equal(lookupAndrewPrototype(one('slashing','sword'),{kind:'shield',visual:'shield'}).art.id,'swordshield');
  assert.equal(lookupAndrewPrototype(one('slashing','sword'),{kind:'shield',visual:'other'}).status,'not-rendered');
  assert.equal(lookupAndrewPrototype(one('slashing','axe')).status,'not-rendered');
  assert.equal(lookupAndrewPrototype(gun,gun).art.id,'pistols');
  assert.equal(lookupAndrewPrototype(mace,gun).art.id,'mixed');
  assert.equal(lookupAndrewPrototype(one('blunt','hammer'),gun).status,'not-rendered');
  assert.equal(lookupAndrewPrototype(gun,mace).status,'not-rendered');
  assert.equal(lookupAndrewPrototype(one('casting'),{kind:'shield'}).art,null);
  assert.equal(lookupAndrewPrototype(null).status,'invalid');
});
