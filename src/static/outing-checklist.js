// The checklist stores only fixed item identifiers and their status locally.
((root)=>{
  const key='baby-cost-outing-checklist-v1';
  const valid=new Set(['todo','ready','skip']);
  function normalize(ids,raw){
    const source=raw&&typeof raw==='object'&&!Array.isArray(raw)?raw:{};
    return Object.fromEntries(ids.map(id=>[id,Object.hasOwn(source,id)&&valid.has(source[id])?source[id]:'todo']));
  }
  function summarize(state){
    const values=Object.values(state);
    return {total:values.length,ready:values.filter(v=>v==='ready').length,skip:values.filter(v=>v==='skip').length,todo:values.filter(v=>v==='todo').length};
  }
  if(typeof module!=='undefined'&&module.exports)module.exports={normalize,summarize};
  if(typeof document==='undefined')return;
  const box=document.querySelector('[data-outing-checklist]');
  if(!box)return;
  const fields=[...box.querySelectorAll('[data-outing-item]')],ids=fields.map(f=>f.dataset.outingItem);
  let raw=null,persisted=true;
  try{raw=JSON.parse(root.localStorage.getItem(key)||'null')}catch(_){persisted=false}
  let state=normalize(ids,raw);
  const render=()=>{
    fields.forEach(f=>{f.value=state[f.dataset.outingItem];f.closest('label').dataset.outingState=f.value});
    const s=summarize(state),progress=box.querySelector('[data-outing-progress]');
    progress.max=s.total;progress.value=s.ready+s.skip;
    box.querySelector('[data-outing-summary]').textContent='準備済み '+s.ready+'項目 / 今回は不要 '+s.skip+'項目 / 未確認 '+s.todo+'項目';
    if(!persisted)box.querySelector('[data-outing-storage]').textContent='この環境ではブラウザ保存を利用できません。ページを開いている間だけ状態を保持します。準備の十分性や安全性を保証するリストではありません。';
  };
  const save=()=>{try{root.localStorage.setItem(key,JSON.stringify(state));persisted=true}catch(_){persisted=false}render()};
  fields.forEach(f=>f.addEventListener('change',()=>{if(valid.has(f.value)){state[f.dataset.outingItem]=f.value;save()}}));
  box.querySelector('[data-outing-reset]').addEventListener('click',()=>{state=normalize(ids,null);save()});
  render();
})(typeof window==='undefined'?globalThis:window);
