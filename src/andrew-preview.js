const canvas = document.querySelector('#scene');
const ctx = canvas.getContext('2d');
const status = document.querySelector('#status');
const versionSelect = document.querySelector('#version');
const pause = document.querySelector('#pause');
const dirs = ['S', 'SE', 'E', 'NE', 'N', 'NW', 'W', 'SW'];
const clips = {
  stance: {frames: [0, 1, 2, 3, 2, 1], frameMs: 133, label: 'Стойка'},
  run: {frames: [4, 5, 6, 7, 8, 9, 10, 11], frameMs: 67, label: 'Бег'},
  swing: {frames: [12, 13, 14, 15], frameMs: 100, label: 'Удар'},
};
const sources = {
  v1: '/assets/sprite-study/flare-redraw/andrew-flare-redraw-study.png',
  v2: '/assets/sprite-study/flare-redraw-v2/andrew-flare-redraw-study.png',
  background: '/assets/sprite-study/flare-redraw-v2/scene-background.png',
};
const loadImage = url => new Promise((resolve, reject) => {
  const image = new Image();
  image.onload = () => resolve(image);
  image.onerror = () => reject(new Error('Не удалось загрузить ' + url));
  image.src = url;
});
let images;
let direction = 'E';
let action = 'stance';
let paused = false;
let elapsed = 0;
let last = null;
let version = versionSelect.value;

function pressed(selector, attribute, value) {
  document.querySelectorAll(selector).forEach(button => {
    button.setAttribute('aria-pressed', String(button.dataset[attribute] === value));
  });
}
function setAction(value) {
  action = value;
  elapsed = 0;
  pressed('[data-action]', 'action', action);
}
function draw(timestamp) {
  if (last !== null && !paused) elapsed += Math.min(100, timestamp - last);
  last = timestamp;
  let clip = clips[action];
  let i = Math.floor(elapsed / clip.frameMs);
  if (action === 'swing' && i >= clip.frames.length) {
    setAction('stance');
    clip = clips[action];
    i = 0;
  }
  const frame = clip.frames[i % clip.frames.length];
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  ctx.drawImage(images.background, 0, 0);
  ctx.fillStyle = 'rgba(15, 14, 13, .72)';
  ctx.beginPath();
  ctx.ellipse(400, 350, 22, 5, 0, 0, 2 * Math.PI);
  ctx.fill();
  // Origin projection is (96, 159) in each 192px cell.
  ctx.drawImage(images[version], frame * 192, dirs.indexOf(direction) * 192, 192, 192, 304, 191, 192, 192);
  status.textContent = `${version === 'v2' ? 'Новая переработка' : 'Предыдущая проба'} · ${direction} · ${clip.label} · кадр ${i % clip.frames.length + 1}/${clip.frames.length}${paused ? ' · пауза' : ''}`;
  requestAnimationFrame(draw);
}

document.querySelectorAll('[data-dir]').forEach(button => button.addEventListener('click', () => {
  direction = button.dataset.dir;
  pressed('[data-dir]', 'dir', direction);
}));
document.querySelectorAll('[data-action]').forEach(button => button.addEventListener('click', () => setAction(button.dataset.action)));
versionSelect.addEventListener('change', () => { version = versionSelect.value; });
pause.addEventListener('click', () => {
  paused = !paused;
  pause.setAttribute('aria-pressed', String(paused));
  pause.textContent = paused ? 'Продолжить' : 'Пауза';
});

try {
  const [v1, v2, background] = await Promise.all(Object.values(sources).map(loadImage));
  images = {v1, v2, background};
  requestAnimationFrame(draw);
} catch (error) {
  status.textContent = error.message;
}
