const test=require('node:test');
const assert=require('node:assert/strict');
const {normalize,summarize}=require('../src/static/outing-checklist.js');
test('only recognized item IDs and statuses are restored',()=>{
  assert.deepEqual(normalize(['diapers','wipes','clothes'],{diapers:'ready',wipes:'invalid',clothes:'skip',private:'never stored'}),{diapers:'ready',wipes:'todo',clothes:'skip'});
  assert.deepEqual(normalize(['diapers'],null),{diapers:'todo'});
  assert.deepEqual(normalize(['diapers'],['ready']),{diapers:'todo'});
});
test('prepared, unnecessary and unchecked are counted separately',()=>{
  assert.deepEqual(summarize({diapers:'ready',wipes:'skip',clothes:'todo'}),{total:3,ready:1,skip:1,todo:1});
});

const fs=require('node:fs');
const {JSDOM}=require('jsdom');
const script=fs.readFileSync('src/static/outing-checklist.js','utf8');
function mount({saved,blocked=false}={}){
  const dom=new JSDOM('<section data-outing-checklist><label><select data-outing-item="diapers"><option value="todo">未確認</option><option value="ready">準備済み</option><option value="skip">今回は不要</option></select></label><label><select data-outing-item="wipes"><option value="todo">未確認</option><option value="ready">準備済み</option><option value="skip">今回は不要</option></select></label><progress data-outing-progress></progress><p data-outing-summary></p><button data-outing-reset>reset</button><p data-outing-storage>local</p></section>',{url:'https://example.test/',runScripts:'outside-only'});
  const w=dom.window;
  if(saved)w.localStorage.setItem('baby-cost-outing-checklist-v1',JSON.stringify(saved));
  if(blocked)Object.defineProperty(w,'localStorage',{get(){throw new Error('blocked')}});
  w.eval(script);
  const select=id=>w.document.querySelector('[data-outing-item="'+id+'"]');
  const change=(id,value)=>{select(id).value=value;select(id).dispatchEvent(new w.Event('change',{bubbles:true}))};
  return {w,select,change,summary:()=>w.document.querySelector('[data-outing-summary]').textContent,progress:()=>w.document.querySelector('[data-outing-progress]').value,reset:()=>w.document.querySelector('[data-outing-reset]').click()};
}
test('saved statuses restore and reset; no unrelated data persists',()=>{
  const m=mount({saved:{diapers:'ready',wipes:'invalid',other:'private'}});
  try{
    assert.equal(m.select('diapers').value,'ready');
    assert.equal(m.select('wipes').value,'todo');
    m.change('wipes','skip');
    assert.match(m.summary(),/準備済み 1項目 \/ 今回は不要 1項目 \/ 未確認 0項目/);
    assert.equal(m.progress(),2);
    assert.deepEqual(JSON.parse(m.w.localStorage.getItem('baby-cost-outing-checklist-v1')),{diapers:'ready',wipes:'skip'});
    m.reset();
    assert.equal(m.progress(),0);
    assert.deepEqual(JSON.parse(m.w.localStorage.getItem('baby-cost-outing-checklist-v1')),{diapers:'todo',wipes:'todo'});
  }finally{m.w.close()}
});
test('storage denied still permits checklist use and reset',()=>{
  const m=mount({blocked:true});
  try{
    m.change('diapers','ready');
    assert.equal(m.progress(),1);
    assert.match(m.w.document.querySelector('[data-outing-storage]').textContent,/ブラウザ保存を利用できません/);
    m.reset();
    assert.equal(m.progress(),0);
  }finally{m.w.close()}
});
