// Coverage describes modular art that actually exists, not simply valid gear.
import {ONE_HAND,TWO_HAND,resolveEquipment} from './equipment-animation.js';
export const ONE_LABELS=Object.freeze({blunt:'дробящее',piercing:'колющее',casting:'кастующее',ranged:'стрелковое',slashing:'рубящее'});
export const TWO_LABELS=Object.freeze({piercing:'колющее',slashing:'рубящее',blunt:'дробящее','ranged-light':'стрелковое лёгкое','ranged-heavy':'стрелковое тяжёлое',casting:'кастующее'});
const available = Object.freeze({
  'one:blunt+empty': 'blunt',
  'one:ranged+empty': 'ranged',
  'one:casting+empty': 'casting',
  'one:slashing+empty': 'slashing',
  'one:piercing+empty': 'piercing',
  'one:slashing+shield': 'swordshield',
  'one:blunt+shield': 'bluntshield',
  'one:piercing+shield': 'piercingshield',
  'one:ranged+shield': 'rangedshield',
  'one:casting+shield': 'castingshield',
  'pair:ranged': 'pairranged',
  'pair:blunt': 'pairblunt',
  'pair:piercing': 'pairpiercing',
  'pair:casting': 'paircasting',
  'pair:slashing': 'pairslashing',
  'one:blunt+one:ranged': 'mixed',
  ...Object.fromEntries(
    ONE_HAND.flatMap(main =>
      ONE_HAND
        .filter(off => off !== main && !(main === 'blunt' && off === 'ranged'))
        .map(off => [`one:${main}+one:${off}`, `mix-${main}-${off}`])
    )
  ),
  'two:piercing': 'twopiercing',
  'two:slashing': 'twoslashing',
  'two:blunt': 'twoblunt',
  'two:ranged-light': 'tworangedlight',
  'two:ranged-heavy': 'tworangedheavy',
  'two:casting': 'twocasting',
});
export function matrixEntries() {
  const out=[];
  for(const category of ONE_HAND) {
    for(const other of [null,{kind:'shield'},...ONE_HAND.map(category=>({kind:'one',category}))]) {
      const main={kind:'one',category};
      const resolved=resolveEquipment(main,other);
      if(!resolved.ok) throw new Error('invalid matrix row');
      const offLabel=other===null?'пусто':other.kind==='shield'?'щит':ONE_LABELS[other.category];
      out.push({profile:resolved.profile,mode:resolved.mode,label:`${ONE_LABELS[category]} + ${offLabel}`,lab:available[resolved.profile]??null});
    }
  }
  for(const category of TWO_HAND) {
    const resolved=resolveEquipment({kind:'two',category});
    out.push({profile:resolved.profile,mode:resolved.mode,label:`двуручное ${TWO_LABELS[category]}`,lab:available[resolved.profile]??null});
  }
  return out;
}
