(() => {
  const root = document.querySelector('[data-play-catalog]');
  if (!root) return;
  const savedKey = 'baby_cost_play_favorites_v1', ageKey = 'baby_cost_age_navigation_v1';
  const all = [...root.querySelectorAll('[data-play-id]')];
  const buttons = [...root.querySelectorAll('[data-play-save]')];
  const status = root.querySelector('[data-play-status]');
  const age = root.querySelector('#play-age');
  const checks = ['no-tools','short','indoor','saved'].map(id=>root.querySelector('#play-'+id));
  const read = key => {try {return localStorage.getItem(key);} catch (_) {return null;}};
  const favorites = () => {try {const value=JSON.parse(read(savedKey));return new Set(Array.isArray(value)?value.filter(x=>typeof x==='string'&&/^[a-z0-9-]{1,64}$/.test(x)).slice(0,3000):[]);}catch(_){return new Set();}};
  let saved = favorites();
  const render = () => {
    for (const button of buttons) {
      button.hidden=false;
      const active=saved.has(button.dataset.playSave);
      button.setAttribute('aria-pressed',String(active));
      button.textContent=active?'♥ 保存済み':'♡ 保存';
    }
    if (!age) return;
    let count=0;
    for (const card of all) {
      const d=card.dataset;
      const show=(!age.value||d.stage===age.value)&&(!checks[0].checked||d.tools==='0')&&(!checks[1].checked||Number(d.minutes)<=3)&&(!checks[2].checked||d.place==='indoor')&&(!checks[3].checked||saved.has(d.playId));
      card.hidden=!show;
      if(show) count++;
    }
    root.querySelector('[data-play-count]').textContent=count+'種類の遊び';
    root.querySelector('[data-play-empty]').hidden=count!==0;
  };
  for(const button of buttons) button.addEventListener('click',()=>{
    const next=new Set(saved), id=button.dataset.playSave;
    if(next.has(id)) next.delete(id); else next.add(id);
    try {localStorage.setItem(savedKey,JSON.stringify([...next]));saved=next;status.textContent=next.has(id)?'この端末に保存しました。':'保存を解除しました。';}
    catch(_){status.textContent='端末に保存できませんでした。遊び方は引き続き読めます。';}
    render();
  });
  if(age){
    const controls=root.querySelector('[data-play-controls]');
    controls.hidden=false;
    const updateToday=()=>{
      const stage=read(ageKey);
      const group=all.filter(card=>card.dataset.stage===stage);
      const target=root.querySelector('[data-play-today-card]');
      const note=root.querySelector('[data-play-today-note]');
      target.replaceChildren();
      if(!group.length){note.textContent='月齢別育児ナビで時期を保存すると、日替わりの遊びが表示されます。下の一覧からも探せます。';return;}
      const parts=new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Tokyo',year:'numeric',month:'numeric',day:'numeric'}).formatToParts(new Date());
      const part=type=>Number(parts.find(p=>p.type===type).value);
      const day=Math.floor(Date.UTC(part('year'),part('month')-1,part('day'))/86400000);
      const card=group[day%group.length];
      target.append(card.querySelector('a').cloneNode(true));
      note.textContent='保存中の時期：'+age.querySelector('option[value="'+stage+'"]').textContent+' ／ 日本時間の日付に合わせて選びました。';
    };
    const stage=read(ageKey);
    if([...age.options].some(o=>o.value===stage)) age.value=stage;
    controls.addEventListener('change',render);
    root.querySelector('[data-play-reset]').addEventListener('click',()=>{age.value='';checks.forEach(c=>c.checked=false);render();});
    window.addEventListener('pageshow',()=>{saved=favorites();updateToday();render();});
    updateToday();
  }else window.addEventListener('pageshow',()=>{saved=favorites();render();});
  render();
})();
