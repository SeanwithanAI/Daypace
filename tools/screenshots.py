"""Retake the README pictures with made-up tasks: python3 tools/screenshots.py"""
import datetime, pathlib
from playwright.sync_api import sync_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'docs/screenshots'
DATA = """()=>{const D=n=>addDays('2027-01-11',n);
 const P=(id,name,i,due,notes,log)=>({id,name,color:COL[i],due,notes,log:log||[]});
 st=fresh();st.settings.sound=false;st.lastBackup=Date.now();
 st.projects=[P('lap','Laptop refresh',0,D(4),'24 laptops, one per desk.\\nSpare chargers are in the storage room.',[{t:at(D(-3),'14:10'),text:'Vendor confirmed the delivery date.'},{t:at(D(0),'08:40'),text:'First box arrived. Six laptops, no damage.'}]),
  P('gui','Help desk guide',2,D(11),''),P('pri','Printer cleanup',3,'','')];
 const T=(title,est,o={})=>st.tasks.push(mk({title,est,...o}));
 T('Check the delivery list',20,{project:'lap',stage:1,type:'Admin',done:true,doneAt:at(D(0),'08:25'),spent:25});
 T('Image the first six laptops',90,{project:'lap',stage:2,type:'Technical',pri:1,steps:[{t:'Plug in the first laptop',d:true},{t:'Start the image',d:false},{t:'Check drivers',d:false}]});
 T('Install updates',60,{project:'lap',stage:2,type:'Technical'});T('Hand out laptops',120,{project:'lap',stage:3,place:'site'});T('Email desk assignments',15,{project:'lap',type:'Communication'});
 T('Draft password reset page',60,{project:'gui'});T('Collect screenshots',45,{project:'gui'});T('Remove old printer queues',40,{project:'pri',pri:3});
 T('Reply to vendor quote',20,{due:D(0),type:'Communication'});T('Test the backup restore',60,{pri:1,type:'Technical'});
 const t=st.tasks[0];st.sessions=[{task:t.id,start:at(D(0),'08:00'),end:at(D(0),'08:25'),min:25}];
 const B=(title,d,a,z)=>st.blocks.push({id:uid(),title,kind:'meeting',start:at(D(d),a),end:at(D(d),z),repeat:'none'});
 B('Team meeting',0,'10:30','11:00');B('Budget review',0,'12:00','12:45');B('Vendor call',1,'09:30','10:15');B('Planning',2,'13:30','14:30');B('Team meeting',4,'10:30','11:00');
 st.off=[{id:'o1',from:D(3),to:D(3),title:'Day off'}];st.place[D(4)]={at:'site'};replan();save();render()}"""
with sync_playwright() as p:
    b = p.chromium.launch()
    def page(w, h, scale=2):
        c = b.new_context(viewport={'width': w, 'height': h}, timezone_id='America/Chicago', locale='en-US', device_scale_factor=scale)
        g = c.new_page()
        g.clock.install(time=datetime.datetime(2027, 1, 11, 14, 47, tzinfo=datetime.timezone.utc))
        g.goto((ROOT / 'daypace.html').as_uri()); g.evaluate(DATA); return g
    def shot(g, name):
        g.evaluate("document.querySelector('#toast').hidden=true;document.activeElement.blur()"); g.mouse.move(0, 0)
        g.screenshot(path=OUT / (name + '.png'))
    g = page(1280, 860)
    g.evaluate("start(st.tasks.find(t=>t.title.startsWith('Reply')).id)"); g.clock.run_for(7 * 60000)
    shot(g, 'today')
    g.click('nav >> text=Week'); shot(g, 'week')
    g.click('nav >> text=Projects'); g.locator('.plist button', has_text='Laptop refresh').click(); shot(g, 'project')
    g.evaluate("st.settings.theme='dark';render()"); g.click('nav >> text=Today'); shot(g, 'today-dark')
    g = page(390, 844); shot(g, 'phone')
    b.close()
