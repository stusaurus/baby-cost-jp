// Rotate reviewed editorial cards by Japan calendar day; no generated claims or storage.
((root)=>{
  function indexForDay(date,count){
    if(!(date instanceof Date)||!Number.isFinite(date.getTime())||!Number.isSafeInteger(count)||count<1)return -1;
    const epochDay=Math.floor((date.getTime()+9*3600000)/86400000);
    return ((epochDay%count)+count)%count;
  }
  if(typeof module!=='undefined'&&module.exports)module.exports={indexForDay};
  if(typeof document==='undefined')return;
  const box=document.querySelector('[data-journal-daily]');
  if(!box)return;
  const items=[...box.querySelectorAll('[data-daily-card]')];
  const update=()=>{
    const i=indexForDay(new Date(),items.length);
    if(i<0)return;
    items.forEach((el,j)=>{el.hidden=i!==j});
    box.querySelector('[data-daily-date]').textContent=new Intl.DateTimeFormat('ja-JP',{timeZone:'Asia/Tokyo',month:'long',day:'numeric'}).format(new Date())+'の読みもの';
    box.dataset.dailyReady='true';
  };
  update();
  document.addEventListener('visibilitychange',()=>{if(!document.hidden)update()});
})(typeof window==='undefined'?globalThis:window);
