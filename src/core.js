'use strict';
const MIN=60000,DAY=864e5,pad=n=>String(n).padStart(2,'0');
const ymd=d=>{d=new Date(d);return d.getFullYear()+'-'+pad(d.getMonth()+1)+'-'+pad(d.getDate())};
const at=(day,hm)=>{const [y,m,d]=day.split('-').map(Number),[h,mi]=hm.split(':').map(Number);return new Date(y,m-1,d,h,mi).getTime()};
const addDays=(day,n)=>{const [y,m,d]=day.split('-').map(Number);return ymd(new Date(y,m-1,d+n))};
const dow=day=>new Date(at(day,'12:00')).getDay();
const ceil5=t=>Math.ceil(t/(5*MIN))*5*MIN;
const uid=()=>Math.random().toString(36).slice(2,9);
const fresh=()=>({v:1,settings:{start:'08:00',end:'17:00',days:[1,2,3,4,5],lunchOn:true,lunch:'12:00',lunchLen:60,focus:45,brk:10,longBrk:20,longEvery:3,before:5,after:10,cap:6,sound:true,notify:false,theme:'auto',sort:'pri',lunchMove:true,backupHours:2,siteDays:[],travel:0},
 cloud:{client:'',tenant:'',gov:false},projects:[],tasks:[],blocks:[],off:[],place:{},sessions:[],lunch:{},ignored:[],active:null,lastSync:null,lastBackup:null,welcomed:false});

/* ---- time off ---- */
const offFor=(st,day)=>(st.off||[]).filter(o=>day>=o.from&&day<=o.to);
function dayOff(st,day){ // the whole workday is off: entered here, or an all-day Out of Office event from Outlook
  const s=st.settings;if(offFor(st,day).some(o=>!o.a||(o.a<=s.start&&o.z>=s.end)))return true;
  return st.blocks.some(b=>b.off&&!st.ignored.includes(b.id)&&b.start<=at(day,s.start)&&b.end>=at(day,s.end));
}
const isWork=(st,day)=>st.settings.days.includes(dow(day))&&!dayOff(st,day);
const lastWork=(st,day)=>{let d=day;for(let i=0;i<60&&!isWork(st,d);i++)d=addDays(d,-1);return d};

/* ---- where work happens: a task is 'site' (in person), 'home' or 'any'; a day is home, on site, or on site for part of it ---- */
const placeOf=(st,t)=>{if(t.place)return t.place;const p=st.projects.find(p=>p.id===t.project);return p&&p.place||'any'};
const dayPlace=(st,day)=>st.place[day]||{at:st.settings.siteDays.includes(dow(day))?'site':'home'};
function siteWin(st,day){const p=dayPlace(st,day);if(p.at!=='site'||!isWork(st,day))return null;return p.a?[at(day,p.a),at(day,p.z)]:[at(day,'00:00'),at(addDays(day,1),'00:00')]}

/* ---- repeating tasks: finishing one brings it back on its next workday ---- */
const REPEATS={d1:'Every workday',d2:'Every other workday',w1:'Every week',w2:'Every 2 weeks',m1:'Every month'};
function nextTurn(st,rep,day){
  const roll=d=>{for(let i=0;i<120&&!isWork(st,d);i++)d=addDays(d,1);return d};
  if(rep==='d1')return roll(addDays(day,1));if(rep==='d2')return roll(addDays(roll(addDays(day,1)),1));
  if(rep==='w1')return roll(addDays(day,7));if(rep==='w2')return roll(addDays(day,14));
  const [y,m,d]=day.split('-').map(Number);return roll(ymd(new Date(y,m,Math.min(d,new Date(y,m+1,0).getDate()))));
}

/* ---- calendar blocks for one day ---- */
function busyFor(st,day){
  const out=[],s=st.settings,wd=isWork(st,day),d0=at(day,'00:00'),d1=at(addDays(day,1),'00:00');
  const lo=st.lunch[day];
  if(wd&&lo!==null&&(lo||s.lunchOn)){const h=(lo&&lo.start)||s.lunch,l=(lo&&lo.len)||s.lunchLen;const a=at(day,h);out.push({s:a,e:a+l*MIN,title:'Lunch',kind:'lunch',id:'lunch'})}
  for(const b of st.blocks){
    if(st.ignored.includes(b.id))continue;
    if(!b.repeat||b.repeat==='none'){if(b.start<d1&&b.end>d0)out.push({s:Math.max(b.start,d0),e:Math.min(b.end,d1),title:b.title,kind:b.kind,id:b.id,src:b.src,made:b.made});continue}
    const first=ymd(b.start);if(day<first||(b.skip||[]).includes(day))continue;
    if(b.repeat==='workdays'&&!wd)continue;
    if(b.repeat==='weekly'&&dow(day)!==dow(first))continue;
    const x=new Date(b.start),a=at(day,pad(x.getHours())+':'+pad(x.getMinutes()));
    out.push({s:a,e:a+(b.end-b.start),title:b.title,kind:b.kind,id:b.id,rep:true,made:b.made});
  }
  {const p=dayPlace(st,day),tr=s.travel*MIN;if(wd&&tr&&p.at==='site'&&p.a){const a=at(day,p.a),z=at(day,p.z);
    out.push({s:a-tr,e:a,title:'Travel to site',kind:'travel',id:'place'},{s:z,e:z+tr,title:'Travel home',kind:'travel',id:'place'})}}
  for(const o of offFor(st,day))if(s.days.includes(dow(day))||o.a)out.push({s:at(day,o.a||s.start),e:at(day,o.z||s.end),title:o.title||'Time off',kind:'off',id:'off-'+o.id});
  {const i=out.findIndex(b=>b.id==='lunch');if(i>=0&&out.some(o=>o.kind==='off'&&o.s<out[i].e&&o.e>out[i].s))out.splice(i,1)} // no lunch block inside time off
  // a lunch block made by hand replaces the usual one that day
  if(out.some(b=>b.kind==='lunch'&&b.id!=='lunch')){const i=out.findIndex(b=>b.id==='lunch');if(i>=0)out.splice(i,1)}
  if(s.lunchMove)for(const l of out.filter(b=>b.kind==='lunch'&&!b.src))moveLunch(l,out.filter(b=>b!==l),at(day,s.start),at(day,s.end));
  return out.sort((a,b)=>a.s-b.s||b.e-a.e);
}
/* slide lunch to right after the meeting, or right before it; at most 3 hours later or 2 hours earlier */
function moveLunch(l,others,lo,hi){
  const L=l.e-l.s,hit=t=>others.find(b=>b.s<t+L&&b.e>t),was=l.s;if(!hit(was))return;
  let a=was,b=was,x;
  while(a+L<=hi&&(x=hit(a)))a=ceil5(x.e);
  while(b>=lo&&(x=hit(b)))b=Math.floor(x.s/(5*MIN))*5*MIN-L;
  const made=Math.max(0,...others.filter(o=>o.s<was+L&&o.e>was).map(o=>o.made||0)); // never earlier than when the block was added
  const to=a>=lo&&a+L<=hi&&a-was<=180*MIN?a:b>=Math.max(lo,made)&&was-b<=120*MIN?b:null;
  if(to===null){l.stuck=true;return}
  l.s=to;l.e=to+L;l.moved=true;
}
const dueOf=(st,t)=>{if(t.due)return t.due;const p=st.projects.find(p=>p.id===t.project);return p&&p.due||''};
const remOf=t=>t.done?0:Math.max(t.est-t.spent,t.spent?15:5);
/* steps: a task in step 3 waits for everything in steps 1 and 2 of its project; stage 0 can happen any time */
const stageOf=(st,t)=>t.stage>0&&st.projects.some(p=>p.id===t.project)?t.stage:0;
const blockers=(st,t)=>{const n=stageOf(st,t);return n<2?[]:st.tasks.filter(x=>x.project===t.project&&!x.done&&x.stage>0&&x.stage<n).sort((a,b)=>a.stage-b.stage||a.created-b.created)};
const maxStage=(st,p)=>Math.max(0,...st.tasks.filter(t=>t.project===p).map(t=>t.stage||0));
/* order of work: 0 marked first, 1 due today (or needed ahead of high priority to make its date), 2 high priority, 3 nearest due date */
let boost=new Set();
function ordered(st,now=Date.now(),mode={boost}){
  const today=ymd(now),open=st.tasks.filter(t=>!t.done),u=new Map();
  for(const t of open){const due=dueOf(st,t)||'9999';
    u.set(t,{due,pri:t.pri,cls:t.pin?0:mode.dueOnly?3:mode.boost.has(t.id)||(due!=='9999'&&lastWork(st,due)<=today)?1:t.pri===1?2:3})}
  const own=new Map([...u].map(([t,x])=>[t,{...x}]));
  // a task is as urgent as the most urgent task waiting on it
  for(const t of open)for(const b of blockers(st,t)){const x=u.get(b),y=own.get(t);x.cls=Math.min(x.cls,y.cls);if(y.due<x.due)x.due=y.due;x.pri=Math.min(x.pri,y.pri)}
  ordered.urgency=u;
  return open.sort((a,b)=>{const x=u.get(a),y=u.get(b);
    return x.cls-y.cls||(x.due<y.due?-1:x.due>y.due?1:0)||x.pri-y.pri||(stageOf(st,a)||1)-(stageOf(st,b)||1)||a.created-b.created});
}
/* high priority goes first, unless that would make a task late that could have been on time: then that task moves ahead */
function buildPlan(st,now,horizon=90){
  const missed=p=>Object.keys(p.late).filter(id=>p.late[id]!=='far');
  const byDate=layPlan(st,now,horizon,{dueOnly:true}),ok=new Set(missed(byDate)),b=new Set();let p;
  for(let i=0;i<=st.tasks.length;i++){
    p=layPlan(st,now,horizon,{boost:b});
    const hurt=missed(p).filter(id=>!ok.has(id));if(!hurt.length){boost=b;return p}
    const add=hurt.filter(id=>!b.has(id));if(!add.length)break;add.forEach(id=>b.add(id));
  }
  boost=b;return byDate;
}
/* ---- the scheduler: due dates first, focus chunks, breaks, around busy time ---- */
function layPlan(st,now,horizon,mode){
  const s=st.settings,today=ymd(now),q=ordered(st,now,mode).map(t=>({t,due:dueOf(st,t),urg:ordered.urgency.get(t),rem:remOf(t),place:placeOf(st,t)}));
  for(const x of q){const b=blockers(st,x.t);x.wait=q.filter(y=>b.includes(y.t));x.last=x.urg.due==='9999'?'9999':lastWork(st,x.urg.due)} // due while off counts as due the last workday before
  const days=[],first={},finish={},A=st.active;
  for(let i=0;i<horizon;i++){
    const day=addDays(today,i),work=isWork(st,day),busy=busyFor(st,day),segs=[];
    const left=q.some(x=>x.rem>0);
    if(!left&&i>14)break;
    let S=at(day,s.start),E=at(day,s.end),cur=S,used=0;
    if(i===0){
      cur=Math.max(S,ceil5(now));
      for(const x of st.sessions)if(ymd(x.start)===day&&x.task)used+=x.min;
      if(A){
        let end=A.start+A.len*MIN;
        const nx=busy.find(b=>b.s>now);
        if(A.kind==='focus'){
          if(nx&&nx.s-s.before*MIN>now)end=Math.min(end,nx.s-s.before*MIN);
          end=Math.max(end,ceil5(now+1));
          const x=q.find(x=>x.t.id===A.task);
          if(x){const len=Math.round((end-A.start)/MIN);x.rem=x.rem-len<5?0:x.rem-len;used+=len;segs.push({kind:'task',id:x.t.id,s:A.start,e:end,on:true});first[x.t.id]=A.start;finish[x.t.id]=end;
            if(x.rem>0||q.some(y=>y.rem>0)){segs.push({kind:'break',s:end,e:end+s.brk*MIN});end+=s.brk*MIN}}
        }else{end=Math.max(end,ceil5(now));segs.push({kind:'break',s:A.start,e:end,on:true})}
        cur=Math.max(S,ceil5(end));
      }
    }
    if(work&&cur<E){
      const free=[];let c=cur;
      for(const b of busy){
        const L=['lunch','off','travel'].includes(b.kind),bs=b.s-(L?0:s.before*MIN),be=b.e+(L?0:s.after*MIN);
        if(bs>c)free.push([c,Math.min(bs,E)]);
        c=Math.max(c,ceil5(be));if(c>=E)break;
      }
      if(c<E)free.push([c,E]);
      let count=0,since=0,lastZ=0;
      const w=siteWin(st,day),cut=[]; // split open time where you arrive or leave
      for(const [a,z] of free){const m=w?[a,...w.filter(t=>t>a&&t<z),z]:[a,z];for(let k=1;k<m.length;k++)cut.push([m[k-1],m[k]])}
      for(const [a,z] of cut){
        const here=!!w&&a>=w[0]&&z<=w[1];if(a!==lastZ)since=0;lastZ=z;
        // on site, in-person work goes first; only work that must happen now to be on time stays ahead of it
        const rank=x=>x.urg.cls<=1?0:x.place==='site'?1:2,line=here&&!mode.dueOnly?[...q].sort((x,y)=>rank(x)-rank(y)):q;
        let c=a;
        while(c<z){
          const room=Math.floor((z-c)/MIN);if(room<5)break;
          let hit=null,len=0;
          for(const x of line){
            if(x.place!=='any'&&(x.place==='site')!==here)continue;
            if(x.rem<=0||(x.t.notBefore&&x.t.notBefore>day)||x.t.hold>c||x.wait.some(y=>y.rem>0))continue;
            const quota=Math.max(0,s.focus-since);
            let n=Math.min(x.rem,quota,room);
            if(x.rem-n<10&&x.rem<=quota+10&&x.rem<=room)n=x.rem;
            if(n<Math.min(15,x.rem))continue;
            if(used+n>s.cap*60&&!(x.last<=day)&&x.urg.cls!==0)continue;
            hit=x;len=n;break;
          }
          if(!hit){
            // nothing else fits: skip ahead to when a task set aside for later may start again
            const h=Math.min(...q.filter(x=>x.rem>0&&x.t.hold>c&&x.t.hold<z).map(x=>ceil5(x.t.hold)));if(h<z){c=h;since=0;continue}
            if(since>0&&room>s.brk+5&&q.some(x=>x.rem>0)){segs.push({kind:'break',s:c,e:c+s.brk*MIN});c+=s.brk*MIN;since=0;count++;continue}
            break;
          }
          const slot=Math.min(Math.max(10,Math.ceil(len/5)*5),room);
          segs.push({kind:'task',id:hit.t.id,s:c,e:c+slot*MIN});
          if(!(hit.t.id in first))first[hit.t.id]=c;
          c+=slot*MIN;finish[hit.t.id]=c;hit.rem-=len;used+=len;since+=slot;
          if(since>=20&&q.some(x=>x.rem>0)){
            count++;const L=count%s.longEvery===0?s.longBrk:s.brk;
            if(c+(L+5)*MIN>z)break;
            segs.push({kind:'break',s:c,e:c+L*MIN,long:L===s.longBrk&&L!==s.brk});c+=L*MIN;since=0;
          }
        }
        const l=segs[segs.length-1];if(l&&l.kind==='break'&&!l.on)segs.pop();
      }
    }
    days.push({day,work,busy,segs,used});
  }
  const late={};
  for(const x of q){const f=finish[x.t.id];if(x.rem>0)late[x.t.id]=x.due?'none':'far';else if(x.due&&f>Math.max(at(x.due,s.end),0))late[x.t.id]=x.due<today?'over':'late'}
  return{days,first,finish,late,needSite:q.filter(x=>x.rem>0&&x.place==='site').map(x=>x.t.id)};
}

/* ---- quick capture: "Patch switches 45m by fri !high #network" ---- */
function parseCapture(txt,projects,now){
  let s=' '+txt+' ',o={est:30,pri:2,due:'',project:'',newProject:'',place:'',repeat:''},m;
  const today=ymd(now);
  if(m=s.match(/\s(\d+(?:\.\d+)?)\s*h(?:(?:ou)?rs?)?(?:\s*(\d+)\s*m(?:in(?:ute)?s?)?)?(?=\s)/i)){o.est=Math.round(m[1]*60+ +(m[2]||0));s=s.replace(m[0],' ');o.hasEst=1}
  else if(m=s.match(/\s(\d+)\s*m(?:in(?:ute)?s?)?(?=\s)/i)){o.est=+m[1];s=s.replace(m[0],' ');o.hasEst=1}
  o.est=Math.min(6000,Math.max(5,o.est));
  if(m=s.match(/\s!(high|low|normal)?(?=\s)/i)){o.pri={low:3,normal:2}[(m[1]||'high').toLowerCase()]||1;s=s.replace(m[0],' ')}
  if(m=s.match(/\s@(site|onsite|on-site|office|inperson|in-person|home|wfh|anywhere)(?=\s)/i)){o.place={home:'home',wfh:'home',anywhere:'any'}[m[1].toLowerCase()]||'site';s=s.replace(m[0],' ')}
  if(m=s.match(/\severy\s+(workday|day|other\s+(?:work)?day|week|2\s+weeks|two\s+weeks|month)(?=\s)/i)){const k=m[1].toLowerCase();o.repeat=/other/.test(k)?'d2':/day/.test(k)?'d1':/weeks/.test(k)?'w2':k==='week'?'w1':'m1';s=s.replace(m[0],' ')}
  const h=s.indexOf(' #');
  if(h>=0){
    const rest=s.slice(h+2),low=rest.toLowerCase();
    const p=[...projects].sort((a,b)=>b.name.length-a.name.length).find(p=>low.startsWith(p.name.toLowerCase()+' '));
    if(p){o.project=p.id;s=s.slice(0,h+1)+rest.slice(p.name.length)}
    else{const w=rest.match(/^\S+/);if(w){const q=projects.find(p=>p.name.toLowerCase().startsWith(w[0].toLowerCase()));if(q)o.project=q.id;else o.newProject=w[0].replace(/[-_]/g,' ');s=s.slice(0,h+1)+rest.slice(w[0].length)}}
  }
  const wd=['sun','mon','tue','wed','thu','fri','sat'];
  if(m=s.match(/\s(?:by|due)\s+(today|tomorrow|(?:sun|mon|tue|wed|thu|fri|sat)[a-z]*|\d{1,2}\/\d{1,2}(?:\/\d{2,4})?)(?=\s)/i)){
    const k=m[1].toLowerCase();
    if(k==='today')o.due=today;else if(k==='tomorrow')o.due=addDays(today,1);
    else if(/\d/.test(k)){const [a,b,y]=k.split('/').map(Number);let Y=y?(y<100?2000+y:y):+today.slice(0,4);const t=new Date(Y,a-1,b);
      if(t.getMonth()===a-1){o.due=ymd(t);if(!y&&o.due<today)o.due=ymd(new Date(Y+1,a-1,b))}}
    else o.due=addDays(today,(wd.indexOf(k.slice(0,3))-dow(today)+7)%7);
    if(o.due)s=s.replace(m[0],' ');
  }
  o.title=s.replace(/\s+/g,' ').trim();return o;
}

/* ---- .ics import ---- */
const WINTZ={'Central Standard Time':'America/Chicago','Eastern Standard Time':'America/New_York','Mountain Standard Time':'America/Denver','US Mountain Standard Time':'America/Phoenix','Pacific Standard Time':'America/Los_Angeles','Alaskan Standard Time':'America/Anchorage','Hawaiian Standard Time':'Pacific/Honolulu','Atlantic Standard Time':'America/Halifax','Canada Central Standard Time':'America/Regina','UTC':'UTC','GMT Standard Time':'Europe/London','Greenwich Standard Time':'Atlantic/Reykjavik','W. Europe Standard Time':'Europe/Berlin','Romance Standard Time':'Europe/Paris','Central Europe Standard Time':'Europe/Budapest','India Standard Time':'Asia/Kolkata','Singapore Standard Time':'Asia/Singapore','Tokyo Standard Time':'Asia/Tokyo','China Standard Time':'Asia/Shanghai','AUS Eastern Standard Time':'Australia/Sydney'};
const fmts={};
function zoned(w,tz){ // wall clock {y,m,d,h,i} in tz -> epoch
  const u=Date.UTC(w.y,w.m-1,w.d,w.h,w.i);
  if(tz==='UTC')return u;
  if(!tz)return new Date(w.y,w.m-1,w.d,w.h,w.i).getTime();
  const f=fmts[tz]||(fmts[tz]=new Intl.DateTimeFormat('en-US',{timeZone:tz,hourCycle:'h23',year:'numeric',month:'numeric',day:'numeric',hour:'numeric',minute:'numeric'}));
  const off=t=>{const p={};f.formatToParts(t).forEach(x=>p[x.type]=+x.value);return Date.UTC(p.year,p.month-1,p.day,p.hour,p.minute)-t};
  let t=u-off(u);return u-off(t);
}
function parseICS(text,now,ahead=28){
  const lines=text.replace(/\r?\n[ \t]/g,'').split(/\r?\n/),evs=[];let e=null,sub=0,oddTz=new Set();
  for(const l of lines){
    if(l==='BEGIN:VEVENT'){e={ex:[]};continue}
    if(!e)continue;
    if(l==='END:VEVENT'){evs.push(e);e=null;continue}
    if(l.startsWith('BEGIN:')){sub++;continue}if(l.startsWith('END:')){sub--;continue}if(sub)continue;
    const m=l.match(/^([^:;]+)((?:;[^=;:]+=(?:"[^"]*"|[^;:]*))*):(.*)$/);if(!m)continue;
    const k=m[1].toUpperCase(),v=m[3],par={};m[2].split(/;(?=[^"]*(?:"[^"]*"[^"]*)*$)/).filter(Boolean).forEach(p=>{const i=p.indexOf('=');par[p.slice(0,i).toUpperCase()]=p.slice(i+1).replace(/"/g,'')});
    if(['DTSTART','DTEND','EXDATE','RECURRENCE-ID'].includes(k)){
      for(const one of v.split(',')){const p=one.match(/^(\d{4})(\d\d)(\d\d)(?:T(\d\d)(\d\d)\d\d(Z?))?/);if(!p)continue;
        let tz=p[6]?'UTC':par.TZID||'';if(tz&&tz!=='UTC'){tz=WINTZ[tz]||tz;try{new Intl.DateTimeFormat('en-US',{timeZone:tz})}catch(x){oddTz.add(tz);tz=''}}
        const w={y:+p[1],m:+p[2],d:+p[3],h:+(p[4]||0),i:+(p[5]||0)},r={w,tz,date:!p[4],t:zoned(w,tz)};
        if(k==='DTSTART')e.s=r;else if(k==='DTEND')e.e=r;else if(k==='EXDATE')e.ex.push(r.date?ymd(r.t):r.t);else e.rid=r.t}
    }else if(k==='DURATION'){const p=v.match(/P(?:(\d+)W)?(?:(\d+)D)?(?:T(?:(\d+)H)?(?:(\d+)M)?)?/);if(p)e.dur=((+(p[1]||0)*7+ +(p[2]||0))*1440+ +(p[3]||0)*60+ +(p[4]||0))*MIN}
    else e[k]=v;
  }
  const from=at(ymd(now),'00:00'),to=from+ahead*DAY,out=[];let skipped=0;
  const over=new Set(evs.filter(x=>x.rid).map(x=>x.UID+'|'+x.rid));
  for(const x of evs){
    if(!x.s)continue;
    const title=(x.SUMMARY||'Busy').replace(/\\n/gi,' ').replace(/\\([,;\\])/g,'$1');
    const bs=x['X-MICROSOFT-CDO-BUSYSTATUS'];
    if(x.STATUS==='CANCELLED'||x.TRANSP==='TRANSPARENT'||bs==='FREE'||(x.s.date&&bs!=='OOF')||/^\[Plan\]/.test(title)){if(!/^\[Plan\]/.test(title))skipped++;continue}
    const dur=x.e?x.e.t-x.s.t:x.dur||(x.s.date?DAY:30*MIN);if(dur<=0)continue;
    const push=t=>{if(t<to&&t+dur>now)out.push({title,start:t,end:t+dur,key:(x.UID||title)+'|'+t,off:x.s.date})};
    if(!x.RRULE||x.rid){push(x.s.t);continue}
    const R={};x.RRULE.split(';').forEach(p=>{const[a,b]=p.split('=');R[a]=b});
    const n=+(R.INTERVAL||1),W=x.s.w,base=Date.UTC(W.y,W.m-1,W.d),names=['SU','MO','TU','WE','TH','FR','SA'];
    const by=R.BYDAY?R.BYDAY.split(',').map(b=>({n:parseInt(b)||0,d:names.indexOf(b.slice(-2))})):null;
    const wk=names.indexOf(R.WKST||'MO'),wkOf=u=>Math.floor((u-((new Date(u).getUTCDay()-wk+7)%7)*DAY)/DAY/7);
    let until=Infinity;if(R.UNTIL){const p=R.UNTIL.match(/(\d{4})(\d\d)(\d\d)(?:T(\d\d)(\d\d)\d\d(Z?))?/);until=p[4]?zoned({y:+p[1],m:+p[2],d:+p[3],h:+p[4],i:+p[5]},p[6]?'UTC':x.s.tz):zoned({y:+p[1],m:+p[2],d:+p[3],h:23,i:59},x.s.tz)}
    let c=0;const max=+(R.COUNT||Infinity);
    for(let u=base;u<to+2*DAY&&c<max;u+=DAY){
      const D=new Date(u),y=D.getUTCFullYear(),mo=D.getUTCMonth(),d=D.getUTCDate(),g=D.getUTCDay(),mm=(y-W.y)*12+mo-(W.m-1),dim=new Date(Date.UTC(y,mo+1,0)).getUTCDate();
      let ok=false;const day=()=>{
        if(by){const inBy=k=>by.some(b=>b.d===k);
          if(R.BYSETPOS){if(!inBy(g))return false;const set=[];for(let q=1;q<=dim;q++)if(inBy(new Date(Date.UTC(y,mo,q)).getUTCDay()))set.push(q);const P=+R.BYSETPOS;return set[P>0?P-1:set.length+P]===d}
          return by.some(b=>b.d===g&&(!b.n||(b.n>0?Math.ceil(d/7)===b.n:Math.ceil((dim-d+1)/7)===-b.n)))}
        return R.BYMONTHDAY?R.BYMONTHDAY.split(',').some(q=>+q===d||(+q<0&&dim+ +q+1===d)):d===W.d};
      if(R.FREQ==='DAILY')ok=((u-base)/DAY)%n===0&&(!by||by.some(b=>b.d===g));
      else if(R.FREQ==='WEEKLY')ok=(wkOf(u)-wkOf(base))%n===0&&(by?by.some(b=>b.d===g):g===new Date(base).getUTCDay());
      else if(R.FREQ==='MONTHLY')ok=mm%n===0&&day();
      else if(R.FREQ==='YEARLY')ok=(y-W.y)%n===0&&mo+1===+(R.BYMONTH||W.m)&&day();
      if(!ok)continue;c++;
      const t=zoned({y,m:mo+1,d,h:W.h,i:W.i},x.s.tz);if(t>until)break;
      if(x.ex.includes(t)||x.ex.includes(ymd(t))||over.has(x.UID+'|'+t))continue;
      push(t);
    }
  }
  return{events:out,skipped,oddTz:[...oddTz]};
}
const icsT=t=>new Date(t).toISOString().replace(/[-:]|\.\d{3}/g,'');
function makeICS(st,plan,nDays=5){
  const esc=s=>s.replace(/([\\,;])/g,'\\$1').replace(/\n/g,'\\n'),L=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Daypace//EN','METHOD:PUBLISH'];
  const fold=l=>{const o=[];while(l.length>60){o.push(l.slice(0,60));l=' '+l.slice(60)}o.push(l);return o.join('\r\n')};
  plan.days.filter(d=>d.segs.length).slice(0,nDays).forEach(d=>d.segs.forEach((g,i)=>{if(g.kind!=='task')return;const t=st.tasks.find(t=>t.id===g.id);
    L.push('BEGIN:VEVENT',`UID:daypace-${d.day}-${i}-${t.id}`,'DTSTAMP:'+icsT(Date.now()),'DTSTART:'+icsT(g.s),'DTEND:'+icsT(g.e),fold('SUMMARY:'+esc('[Plan] '+t.title)),'TRANSP:TRANSPARENT','X-MICROSOFT-CDO-BUSYSTATUS:FREE','END:VEVENT')}));
  L.push('END:VCALENDAR');return L.join('\r\n')+'\r\n';
}
function parseCopilot(txt){
  const a=txt.indexOf('['),b=txt.lastIndexOf(']');if(a<0||b<a)throw Error('No list found. Paste the whole answer, including the [ and ] brackets.');
  let j;try{j=JSON.parse(txt.slice(a,b+1).replace(/[\u201c\u201d]/g,'"').replace(/\u00a0/g,' ').replace(/,\s*([\]}])/g,'$1'))}catch(e){throw Error('That list is incomplete or damaged. Ask Copilot to "reply with only valid JSON", then paste again.')}
  const ev=[],tk=[];
  for(const x of j){if(!x||typeof x!=='object')continue;
    if(x.start&&x.end){const s=new Date(x.start).getTime(),e=new Date(x.end).getTime();if(e>s&&e-s<=DAY)ev.push({title:String(x.title||'Busy').slice(0,200),start:s,end:e})}
    else if(x.id&&(+x.minutes>0||Array.isArray(x.steps)))tk.push({id:String(x.id),minutes:+x.minutes>0?Math.min(6000,Math.max(5,Math.round(x.minutes/5)*5)):0,steps:(Array.isArray(x.steps)?x.steps:[]).filter(s=>typeof s==='string').map(s=>s.slice(0,200)).slice(0,12)})}
  if(!ev.length&&!tk.length)throw Error('The list was readable, but it had no meetings or task estimates in it.');
  return{ev,tk};
}
