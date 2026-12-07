// The atlas uses a common 256x416 cell and a shared foot anchor.
// Cells 1–4 are a looping walk; 5–6 are a wind-up and release.
export const ANDREW_FRAME_WIDTH = 256;
export const ANDREW_FRAME_HEIGHT = 416;
export const ATTACK_DURATION = 0.28;
export function andrewFrame({moving=false, attackTime=0, time=0}={}) {
  if (attackTime > 0) return attackTime > ATTACK_DURATION * 0.5 ? 5 : 6;
  if (moving) return 1 + Math.floor(Math.max(0, time) * 8) % 4;
  return 0;
}
