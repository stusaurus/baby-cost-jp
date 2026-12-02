// Calendar arithmetic only, no diagnosis, storage, or transmission of dates.
((root)=>{
  const DAY=86400000;
  const parse=s=>{
    if(typeof s!=='string'||!/^\d{4}-\d{2}-\d{2}$/.test(s))return null;
    const [y,m,d]=s.split('-').map(Number);
    if(y<1900||y>9999||m<1||m>12||d<1||d>31)return null;
    const t=new Date(Date.UTC(y,m-1,d));
    return t.getUTCFullYear()===y&&t.getUTCMonth()===m-1&&t.getUTCDate()===d?t:null;
  };
  const anniversary=(birth,months)=>{
    const month=birth.getUTCMonth()+months,y=birth.getUTCFullYear()+Math.floor(month/12),m=month%12;
    const last=new Date(Date.UTC(y,m+1,0)).getUTCDate();
    return new Date(Date.UTC(y,m,Math.min(birth.getUTCDate(),last)));
  };
  const calculate=(birthDate,asOf)=>{
    const b=parse(birthDate),a=parse(asOf);
    if(!b||!a||a<b)return null;
    let months=(a.getUTCFullYear()-b.getUTCFullYear())*12+a.getUTCMonth()-b.getUTCMonth();
    if(anniversary(b,months)>a)months--;
    const days=(a-b)/DAY;
    return {days,months,extraDays:(a-anniversary(b,months))/DAY,years:Math.floor(months/12),remainingMonths:months%12,weeks:Math.floor(days/7),weekDays:days%7};
  };
  if(typeof module!=='undefined'&&module.exports)module.exports={calculate};
  if(typeof document==='undefined')return;
  const box=document.querySelector('[data-baby-age]');
  if(!box)return;
  const localToday=()=>{
    const d=new Date();
    return [d.getFullYear(),String(d.getMonth()+1).padStart(2,'0'),String(d.getDate()).padStart(2,'0')].join('-');
  };
  const birth=box.querySelector('[data-age-birth]'),date=box.querySelector('[data-age-date]'),result=box.querySelector('[data-age-result]'),error=box.querySelector('[data-age-error]');
  date.value=localToday();
  const update=()=>{
    const r=calculate(birth.value,date.value);
    result.hidden=!r;
    error.textContent=r?'':birth.value?'日付を確認してください。計算日は誕生日以降に設定してください。':'誕生日を入力してください。';
    if(!r){for(const field of result.querySelectorAll('[data-age-value]'))field.textContent='';return}
    result.querySelector('[data-age-value="days"]').textContent=r.days.toLocaleString('ja-JP')+'日';
    result.querySelector('[data-age-value="months"]').textContent=r.months+'か月 '+r.extraDays+'日';
    result.querySelector('[data-age-value="years"]').textContent=r.years+'歳 '+r.remainingMonths+'か月';
    result.querySelector('[data-age-value="weeks"]').textContent=r.weeks+'週 '+r.weekDays+'日';
  };
  for(const el of [birth,date])el.addEventListener('input',update);
  box.querySelector('[data-age-today]').addEventListener('click',()=>{date.value=localToday();update()});
  box.querySelector('[data-age-clear]').addEventListener('click',()=>{birth.value='';date.value=localToday();update();birth.focus()});
  update();
})(typeof window==='undefined'?globalThis:window);
