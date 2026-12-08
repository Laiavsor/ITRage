import {test} from 'node:test';
import assert from 'node:assert/strict';
import {loadImage} from '../src/image-loader.js';

class FakeImage {
  set src(value) {
    this.path=value;
    if(value === 'ok') queueMicrotask(() => this.onload?.());
    if(value === 'broken') queueMicrotask(() => this.onerror?.());
  }
}
test('image loader resolves successful images', async () => {
  const image=await loadImage('ok',{ImageType:FakeImage,timeoutMs:100});
  assert.equal(image.path,'ok');
});
test('image errors name the failed resource', async () => {
  await assert.rejects(loadImage('broken',{ImageType:FakeImage,timeoutMs:100}), /Не удалось загрузить: broken/);
});
test('a stuck image times out instead of blocking the entire application forever', async () => {
  await assert.rejects(loadImage('stuck',{ImageType:FakeImage,timeoutMs:10}), /Истекло время загрузки: stuck/);
});
