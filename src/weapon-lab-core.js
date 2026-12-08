// Deterministic timeline for the standalone weapon/animation experiment.
// Nothing here is currently connected to the full raid prototype.
export const DIRECTIONS = ['S', 'SE', 'E', 'NE', 'N', 'NW', 'W', 'SW'];
export const PROFILES = Object.freeze({
  mace: {name: 'Булава', duration: .4, actionFrames: [12, 13, 14, 15], events: [{time: .20, type: 'melee'}]},
  pistols: {name: 'Парные пистолеты', duration: .4, actionFrames: [12, 13, 14, 15], events: [{time: .10, type: 'shot', hand: 'right'}, {time: .30, type: 'shot', hand: 'left'}]},
  mixed: {name: 'Булава + пистолет', duration: .4, actionFrames: [12, 13, 14, 15], events: [{time: .20, type: 'melee'}],
    offhand: {duration: .4, actionFrames: [16, 17, 18, 19], events: [{time: .10, type: 'shot', hand: 'left'}]}},
});

export function facingForVector(x, y, fallback = 2) {
  if (!Number.isFinite(x) || !Number.isFinite(y) || Math.hypot(x, y) < 1e-8) return fallback;
  const eighths = Math.round(Math.atan2(y, x) / (Math.PI / 4));
  return ((2 - eighths) % 8 + 8) % 8;
}
export function newWeaponState(initial = 'mace') {
  if (!PROFILES[initial]) throw new Error('Unknown weapon profile');
  return {weapon: initial, pending: null, attack: null};
}
export function requestWeapon(state, weapon) {
  if (!PROFILES[weapon]) return false;
  if (state.attack) state.pending = weapon === state.weapon ? null : weapon;
  else { state.weapon = weapon; state.pending = null; }
  return true;
}
export function startAttack(state, dx, dy, action = 'main') {
  if (state.attack || !Number.isFinite(dx) || !Number.isFinite(dy)) return false;
  if (action !== 'main' && action !== 'offhand') return false;
  if (action === 'offhand' && !PROFILES[state.weapon].offhand) return false;
  const length = Math.hypot(dx, dy);
  if (length < 1e-8) return false;
  state.attack = {weapon: state.weapon, action, elapsed: 0, dx: dx / length, dy: dy / length, row: facingForVector(dx, dy), nextEvent: 0};
  return true;
}
export function advanceAttack(state, dt) {
  if (!Number.isFinite(dt) || dt < 0) throw new RangeError('Invalid elapsed time');
  const a = state.attack;
  if (!a || !dt) return [];
  const profile = a.action === 'offhand' ? PROFILES[a.weapon].offhand : PROFILES[a.weapon];
  const end = Math.min(profile.duration, a.elapsed + dt);
  const result = [];
  while (a.nextEvent < profile.events.length && profile.events[a.nextEvent].time <= end + 1e-10) {
    const event = profile.events[a.nextEvent++];
    result.push({...event, weapon: a.weapon, action: a.action, dx: a.dx, dy: a.dy, row: a.row});
  }
  a.elapsed = end;
  if (end >= profile.duration - 1e-10) {
    state.attack = null;
    if (state.pending) state.weapon = state.pending;
    state.pending = null;
  }
  return result;
}
export function frameForState(state, moving, now) {
  if (state.attack) {
    const weapon = PROFILES[state.attack.weapon];
    const profile = state.attack.action === 'offhand' ? weapon.offhand : weapon;
    const index = Math.min(profile.actionFrames.length - 1, Math.floor((state.attack.elapsed + 1e-10) / profile.duration * profile.actionFrames.length));
    return profile.actionFrames[index];
  }
  if (moving) return 4 + Math.floor(Math.max(0, now) / .067) % 8;
  return [0, 1, 2, 3, 2, 1][Math.floor(Math.max(0, now) / .133) % 6];
}
