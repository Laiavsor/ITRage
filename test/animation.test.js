import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {andrewFrame,ANDREW_FRAME_WIDTH,ANDREW_FRAME_HEIGHT,ATTACK_DURATION} from '../src/animation.js';
test('состояния Эндрю переключаются: покой, ходьба и атака',()=>{assert.equal(andrewFrame(),0);assert.deepEqual([0,.125,.25,.375].map(time=>andrewFrame({moving:true,time})),[1,2,3,4]);assert.equal(andrewFrame({moving:true,attackTime:ATTACK_DURATION}),5);assert.equal(andrewFrame({moving:true,attackTime:ATTACK_DURATION/4}),6);assert.equal(andrewFrame({moving:true,attackTime:0}),1)});
test('атлас содержит семь кадров ожидаемого размера',async()=>{const data=await readFile(new URL('../assets/andrew-atlas.png',import.meta.url));assert.equal(data.toString('hex',0,8),'89504e470d0a1a0a');assert.equal(data.readUInt32BE(16),ANDREW_FRAME_WIDTH*7);assert.equal(data.readUInt32BE(20),ANDREW_FRAME_HEIGHT)});
