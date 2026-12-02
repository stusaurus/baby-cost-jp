const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {calculateWithStock,calculateMarketplacePair}=require('../src/static/purchase.js');
const p={verified:true,total:60,price:980};
test('stock exactly covers need, no purchase',()=>{
  const r=calculateWithStock(p,5,30,null,150);
  assert.equal(r.noBuy,true);assert.equal(r.payment,0);assert.equal(r.sets,0);
});
test('stock is subtracted before rounding sets',()=>{
  const r=calculateWithStock(p,5,30,null,30);
  assert.equal(r.shortage,120);assert.equal(r.sets,2);assert.equal(r.payment,1960);
});
test('size review also bounds a zero-stock order',()=>{
  const r=calculateWithStock(p,5,30,10,0);
  assert.equal(r.needed,50);
  assert.equal(r.shortage,50);
  assert.equal(r.sets,1);
  assert.equal(r.payment,980);
  assert.equal(r.surplus,10);
});
test('size review horizon bounds purchase quantity',()=>{
  const r=calculateWithStock(p,5,30,10,5);
  assert.equal(r.needed,50);assert.equal(r.shortage,45);assert.equal(r.sets,1);assert.equal(r.surplus,15);
});
test('missing evidence cannot produce payment when purchase needed',()=>{
  assert.equal(calculateWithStock({},5,30,null,0),null);
});
test('invalid stock rejected',()=>{
  for(const n of [-1,1.5,10001,NaN])assert.equal(calculateWithStock(p,5,30,null,n),null);
});
test('sorting and markup both use stock',()=>{
  const app=fs.readFileSync('src/static/app.js','utf8');
  const render=fs.readFileSync('src/render.py','utf8');
  assert.match(app,/calculateWithStock\(/);
  assert.match(render,/data-purchase-stock/);
});

test('cross-market purchase cost uses full cases and shared stock',()=>{
  const p={daily:6,days:30,sizeDays:null,stock:20};
  assert.deepEqual(calculateMarketplacePair(168,5980,7740,p),
    {sets:1,shortage:160,remaining:8,rakuten:5980,yahoo:7740,difference:1760,cheaper:'rakuten',noBuy:false});
  const r=calculateMarketplacePair(168,5980,7740,{...p,stock:0});
  assert.equal(r.sets,2);assert.equal(r.rakuten,11960);assert.equal(r.yahoo,15480);
  assert.equal(r.remaining,156);assert.equal(r.difference,3520);
});
test('marketplace stock and size horizon prevent unnecessary purchases',()=>{
  const p={daily:6,days:30,sizeDays:14,stock:100};
  const r=calculateMarketplacePair(168,5980,7740,p);
  assert.equal(r.noBuy,true);assert.equal(r.remaining,16);assert.equal(r.sets,0);
  assert.equal(r.rakuten,0);assert.equal(r.yahoo,0);assert.equal(r.cheaper,null);
  const y=calculateMarketplacePair(168,7740,5980,{...p,stock:20});
  assert.equal(y.shortage,64);assert.equal(y.remaining,104);assert.equal(y.cheaper,'yahoo');
});
test('marketplace rejects invalid prices and planner inputs even with sufficient stock',()=>{
  const p={daily:6,days:30,sizeDays:null,stock:200};
  for(const args of [[0,5980,7740,p],[168,0,7740,p],[168,5980,NaN,p],[168,5980,7740,null],[168,5980,7740,{...p,stock:-1}]]){
    assert.equal(calculateMarketplacePair(...args),null);
  }
});

test('stock-only plan reveals excess at a user-selected size change date',()=>{
  const r=calculateWithStock(p,5,30,14,100);
  assert.equal(r.noBuy,true);assert.equal(r.payment,0);
  assert.equal(r.needed,70);assert.equal(r.sizeSurplus,30);
  assert.equal(calculateWithStock(p,5,30,14,70).sizeSurplus,0);
  assert.equal(calculateWithStock(p,5,7,14,40).sizeSurplus,0);
  assert.equal(calculateWithStock(p,5,7,14,80).sizeSurplus,10);
  assert.equal(calculateWithStock(p,5,7,null,80).sizeSurplus,null);
});
