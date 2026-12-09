import {test} from 'node:test';
import assert from 'node:assert/strict';
import {matrixEntries} from '../src/andrew-matrix.js';

test('matrix shows all 41 valid equipment profiles and only implemented art',()=>{
  const rows=matrixEntries();
  assert.equal(rows.length,41);
  assert.equal(new Set(rows.map(r=>r.profile)).size,41);
  assert.equal(rows.filter(r=>r.mode==='paired').length,5);
  assert.equal(rows.filter(r=>r.mode==='mixed').length,20);
  assert.equal(rows.filter(r=>r.mode==='two').length,6);
  assert.deepEqual(rows.filter(r=>r.lab).map(r=>r.profile).sort(),['one:blunt+empty','one:blunt+shield','one:casting+empty','one:casting+shield','one:piercing+empty','one:piercing+shield','one:ranged+empty','one:ranged+shield','one:slashing+empty','one:slashing+shield']);
});
