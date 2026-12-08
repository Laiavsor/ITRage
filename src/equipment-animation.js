// Equipment classification only. A valid profile does NOT mean its art exists.
export const ONE_HAND = Object.freeze(['blunt', 'piercing', 'casting', 'ranged', 'slashing']);
export const TWO_HAND = Object.freeze(['piercing', 'slashing', 'blunt', 'ranged-light', 'ranged-heavy', 'casting']);
const isObject = value => value !== null && typeof value === 'object' && !Array.isArray(value);

export function resolveEquipment(main, offhand = null) {
  if (!isObject(main)) return {ok: false, reason: 'missing-main'};
  if (main.kind === 'two') {
    if (!TWO_HAND.includes(main.category)) return {ok: false, reason: 'unknown-two-hand-category'};
    // The design does not specify two-handed exceptions. Do not silently drop
    // an equipped offhand or claim that such a combination was approved.
    if (offhand !== null) return {ok: false, reason: 'two-hand-offhand-unspecified'};
    return {ok: true, profile: `two:${main.category}`, mode: 'two', actions: ['main']};
  }
  if (main.kind !== 'one' || !ONE_HAND.includes(main.category)) return {ok: false, reason: 'unknown-main'};
  if (offhand === null) return {ok: true, profile: `one:${main.category}+empty`, mode: 'single', actions: ['main']};
  if (!isObject(offhand)) return {ok: false, reason: 'unknown-offhand'};
  if (offhand.kind === 'shield') return {ok: true, profile: `one:${main.category}+shield`, mode: 'shield', actions: ['main']};
  if (offhand.kind !== 'one' || !ONE_HAND.includes(offhand.category)) return {ok: false, reason: 'unknown-offhand'};
  if (main.category === offhand.category) {
    // Different item models of the same category still use the paired mode.
    return {ok: true, profile: `pair:${main.category}`, mode: 'paired', actions: ['combined']};
  }
  return {ok: true, profile: `one:${main.category}+one:${offhand.category}`, mode: 'mixed', actions: ['main', 'offhand']};
}

// Sprite sheets contain the actual weapon pixels. Do not present a particular
// mace/pistol drawing as a valid visual for an arbitrary weapon of that class.
// Existing sheets are trials, not finished animation packs.
const PROTOTYPES = Object.freeze({
  'one:blunt+empty|mace|-': {id: 'mace', url: '/assets/sprite-study/flare-redraw-v2/andrew-flare-redraw-study.png', actions: ['stance', 'run', 'main'], columns: 16},
  'pair:ranged|eightport|eightport': {id: 'pistols', url: '/assets/sprite-study/flare-dual/andrew-dual-pistols.png', actions: ['stance', 'run', 'combined'], columns: 16},
  'one:blunt+one:ranged|mace|eightport': {id: 'mixed', url: '/assets/sprite-study/flare-mixed/andrew-mace-offhand-pistol.png', actions: ['stance', 'run', 'main', 'offhand'], columns: 20},
});
export function lookupAndrewPrototype(main, offhand = null) {
  const resolved = resolveEquipment(main, offhand);
  if (!resolved.ok) return {...resolved, status: 'invalid'};
  const key = `${resolved.profile}|${main.visual ?? '-'}|${offhand?.visual ?? '-'}`;
  const art = PROTOTYPES[key];
  return art ? {...resolved, status: 'prototype', art} : {...resolved, status: 'not-rendered', art: null};
}
