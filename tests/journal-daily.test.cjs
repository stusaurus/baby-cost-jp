const test=require('node:test');
const assert=require('node:assert/strict');
const {indexForDay}=require('../src/static/journal-daily.js');
test('daily discovery changes at Japan midnight and not UTC midnight',()=>{
  const before=indexForDay(new Date('2026-12-02T14:59:59Z'),3);
  const after=indexForDay(new Date('2026-12-02T15:00:00Z'),3);
  assert.equal(after,(before+1)%3);
  assert.equal(indexForDay(new Date('2026-12-03T00:00:00Z'),3),after);
});
test('every article rotates once per cycle; invalid pool is rejected',()=>{
  const start=Date.parse('2026-12-02T15:00:00Z');
  const values=Array.from({length:6},(_,i)=>indexForDay(new Date(start+i*86400000),3));
  assert.equal(new Set(values.slice(0,3)).size,3);
  assert.deepEqual(values.slice(0,3),values.slice(3));
  assert.equal(indexForDay(new Date('invalid'),3),-1);
  assert.equal(indexForDay(new Date(),0),-1);
});
