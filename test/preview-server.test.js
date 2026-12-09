import {test} from 'node:test';
import assert from 'node:assert/strict';
import {createServer} from 'node:net';
import {spawn} from 'node:child_process';
import {once} from 'node:events';

async function unusedPort() {
  const listener = createServer();
  listener.listen(0, '127.0.0.1');
  await once(listener, 'listening');
  const {port} = listener.address();
  await new Promise((resolve, reject) => listener.close(error => error ? reject(error) : resolve()));
  return port;
}

test('preview serves animation assets and rejects unrelated files', async t => {
  const port = await unusedPort();
  const child = spawn(process.execPath, ['server.js'], {
    cwd: process.cwd(),
    env: {...process.env, PORT: String(port), ITRAGE_PREVIEW: 'andrew'},
    stdio: ['ignore', 'pipe', 'pipe'],
  });
  t.after(() => child.kill());
  const [startup] = await Promise.race([
    once(child.stdout, 'data'),
    once(child, 'exit').then(([code]) => { throw new Error(`preview server exited: ${code}`); }),
    new Promise((_, reject) => setTimeout(() => reject(new Error('preview server startup timeout')), 5000).unref()),
  ]);
  assert.match(startup.toString(), new RegExp(`http://localhost:${port}/weapon-lab\\.html`));
  const base = `http://127.0.0.1:${port}`;
  let response = await fetch(base + '/');
  assert.equal(response.status, 200);
  assert.match(await response.text(), /Эндрю: проверка движения/);
  response = await fetch(base + '/src/andrew-preview.js');
  assert.equal(response.status, 200);
  assert.match(response.headers.get('content-type'), /javascript/);
  response = await fetch(base + '/assets/sprite-study/flare-redraw-v2/andrew-flare-redraw-study.png', {method:'HEAD'});
  assert.equal(response.status, 200);
  assert.match(response.headers.get('content-type'), /image\/png/);
  response = await fetch(base + '/assets/sprite-study/flare-redraw-v2/andrew-flare-scene-test.gif', {method:'HEAD'});
  assert.equal(response.status, 200);
  assert.match(response.headers.get('content-type'), /image\/gif/);
  response = await fetch(base + '/weapon-lab.html');
  assert.equal(response.status, 200);
  assert.match(await response.text(), /оружейный полигон/i);
  response = await fetch(base + '/src/weapon-lab-core.js');
  assert.equal(response.status, 200);
  response = await fetch(base + '/assets/sprite-study/flare-dual/andrew-dual-pistols.png', {method:'HEAD'});
  assert.equal(response.status, 200);
  assert.match(response.headers.get('content-type'), /image\/png/);
  response = await fetch(base + '/assets/sprite-study/flare-mixed/andrew-mace-offhand-pistol.png', {method:'HEAD'});
  assert.equal(response.status, 200);
  assert.match(response.headers.get('content-type'), /image\/png/);
  response = await fetch(base + '/assets/sprite-study/flare-runattack/andrew-mace-main-run.png', {method:'HEAD'});
  assert.equal(response.status, 200);
  assert.match(response.headers.get('content-type'), /image\/png/);
  response = await fetch(base + '/assets/sprite-study/flare-sword/andrew-onehand-sword.png', {method:'HEAD'});
  assert.equal(response.status, 200);
  assert.match(response.headers.get('content-type'), /image\/png/);
  for (const filename of ['andrew-onehand-rapier.png', 'andrew-sword-shield.png']) {
    response = await fetch(base + '/assets/sprite-study/flare-sword/' + filename, {method:'HEAD'});
    assert.equal(response.status, 200);
  }
  response = await fetch(base + '/src/equipment-animation.js');
  assert.equal(response.status, 200);
  response = await fetch(base + '/modular-lab.html');
  assert.equal(response.status, 200);
  response = await fetch(base + '/assets/sprite-study/andrew-modular/sockets.json');
  assert.equal(response.status, 200);
  assert.match(response.headers.get('content-type'), /application\/json/);
  const sockets=await response.json();
  assert.equal(sockets.base.length,8);
  response = await fetch(base + '/assets/sprite-study/andrew-modular/andrew-base-body.png', {method:'HEAD'});
  assert.equal(response.status, 200);
  response = await fetch(base + '/assets/sprite-study/andrew-modular-piercing/sockets.json');
  assert.equal(response.status, 200);
  response = await fetch(base + '/assets/sprite-study/andrew-modular-piercing/rapier-silver.png', {method:'HEAD'});
  assert.equal(response.status, 200);
  response = await fetch(base + '/assets/sprite-study/andrew-modular-swordshield/sockets.json');
  assert.equal(response.status, 200);
  response = await fetch(base + '/assets/sprite-study/andrew-modular-twopiercing/sockets.json');
  assert.equal(response.status, 200);
  response = await fetch(base + '/assets/sprite-study/andrew-modular-twopiercing/spear-tech.png', {method:'HEAD'});
  assert.equal(response.status, 200);
  response = await fetch(base + '/assets/sprite-study/andrew-modular-mix-slashing-ranged/sockets.json');
  assert.equal(response.status, 200);
  response = await fetch(base + '/src/andrew-matrix.js');
  assert.equal(response.status, 200);
  response = await fetch(base + '/.git/config');
  assert.equal(response.status, 404);
});
