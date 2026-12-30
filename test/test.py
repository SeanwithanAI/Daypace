import json,datetime,pathlib,sys
ROOT=pathlib.Path(__file__).resolve().parent.parent
PAGE=(ROOT/'daypace.html').as_uri()
SHOTS=ROOT/'test/screenshots';SHOTS.mkdir(exist_ok=True)
fails=[]
ROUNDS=int(sys.argv[1]) if len(sys.argv)>1 else 1000
from playwright.sync_api import sync_playwright
ICS="""BEGIN:VCALENDAR
BEGIN:VEVENT
UID:a
SUMMARY:Standup\\, daily
DTSTART;TZID=Central Standard Time:20261102T083000
DTEND;TZID=Central Standard Time:20261102T084500
RRULE:FREQ=WEEKLY;BYDAY=MO,TU,WE,TH,FR
EXDATE;TZID=Central Standard Time:20261230T083000
END:VEVENT
BEGIN:VEVENT
UID:a
RECURRENCE-ID;TZID=Central Standard Time:20261229T083000
SUMMARY:Standup moved
DTSTART;TZID=Central Standard Time:20261229T100000
DTEND;TZID=Central Standard Time:20261229T101500
END:VEVENT
BEGIN:VEVENT
UID:b
SUMMARY:Vendor call
DTSTART:20261228T200000Z
DTEND:20261228T210000Z
END:VEVENT
BEGIN:VEVENT
UID:c
SUMMARY:Second Tuesday
DTSTART;TZID=Eastern Standard Time:20260113T140000
DTEND;TZID=Eastern Standard Time:20260113T150000
RRULE:FREQ=MONTHLY;BYDAY=2TU
END:VEVENT
BEGIN:VEVENT
UID:d
SUMMARY:Holiday
DTSTART;VALUE=DATE:20270101
DTEND;VALUE=DATE:20270102
END:VEVENT
END:VCALENDAR
""".replace('\n','\r\n')
def until(pg,js,ms=8000):  # the page's security policy blocks wait_for_function
  for _ in range(ms//50):
    if pg.evaluate(js):return
    pg.wait_for_timeout(50)
  raise SystemExit('timed out: '+js)
def ck(n,c,x=''):
  if not c:fails.append(n)
  print('ok  ' if c else 'FAIL',n,x if not c else '')
with sync_playwright() as p:
  b=p.chromium.launch();c=b.new_context(viewport={'width':1360,'height':950},timezone_id='America/Chicago',locale='en-US');g=c.new_page()
  errs=[];g.on('pageerror',lambda e:errs.append(str(e)));g.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
  g.clock.install(time=datetime.datetime(2026,12,28,15,2,tzinfo=datetime.timezone.utc))  # Mon 9:02 AM CT
  g.goto(PAGE);g.screenshot(path=SHOTS/'0.png')
  g.click('text=Try it with sample tasks');g.wait_for_timeout(200);g.screenshot(path=SHOTS/'1.png',full_page=True)
  P=lambda:g.evaluate("plan.days.slice(0,3).map(d=>[d.day,...d.segs.map(s=>[s.kind,s.id&&task(s.id).title,tm(s.s),tm(s.e)].join(' | ')),...d.busy.map(b=>b.title+' '+tm(b.s)+'-'+tm(b.e))])")
  print(json.dumps(P(),indent=0))
  ck('due today first',g.evaluate("task(plan.days[0].segs[0].id).title")=='Review ticket backlog')
  # invariants over random states
  r=g.evaluate("""(ROUNDS)=>{let bad=[];const S=st;for(let k=0;k<ROUNDS;k++){const s=fresh();s.projects.push({id:'p',name:'p'},{id:'q',name:'q'});const R=n=>Math.floor(Math.random()*n);s.settings.focus=[25,45,60][R(3)];
   s.settings.travel=R(2)*30;for(let i=0;i<6;i++)if(!R(3))s.place[addDays('2026-12-28',i)]=R(2)?{at:'site'}:{at:'site',a:'10:00',z:'13:00'};
   for(let i=0;i<R(18);i++)s.tasks.push(mk({place:['','any','home','site'][R(4)],project:['','p','q'][R(3)],stage:R(5),title:'t'+i,est:5+R(60)*5,due:R(2)?addDays('2026-12-28',R(9)-1):'',pri:1+R(3),spent:R(3)?0:R(90),hold:R(4)?0:at('2026-12-28','07:00')+R(700)*MIN}));
   for(let i=0;i<R(9);i++){const a=at(addDays('2026-12-28',R(4)),'08:00')+R(100)*5*MIN;s.blocks.push({id:'b'+i,title:'b',kind:'meeting',start:a,end:a+(1+R(20))*5*MIN,repeat:'none'})}
   for(let i=0;i<R(3);i++){const f=addDays('2026-12-28',R(8));s.off.push({id:'o'+i,from:f,to:R(2)?f:addDays(f,R(5)),title:'',...(R(2)?{}:{a:'12:00',z:'15:00',to:f})})}
   const now=at('2026-12-28','07:00')+R(700)*MIN,p=buildPlan(s,now);const tot={},stuck=t=>p.needSite.includes(t.id)||blockers(s,t).some(b=>p.needSite.includes(b.id));
   for(const d of p.days)if(dayOff(s,d.day)&&d.segs.length)bad.push('worked on day off');
   for(const d of p.days)for(const g of d.segs)if(g.kind==='task'&&s.tasks.find(t=>t.id===g.id).hold>g.s)bad.push('before hold');
   for(const d of p.days){const w=siteWin(s,d.day);for(const g of d.segs)if(g.kind==='task'){const q=placeOf(s,s.tasks.find(t=>t.id===g.id)),inn=!!w&&g.s>=w[0]&&g.e<=w[1];if((q==='site'&&!inn)||(q==='home'&&w&&g.s<w[1]&&g.e>w[0]))bad.push('wrong place')}}
   for(const d of p.days){let e=0,run=0,pe=0;for(const g of d.segs){if(g.s<e)bad.push('overlap');if(g.s<now&&d.day==='2026-12-28')bad.push('past');if(g.e>at(d.day,'17:00'))bad.push('after hours');e=g.e;
     for(const b of d.busy)if(g.s<b.e&&g.e>b.s)bad.push('busy '+tm(g.s)+' '+b.title);
     if(g.kind==='task'){run=g.s===pe?run+(g.e-g.s)/MIN:(g.e-g.s)/MIN;if(run>s.settings.focus+15)bad.push('run '+run);pe=g.e;tot[g.id]=(tot[g.id]||0)+(g.e-g.s)/MIN}else{run=0}}}
   const base=layPlan(s,now,90,{dueOnly:true});for(const id in p.late)if(p.late[id]!=='far'&&!base.late[id])bad.push('high priority made a task late');
   for(const t of s.tasks)for(const b of blockers(s,t))if((p.needSite.includes(b.id)&&p.first[t.id])||p.finish[b.id]>p.first[t.id])bad.push('order');
   for(const t of s.tasks)if(!stuck(t)&&(tot[t.id]||0)<remOf(t)-.01)bad.push('unplaced '+remOf(t)+' '+tot[t.id])}
   return [...new Set(bad)]}""",ROUNDS);ck(f'{ROUNDS} random schedules hold',not r,r)
  r=g.evaluate('''()=>{const D='2026-12-29',T=(bl,f)=>{const s=fresh();if(f)f(s);bl.forEach(([a,z,k],i)=>s.blocks.push({id:'b'+i,title:'m',kind:k||'meeting',start:at(D,a),end:at(D,z),repeat:'none'}));const l=busyFor(s,D).filter(b=>b.kind==='lunch');return l.map(b=>hm(b.s)+'-'+hm(b.e)+(b.stuck?' stuck':'')).join()};
   return [T([]),T([['12:30','13:30']]),T([['11:30','12:30']]),T([['12:00','13:00'],['13:00','14:00']]),T([['12:00','16:30']]),T([['08:00','16:30']]),T([['11:00','12:00']]),T([['13:00','14:00']]),T([['12:30','13:00']],s=>s.settings.lunchMove=false),T([['12:15','12:45','lunch']]),T([['12:00','13:00']],s=>s.lunch[D]={start:'12:30',len:30}),T([['12:00','13:00'],['13:30','15:30']]),T([['09:30','16:30']]),T([['12:00','16:30']],s=>s.blocks=[]),(()=>{const s=fresh();s.blocks.push({id:'z',title:'m',kind:'meeting',start:at(D,'12:00'),end:at(D,'16:30'),made:at(D,'11:30'),repeat:'none'});return busyFor(s,D).some(b=>b.stuck)?'stuck':'moved'})()]}''')
  want=['12:00-13:00','13:30-14:30','12:30-13:30','14:00-15:00','11:00-12:00','12:00-13:00 stuck','12:00-13:00','12:00-13:00','12:00-13:00','12:15-12:45','13:00-13:30','11:00-12:00','12:00-13:00 stuck','11:00-12:00','stuck']
  ck('lunch moves',r==want,[x for x in zip(r,want) if x[0]!=x[1]])
  g.click('text=Block time');g.fill('[name=a]','12:00');g.fill('[name=z]','13:00');g.click('text=Block this time');print(g.inner_text('#toast'));g.wait_for_timeout(100);g.screenshot(path=SHOTS/'15.png');g.click('#toast button')
  g.click('text=Block time');g.fill('[name=a]','10:00');g.fill('[name=z]','16:30');g.click('text=Block this time');print(g.inner_text('#toast'));g.click('#toast button')
  g.click('text=Block time');g.fill('[name=a]','09:30');g.fill('[name=z]','16:30');g.click('text=Block this time');print(g.inner_text('#toast'));ck('no-room notice',g.locator('text=leave no open').count()==1);g.click('#toast button')
  r=g.evaluate('''()=>{const N=at('2026-12-28','08:00'),run=(ts,ps=[])=>{const s=fresh();s.projects=ps;s.tasks=ts.map((o,i)=>mk({title:'t'+i,est:60,...o}));const p=buildPlan(s,N);return s.tasks.slice().sort((a,b)=>p.first[a.id]-p.first[b.id]).map(t=>t.title).join()+' '+Object.values(p.late).filter(x=>x!=='far').length};
   return [run([{title:'later',due:'2027-01-15'},{title:'high',pri:1},{title:'soon',due:'2026-12-31'}]),
    run([{title:'high',pri:1},{title:'today',due:'2026-12-28'}]),
    run([{title:'plain'},{title:'far',project:'b'},{title:'near',project:'a'}],[{id:'a',name:'a',due:'2026-12-31'},{id:'b',name:'b',due:'2027-01-20'}]),
    run([{title:'high',pri:1,est:600},{title:'tight',est:300,due:'2026-12-29'}])]}''')
  ck('high priority and near dates first',r==['high,soon,later 0','today,high 0','near,far,plain 0','tight,high 0'],r)
  # time off
  g.click('.today >> text=Time off >> nth=0') if False else g.click('[data-a=newoff]');ck('defaults next workday',g.input_value('[name=from]')=='2026-12-29')
  g.fill('[name=to]','2026-12-28');g.click('#dform .primary');ck('bad range refused',g.locator('#derr').is_visible())
  g.fill('[name=to]','2026-12-31');g.screenshot(path=SHOTS/'16.png');g.click('#dform .primary');print(g.inner_text('#toast'))
  ck('days off empty',g.evaluate("plan.days.slice(1,4).every(d=>!d.segs.length&&!d.work&&!d.busy.some(b=>b.kind==='lunch'))"))
  ck('not today skips time off',g.evaluate('nextWork()')=='2027-01-01');g.click('nav >> text=Week');g.wait_for_timeout(100);g.screenshot(path=SHOTS/'17.png',full_page=True)
  r=g.evaluate('''()=>{const s=fresh();s.settings.cap=1;s.tasks=[mk({title:'a',est:180,due:'2026-12-30'})];s.off=[{id:'x',from:'2026-12-29',to:'2026-12-31'}];const p=buildPlan(s,at('2026-12-28','08:00'));return [ymd(p.finish[s.tasks[0].id]),Object.keys(p.late).length]}''')
  ck('due while off finishes before',r==['2026-12-28',0],r)
  g.click('nav >> text=Settings');g.click('[data-a=editoff]');g.fill('[name=from]','2026-12-28');g.click('#dform .primary');g.click('nav >> text=Today');g.wait_for_timeout(100);g.screenshot(path=SHOTS/'18.png');ck('off card names due tasks',g.locator('.now >> text=Due before then:').count()==1 and 'Review ticket backlog' in g.inner_text('.now'));ck('off today card',g.locator('text=You’re off today').count()==1)
  g.click('text=Change time off');g.select_option('[name=how]','part');g.fill('[name=a]','12:00');g.click('#dform .primary');ck('afternoon off',g.evaluate("plan.days[0].segs.every(x=>x.e<=at('2026-12-28','12:00'))&&plan.days[0].busy.length===1&&plan.days[1].work"));print(g.inner_text('#toast'))
  g.evaluate("commit(()=>{st.off=[]})")
  r=g.evaluate("(()=>{const e=parseICS(['BEGIN:VCALENDAR','BEGIN:VEVENT','UID:q','SUMMARY:PTO','DTSTART;VALUE=DATE:20261230','DTEND;VALUE=DATE:20270101','X-MICROSOFT-CDO-BUSYSTATUS:OOF','END:VEVENT','END:VCALENDAR'].join('\\r\\n'),Date.now()).events[0];const s=fresh();s.blocks=[{id:'1',start:e.start,end:e.end,off:e.off,kind:'meeting',title:'PTO'}];return ['2026-12-29','2026-12-30','2026-12-31','2027-01-01'].map(d=>dayOff(s,d))})()")
  ck('Outlook out of office',r==[False,True,True,False],r)
  # drag to block over a task
  bx=g.locator('.tl').bounding_box();y=lambda h:bx['y']+(h-g.evaluate("(+document.querySelector('.tl').dataset.a0-at(ymd(Date.now()),'00:00'))/36e5"))*120-0
  g.evaluate("document.querySelector('#scroll').scrollTop=0");bx=g.locator('.tl').bounding_box()
  g.mouse.move(700+100,y(9.5));g.mouse.down();g.mouse.move(800,y(10.5),steps=5);g.mouse.up()
  g.screenshot(path=SHOTS/'2.png');ck('drag time',g.input_value('[name=a]')=='09:30' and g.input_value('[name=z]')=='10:30',g.input_value('[name=a]')+g.input_value('[name=z]'))
  g.click('text=Block this time');print(g.inner_text('#toast'));g.click('#toast button');ck('undo',g.evaluate('st.blocks.length')==0)
  # ics
  g.click('nav >> text=Connect');g.set_input_files('#icsf',{'name':'c.ics','mimeType':'text/calendar','buffer':ICS.encode()});g.wait_for_timeout(300)
  ev=g.evaluate("st.blocks.map(b=>b.title+' '+new Date(b.start).toLocaleString('en-US'))");
  ck('recurrence',"Vendor call 12/28/2026, 2:00:00 PM" in ev and "Standup moved 12/29/2026, 10:00:00 AM" in ev and not any('12/30' in e for e in ev) and not any(e.startswith('Standup, daily 12/29') for e in ev) and "Second Tuesday 1/12/2027, 1:00:00 PM" in ev and not any('Holiday' in e for e in ev),ev)
  g.screenshot(path=SHOTS/'3.png',full_page=True)
  # copilot
  ids=g.evaluate("ordered(st).map(t=>t.id)")
  g.fill('#cpf textarea','Here you go:\n```json\n'+json.dumps([{"id":ids[0],"minutes":50,"steps":["<img src=x onerror=alert(1)>","b"]}])+'\n```');g.click('text=Review the changes');g.screenshot(path=SHOTS/'4.png');g.click('text=Use checked items')
  ck('copilot estimate',g.evaluate(f"task('{ids[0]}').est")==50)
  # timer
  g.click('nav >> text=Today');g.click('.now button.primary');g.clock.run_for(12*60000);ck('timer',g.evaluate('Math.round(elapsed())')==12);g.wait_for_timeout(100);g.click('.now >> text=+15');g.screenshot(path=SHOTS/'5.png')
  g.clock.run_for(6*60000);g.click('.now >> text=Finished');ck('auto break',g.evaluate("st.active.kind")=='break');ck('logged',g.evaluate("st.sessions[0].min")==18,g.evaluate("st.sessions"))
  g.wait_for_timeout(100);g.screenshot(path=SHOTS/'6.png');g.clock.run_for(11*60000);ck('break ends',g.evaluate('st.active')is None)
  # capture
  g.fill('#cap','Patch core switch 1h30m by fri !high #network');print(g.inner_text('#hint'));g.press('#cap','Enter')
  t=g.evaluate("st.tasks.at(-1)");ck('capture',t['est']==90 and t['due']=='2027-01-01' and t['pri']==1 and t['title']=='Patch core switch',t)
  g.click('nav >> text=Week');g.screenshot(path=SHOTS/'7.png',full_page=True)
  g.click('nav >> text=Projects');g.fill('#logf textarea','Second batch arrived.');g.click('text=Save update');g.wait_for_timeout(100);g.screenshot(path=SHOTS/'8.png',full_page=True)
  order="(()=>st.tasks.every(t=>blockers(st,t).every(b=>plan.finish[b.id]<=plan.first[t.id])))()"
  ck('sample steps ordered',g.evaluate(order))
  g.click('text=New project');g.fill('[name=name]','Badge readers');g.click('text=Create project')
  for n,xs in [(1,['Get approval 20m','Check budget 10m']),(2,['Order parts 15m']),(3,['Install 2h by fri'])]:
    if n>1:g.click(f'text=Add step {n}')
    for x in xs:g.fill('#stepf input',x);g.press('#stepf input','Enter')
  ck('steps saved',g.evaluate("st.tasks.filter(t=>t.project===curProj).map(t=>t.title+t.stage).join()")=='Get approval1,Check budget1,Order parts2,Install3')
  ck('steps in order',g.evaluate(order));g.wait_for_timeout(100);g.screenshot(path=SHOTS/'12.png',full_page=True)
  g.locator('.stp').nth(0).locator('input[type=checkbox]').first.check();g.locator('.stp').nth(0).locator('input[type=checkbox]').first.check();print(g.inner_text('#toast'))
  ck('step 2 open',g.evaluate("(()=>{const p=st.tasks.filter(t=>t.project===curProj);return !blockers(st,p[2]).length&&blockers(st,p[3]).length===1})()"))
  g.locator('.stp').nth(1).locator('[data-n="-1"][data-a=mvstep]').click();ck('move',g.evaluate("st.tasks.filter(t=>t.project===curProj)[2].stage")==1);ck('remove empty step offered',g.locator('text=Remove step').count()==1);g.click('text=Remove step');ck('renumbered',g.evaluate("st.tasks.filter(t=>t.project===curProj)[3].stage")==2)
  g.locator('.stp .task .name').last.click();g.select_option('[name=stage]','3');g.screenshot(path=SHOTS/'13.png');g.click('text=Save task');ck('step picker',g.evaluate("st.tasks.filter(t=>t.project===curProj)[3].stage")==3)
  m=g.evaluate("migrate({tasks:[{id:'a',project:'p',first:true,seq:2,created:1},{id:'b',project:'p',first:true,seq:1,created:2},{id:'c',project:'p',created:3},{id:'d',project:'q',created:4}],projects:[{id:'p',name:'P'},{id:'q',name:'Q'}]}).tasks.map(t=>t.stage)")
  ck('mk3 data converts',m==[2,1,3,0],m)
  g.locator('.plist button',has_text='No project').click()
  for x in ['Low thing 10m !low','Normal later 10m by 1/20','High undated 10m !high','Normal soon 10m by 1/5','High soon 10m !high by 1/8']:g.fill('#cap',x);g.press('#cap','Enter')
  L=lambda:[x for x in g.locator('.pcols .task .name').all_inner_texts() if x]
  ck('priority sort',L()==['High soon','High undated','Normal soon','Normal later','Low thing'],L());g.wait_for_timeout(100);g.screenshot(path=SHOTS/'14.png')
  g.select_option('[data-sort]','due');ck('due sort',L()[:3]==['Normal soon','High soon','Normal later'],L())
  g.click('nav >> text=Settings');g.click('text=Save settings');ck('sort kept',g.evaluate('st.settings.sort')=='due')
  ics=g.evaluate('makeICS(st,plan)');ck('export',ics.count('BEGIN:VEVENT')>2)
  n=g.evaluate('st.tasks.length');g.reload();ck('persists',g.evaluate('st.tasks.length')==n)
  g2=c.new_page();g2.goto(PAGE);ck('tasks carry to renamed file',g2.evaluate('st.tasks.length')==n);ck('version shown',g2.inner_text('#ver')=='12/30/2026 mk2')
  g2.click('nav >> text=Projects');g2.locator('.task .name').first.click();g2.select_option('[name=type]','Technical');g2.click('text=Save task');ck('technical saves',g2.evaluate("st.tasks.some(t=>t.type==='Technical')"));g2.close()
  g.click('nav >> text=Settings');g.select_option('[name=theme]','dark');g.click('text=Save settings');g.screenshot(path=SHOTS/'9.png',full_page=True)
  g.click('nav >> text=Today');g.locator('.task .name').first.click();g.screenshot(path=SHOTS/'10.png');g.keyboard.press('Escape')
  for v in ['Today','Week','Projects','Connect','Settings']:
    g.set_viewport_size({'width':390,'height':844});g.click(f'nav >> text={v}');o=g.evaluate('document.documentElement.scrollWidth');ck('mobile '+v,o<=390,o)
    if o>390:print(g.evaluate("[...document.querySelectorAll('body *')].filter(e=>e.getBoundingClientRect().right>391).slice(0,6).map(e=>e.tagName+e.className+e.id+Math.round(e.getBoundingClientRect().right))"))
    if v=='Today':g.screenshot(path=SHOTS/'11.png')
  # backup reminder
  c3=b.new_context(viewport={'width':1280,'height':800},timezone_id='America/Chicago',locale='en-US',accept_downloads=True);k=c3.new_page();k.on('pageerror',lambda e:errs.append(str(e)))
  k.clock.install(time=datetime.datetime(2026,12,28,14,0,tzinfo=datetime.timezone.utc));k.goto(PAGE);vis=lambda:k.locator('#backup').is_visible()
  k.clock.run_for(130*60000);ck('no reminder when empty',not vis())
  k.click('text=Try it with sample tasks');k.clock.run_for(115*60000);ck('quiet before 2 hours',not vis());k.click('nav >> text=Settings');k.clock.run_for(7*60000);ck('reminds at 2 hours on any page',vis());k.click('nav >> text=Today');k.wait_for_timeout(100);k.screenshot(path=SHOTS/'19.png')
  k.click('#backup >> text=Not now');ck('not now hides it',not vis());k.clock.run_for(121*60000);ck('comes back 2 hours later',vis())
  with k.expect_download() as d:k.click('#backup .primary')
  j=json.loads(pathlib.Path(d.value.path()).read_text());ck('backup file',len(j['tasks'])==6 and d.value.suggested_filename=='daypace-backup-2026-12-28-1413.json',d.value.suggested_filename);ck('hidden after backup',not vis())
  k.clock.run_for(180*60000);ck('nothing changed, no reminder',not vis())
  k.fill('#cap','New thing');k.press('#cap','Enter');k.clock.run_for(60000);ck('changed, reminds',vis())
  k.click('nav >> text=Settings');k.fill('[name=backupHours]','0');k.click('text=Save settings');ck('can turn off',not vis());c3.close()
  # one day of a repeating block
  c6=b.new_context(viewport={'width':1280,'height':900},timezone_id='America/Chicago',locale='en-US');k=c6.new_page();k.on('pageerror',lambda e:errs.append(str(e)))
  k.clock.install(time=datetime.datetime(2026,12,28,14,0,tzinfo=datetime.timezone.utc));k.goto(PAGE)
  W=lambda:k.evaluate("plan.days.filter(d=>d.work).slice(0,5).map(d=>d.busy.filter(b=>b.kind!=='lunch').map(b=>d.day.slice(8)+' '+hm(b.s)).join('+')).join(',')")
  k.click('[data-a=newblock]');k.fill('[name=title]','Standup');k.fill('[name=a]','09:00');k.fill('[name=z]','09:30');k.select_option('[name=repeat]','workdays');k.click('#dform .primary');usual='28 09:00,29 09:00,30 09:00,31 09:00,01 09:00';ck('repeats all week',W()==usual,W())
  k.click('.seg.busy >> text=Standup');ck('one day is the default',k.input_value('[name=scope]')=='day' and not k.locator('[name=repeat]').is_visible());k.fill('[name=a]','14:00');k.fill('[name=z]','14:30');k.screenshot(path=SHOTS/'22.png');k.click('#dform .primary');print(k.inner_text('#toast'))
  ck('only today moved',W()==usual.replace('28 09:00','28 14:00'),W());k.click('.seg.busy >> text=Standup');k.wait_for_timeout(100);k.screenshot(path=SHOTS/'23.png');k.click('text=Put back');ck('put back',W()==usual,W())
  k.click('nav >> text=Week');k.locator('.seg.busy',has_text='Standup').nth(2).click();k.fill('[name=day]','2026-12-31');k.fill('[name=a]','15:00');k.fill('[name=z]','15:30');k.click('#dform .primary');ck('one day to another day',W()=='28 09:00,29 09:00,,31 09:00+31 15:00,01 09:00',W());k.click('#toast button');ck('undo one day',W()==usual,W())
  k.locator('.seg.busy',has_text='Standup').nth(1).click();k.select_option('[name=scope]','all');k.fill('[name=a]','10:00');k.fill('[name=z]','10:30');k.click('#dform .primary');ck('every time moves all',W()==usual.replace('09:00','10:00'),W())
  k.locator('.seg.busy',has_text='Standup').nth(1).click();k.select_option('[name=scope]','all');k.select_option('[name=repeat]','weekly');k.click('#dform .primary')
  k.evaluate("commit(()=>{st.blocks=[{id:'w',title:'Weekly',kind:'meeting',start:at('2026-12-01','09:00'),end:at('2026-12-01','10:00'),repeat:'weekly'}]})");k.locator('.seg.busy',has_text='Weekly').first.click();k.select_option('[name=scope]','all');k.fill('[name=day]','2026-12-30');k.click('#dform .primary');ck('weekly moves to another weekday',W()==',,30 09:00,,' and k.evaluate("ymd(st.blocks[0].start)")=='2026-12-02',W());c6.close()
  # in person and at home
  c7=b.new_context(viewport={'width':1280,'height':900},timezone_id='America/Chicago',locale='en-US');k=c7.new_page();k.on('pageerror',lambda e:errs.append(str(e)))
  k.clock.install(time=datetime.datetime(2026,12,28,14,0,tzinfo=datetime.timezone.utc));k.goto(PAGE)
  day=lambda x:k.evaluate("(x)=>{const t=st.tasks.find(t=>t.title===x);return plan.first[t.id]?ymd(plan.first[t.id])+' '+hm(plan.first[t.id]):null}",x)
  for x in ['Swap rack switch 1h by 1/6 #Network @inperson','Label ports 30m #Network @site','Write notes 45m @home','Call vendor 15m']:k.fill('#cap',x);k.press('#cap','Enter')
  ck('place from quick add',k.evaluate("st.tasks.map(t=>t.place).join()")=='site,site,home,',k.evaluate("st.tasks.map(t=>t.title+t.place)"))
  ck('no site day, not planned',day('Swap rack switch') is None and day('Write notes')=='2026-12-28 08:05',[day('Swap rack switch'),day('Write notes')]);ck('asks for a trip',k.locator('.trip').inner_text().startswith('2 in-person tasks need') and 'Go in tomorrow' in k.inner_text('.trip'),k.inner_text('.trip'));k.wait_for_timeout(100);k.screenshot(path=SHOTS/'24.png')
  k.click('text=Go in tomorrow');k.select_option('[name=w]','part');k.screenshot(path=SHOTS/'25.png');k.click('#dform .primary');print(k.inner_text('#toast'))
  ck('both on one trip',day('Swap rack switch')=='2026-12-29 10:00' and day('Label ports').startswith('2026-12-29 1'),[day('Swap rack switch'),day('Label ports')]);ck('trip box gone, heads-up shown',k.locator('.trip').count()==0 and k.locator('text=On site tomorrow: Swap rack switch').count()==1)
  k.click('nav >> text=Settings');k.fill('[name=travel]','30');k.click('text=Save settings');ck('travel held',k.evaluate("plan.days[1].busy.filter(b=>b.kind==='travel').map(b=>hm(b.s)).join()")=='09:30,12:00');k.click('nav >> text=Week');k.evaluate("st.off=[{id:'q',from:'2026-12-31',to:'2026-12-31',title:''}];replan();render()");ck('week columns line up',k.evaluate("new Set([...document.querySelectorAll('.week .tl')].map(e=>Math.round(e.getBoundingClientRect().top))).size")==1);k.wait_for_timeout(100);k.screenshot(path=SHOTS/'26.png',full_page=True);k.evaluate("st.off=[];replan();render()")
  k.locator('.where[data-day="2026-12-29"]').click();k.select_option('[name=w]','home');k.click('#dform .primary');ck('cancelled trip asks again',day('Label ports') is None);k.click('#toast button')
  k.click('nav >> text=Settings');k.check('[name=s3]');k.click('text=Save settings');ck('usual site day',k.evaluate("!!siteWin(st,'2027-01-06')&&!siteWin(st,'2027-01-07')"))
  k.click('nav >> text=Projects');k.locator('.plist button',has_text='Network').click();k.click('text=Edit project');k.select_option('[name=place]','site');k.click('text=Save project');k.fill('#stepf input','Mount shelf 20m') if k.locator('#stepf').count() else None;k.press('#stepf input','Enter');ck('project sets the place',k.evaluate("placeOf(st,st.tasks.at(-1))")=='site' and k.evaluate("st.tasks.at(-1).place")=='')
  c7.close()
  # repeating tasks and logging time
  c8=b.new_context(viewport={'width':1280,'height':950},timezone_id='America/Chicago',locale='en-US');k=c8.new_page();k.on('pageerror',lambda e:errs.append(str(e)))
  k.clock.install(time=datetime.datetime(2026,12,28,15,30,tzinfo=datetime.timezone.utc));k.goto(PAGE)
  for x in ['Big report 2h !high #Audit','Check the team list 15m #Audit every workday','Tidy inbox 20m']:k.fill('#cap',x);k.press('#cap','Enter')
  D8="plan.days[0].segs.filter(g=>g.kind==='task').map(g=>task(g.id).title)";ck('check is on today',k.evaluate("st.tasks[1].repeat")=='d1' and 'Check the team list' in k.evaluate(D8))
  k.click('nav >> text=Projects');k.locator('.pcols .task .name',has_text='Check the team list').click();k.click('dialog >> text=Log time');ck('log picks the task',k.evaluate("task(document.querySelector('dialog [name=t]').value).title")=='Check the team list' and k.input_value('[name=m]')=='15' and 'comes back tomorrow' in k.inner_text('[name=left]'));k.fill('[name=z]','23:59');k.click('#dform .primary');ck('future time refused',k.locator('#derr').is_visible());k.fill('[name=z]','09:20');k.screenshot(path=SHOTS/'27.png');k.click('#dform .primary');print(k.inner_text('#toast'))
  ck('gone today, back tomorrow',k.evaluate("st.tasks[1].notBefore")=='2026-12-29' and 'Check the team list' not in k.evaluate(D8) and k.evaluate("ymd(plan.first[st.tasks[1].id])")=='2026-12-29' and k.evaluate("st.sessions[0].min")==15);k.click('nav >> text=Today');k.wait_for_timeout(100);k.screenshot(path=SHOTS/'28.png',full_page=True);ck('shows the time entered',k.locator('text=Done at 9:20 AM').count()==1);k.click('#toast button');ck('undo log',k.evaluate('st.sessions.length')==0 and 'Check the team list' in k.evaluate(D8))
  k.locator('.task',has_text='Check the team list').first.locator('input').click();ck('checkbox brings it back too',k.evaluate("!st.tasks[1].done&&st.tasks[1].notBefore")=='2026-12-29' and 'Back tomorrow' in k.inner_text('#toast'))
  k.click('text=Already did it');k.fill('[name=m]','40');ck('long task waits by default',k.input_value('[name=left]')=='today');k.click('#dform .primary');ck('rest tomorrow',k.evaluate("remOf(st.tasks[0])")==80 and k.evaluate("ymd(plan.first[st.tasks[0].id])")=='2026-12-29')
  k.click('main >> text=Log time');k.select_option('dialog [name=t]',label='Something else (Audit)');k.fill('[name=name]','Helped with badge printer');k.click('#dform .primary');x=k.evaluate("st.tasks.at(-1)");ck('unplanned work logged',x['done'] and x['spent']==15 and x['title']=='Helped with badge printer',x)
  r=k.evaluate("(()=>{const s=fresh();s.off=[{id:'a',from:'2026-12-30',to:'2026-12-30'}];return ['d1','d2','w1','w2','m1'].map(r=>nextTurn(s,r,'2026-12-29')).concat(nextTurn(s,'d1','2027-01-01'),nextTurn(s,'m1','2027-01-31'))})()");ck('next dates',r==['2026-12-31','2027-01-01','2027-01-05','2027-01-12','2027-01-29','2027-01-04','2027-03-01'],r)
  c8.close()
  # done for now
  c9=b.new_context(viewport={'width':1280,'height':950},timezone_id='America/Chicago',locale='en-US');k=c9.new_page();k.on('pageerror',lambda e:errs.append(str(e)))
  k.clock.install(time=datetime.datetime(2026,12,28,14,30,tzinfo=datetime.timezone.utc));k.goto(PAGE)
  for x in ['Rebuild the server 4h !high','Tidy inbox 20m']:k.fill('#cap',x);k.press('#cap','Enter')
  k.click('.now button.primary');k.clock.run_for(30*60000);k.wait_for_timeout(100);ck('done for now is the main button on a long task',k.inner_text('.now button.primary')=='Done for now');k.screenshot(path=SHOTS/'29.png')
  k.click('.now >> text=Done for now');ck('fills in the time',k.input_value('[name=m]')=='30' and k.input_value('[name=left]')=='210' and k.inner_text('#leftd')=='That’s 3 hr 30 min.');k.screenshot(path=SHOTS/'30.png');k.click('#dform >> text=Cancel');ck('cancel keeps the timer',k.evaluate("st.active.kind")=='focus')
  k.click('.now >> text=Done for now');k.click('#dform .primary');print(k.inner_text('#toast'));x=k.evaluate("({d:st.tasks[0].done,r:remOf(st.tasks[0]),f:hm(plan.first[st.tasks[0].id]),b:st.active.kind,o:task(plan.days[0].segs.find(g=>g.kind==='task').id).title})")
  ck('4 hour task stays with 3.5 hours',x=={'d':False,'r':210,'f':'11:05','b':'break','o':'Tidy inbox'},x)
  k.click('.now >> text=End break');k.locator('.task',has_text='Rebuild the server').first.locator('[data-a=start]').click();k.clock.run_for(20*60000);k.click('.now >> text=Done for now');k.fill('[name=left]','60');k.select_option('[name=next]','day');k.click('#dform .primary');ck('tomorrow with my own number',k.evaluate("[remOf(st.tasks[0]),ymd(plan.first[st.tasks[0].id])].join()")=='60,2026-12-29')
  k.click('.now >> text=End break');k.locator('.task',has_text='Tidy inbox').first.locator('[data-a=start]').click();k.wait_for_timeout(100);ck('short task leads with Finished',k.inner_text('.now button.primary')=='Finished');k.clock.run_for(5*60000);k.click('.now >> text=Finished');ck('finished completes it',k.evaluate("st.tasks[1].done"));c9.close()
  # pictures
  import io,base64
  from PIL import Image
  def png(w,h,c):
    x=io.BytesIO();Image.new('RGB',(w,h),c).save(x,'PNG');return x.getvalue()
  c4=b.new_context(viewport={'width':1280,'height':900},timezone_id='America/Chicago',locale='en-US',accept_downloads=True);k=c4.new_page();k.on('pageerror',lambda e:errs.append(str(e)));k.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
  k.goto(PAGE);k.click('text=Try it with sample tasks');k.locator('.task .name').first.click()
  k.set_input_files('#picf',[{'name':'rack <b>.png','mimeType':'image/png','buffer':png(3000,1500,'#357')},{'name':'port.png','mimeType':'image/png','buffer':png(300,400,'#a53')}]);until(k,"pics.length===2&&document.querySelectorAll('#pics img[src]').length===2")
  k.evaluate("(b)=>{const f=new File([Uint8Array.from(atob(b),c=>c.charCodeAt(0))],'shot.png',{type:'image/png'}),d=new DataTransfer();d.items.add(f);document.dispatchEvent(new ClipboardEvent('paste',{clipboardData:d,bubbles:true}))}",base64.b64encode(png(200,100,'#2a6')).decode());until(k,'pics.length===3')
  k.locator('#pics').scroll_into_view_if_needed();k.screenshot(path=SHOTS/'20.png');k.locator('[data-a=rmpic]').nth(1).click();k.click('text=Save task')
  n=k.evaluate("st.tasks.flatMap(t=>t.pics).map(p=>p.name).join()");ck('pictures saved',n=='rack <b>.png,shot.png',n);ck('counted on the task',k.locator('text=2 pictures').count()>=1)
  k.reload();k.wait_for_timeout(400);ck('unused pictures cleared',k.evaluate("pdo('readonly',s=>s.count())")==2)
  k.evaluate("start(st.tasks.find(t=>t.pics.length).id)");until(k,"document.querySelectorAll('.now img[src]').length===2");k.locator('.now .thumb button').first.click();until(k,"document.querySelector('#viewer').open");sz=k.evaluate("(async()=>{const i=document.querySelector('#viewer img');await i.decode();return [i.naturalWidth,i.naturalHeight]})()");ck('large picture resized',sz==[2000,1000],sz);k.screenshot(path=SHOTS/'21.png');k.click('#viewer >> text=Close')
  k.set_input_files('main #picf',[{'name':'more.png','mimeType':'image/png','buffer':png(50,50,'#111')}]);until(k,"task(st.active.task).pics.length===3");ck('add while working',True)
  k.set_input_files('main #picf',[{'name':'bad.png','mimeType':'image/png','buffer':b'nope'}]);k.wait_for_timeout(200);ck('bad file refused',k.evaluate("task(st.active.task).pics.length")==3 and 'couldn’t be read' in k.inner_text('#toast'))
  k.click('nav >> text=Settings')
  with k.expect_download() as d:k.click('main >> text=Save a backup')
  bk=pathlib.Path(d.value.path()).read_bytes();ck('backup has pictures',len(json.loads(bk)['picData'])==3)
  c5=b.new_context(locale='en-US');z=c5.new_page();z.goto(PAGE);z.click('nav >> text=Settings');z.set_input_files('#resf',{'name':'b.json','mimeType':'application/json','buffer':bk});until(z,"st.tasks.length===6");ck('restore brings pictures',z.evaluate("(async()=>{const p=st.tasks.flatMap(t=>t.pics);return p.length===3&&(await Promise.all(p.map(x=>getPic(x.id)))).every(Boolean)})()") and not z.evaluate("'picData' in st"));c4.close();c5.close()
  # live sync through a mocked Microsoft endpoint
  html=open(ROOT/'daypace.html').read();c2=b.new_context(timezone_id='America/Chicago');q=c2.new_page();req=[]
  q.on('pageerror',lambda e:errs.append(str(e)))
  def h(r):
    u=r.request.url
    if u.startswith('https://app.test'):r.fulfill(content_type='text/html',body=html)
    elif '/authorize' in u:
      from urllib.parse import urlparse,parse_qs
      s=parse_qs(urlparse(u).query);req.append(s);r.fulfill(content_type='text/html',body='<script>location.replace('+json.dumps(s['redirect_uri'][0]+'#code=abc&state='+s['state'][0])+')</script>')
    elif '/token' in u:req.append(r.request.post_data);r.fulfill(json={'access_token':'T','expires_in':3600},headers={'access-control-allow-origin':'*'})
    else:
      if r.request.method=='OPTIONS':r.fulfill(headers={'access-control-allow-origin':'*','access-control-allow-headers':'*, authorization, prefer'});return
      d=q.evaluate("ymd(Date.now())") if False else datetime.date.today()+datetime.timedelta(days=1)
      r.fulfill(json={'value':[{'id':'1','subject':'Graph mtg','start':{'dateTime':f'{d}T16:00:00.0000000'},'end':{'dateTime':f'{d}T17:00:00.0000000'},'isAllDay':False,'isCancelled':False,'showAs':'busy'}]},headers={'access-control-allow-origin':'*'})
  c2.route('**/*',h);q.goto('https://app.test/day.html');q.click('nav >> text=Connect');q.click('text=Live sync with');q.fill('[name=client]','abc-1');q.fill('[name=tenant]','ten-1');q.click('text=Sign in and sync');q.wait_for_timeout(2500)
  ck('graph sync',q.evaluate("st.blocks[0].title+new Date(st.blocks[0].start).getHours()")=='Graph mtg10');print(req[0]['scope'])
  print('errors',errs);b.close()
sys.exit(1 if fails or errs else 0)
