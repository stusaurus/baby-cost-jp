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
