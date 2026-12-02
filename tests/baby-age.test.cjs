const test=require('node:test');
const assert=require('node:assert/strict');
const {calculate}=require('../src/static/baby-age.js');
test('birth date is day zero; elapsed date is independent of time zones',()=>{
  assert.deepEqual(calculate('2026-12-02','2026-12-02'),{days:0,months:0,extraDays:0,years:0,remainingMonths:0,weeks:0,weekDays:0});
  assert.equal(calculate('2026-03-07','2026-03-09').days,2);
});
test('month-end anniversaries clamp without drifting in later months',()=>{
  assert.equal(calculate('2026-01-31','2026-02-27').months,0);
  assert.equal(calculate('2026-01-31','2026-02-28').months,1);
  assert.equal(calculate('2026-01-31','2026-03-30').months,1);
  assert.equal(calculate('2026-01-31','2026-03-30').extraDays,30);
  assert.equal(calculate('2026-01-31','2026-03-31').months,2);
});
test('leap years, year boundary and invalid dates',()=>{
  const r=calculate('2024-02-29','2025-02-28');
  assert.equal(r.months,12);assert.equal(r.days,365);assert.equal(r.years,1);
  assert.equal(calculate('2026-11-02','2026-12-02').days,30);
  for(const dates of [['2025-02-29','2026-01-01'],['2026-04-31','2026-05-01'],['2026-12-03','2026-12-02'],['','2026-12-02']])assert.equal(calculate(...dates),null);
});
