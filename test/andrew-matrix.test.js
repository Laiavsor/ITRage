import {test} from 'node:test';
import assert from 'node:assert/strict';
import {matrixEntries} from '../src/andrew-matrix.js';

test('matrix shows all 41 valid equipment profiles and all implemented art',()=>{
  const rows=matrixEntries();
  assert.equal(rows.length,41);
  assert.equal(new Set(rows.map(r=>r.profile)).size,41);
  assert.equal(rows.filter(r=>r.mode==='paired').length,5);
  assert.equal(rows.filter(r=>r.mode==='mixed').length,20);
  assert.equal(rows.filter(r=>r.mode==='two').length,6);
  assert.equal(rows.filter(r=>r.lab).length,41);
  assert.equal(new Set(rows.map(r=>r.lab)).size,41);
});
