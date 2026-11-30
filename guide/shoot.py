#!/usr/bin/env python3
"""מצלם את כל מסכי האפליקציה ל-guide/src (טלפון 400×860). אחר כך: python3 build.py"""
import threading,http.server,functools,socketserver,sys
from playwright.sync_api import sync_playwright
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));PORT=8765
FONTCSS=open(os.path.join(ROOT,'guide','fonts.css')).read()
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
def serve():
    h=functools.partial(Q,directory=ROOT);socketserver.TCPServer.allow_reuse_address=True
    s=socketserver.TCPServer(('127.0.0.1',PORT),h);threading.Thread(target=s.serve_forever,daemon=True).start();return s
def page(pw,errs,init=None):
    b=pw.chromium.launch();ctx=b.new_context(viewport={'width':400,'height':860},device_scale_factor=2,locale='he-IL',timezone_id='Asia/Jerusalem',service_workers='block')
    def route(r):
        u=r.request.url
        if 'fonts.googleapis.com' in u: return r.fulfill(status=200,content_type='text/css',body=FONTCSS)
        if u.split('?')[0]==f'http://127.0.0.1:{PORT}/index.html':
            t=open(ROOT+'/index.html',encoding='utf8').read().replace('const nowMin=','let nowMin=').replace('let LIVE={}','var LIVE={}')
            return r.fulfill(status=200,content_type='text/html; charset=utf-8',body=t)
        if u.startswith(f'http://127.0.0.1:{PORT}'): return r.continue_()
        return r.abort()
    ctx.route('**/*',route)
    if init: ctx.add_init_script(init)
    p=ctx.new_page();p.on('pageerror',lambda e:errs.append(str(e)))
    p.goto(f'http://127.0.0.1:{PORT}/index.html');p.wait_for_timeout(2500)
    return b,p

os.makedirs(os.path.join(ROOT,'guide','src'),exist_ok=True)
import json,sys
srv=serve();errs=[]
SID="(S.shuls.find(s=>(s.events||[]).length>3&&(s.prayers||[]).length>5)||S.shuls[0]).id"
SC=[
 ('home','go("home")',0),('home2','go("home")',900),('home3','go("home")',1700),
 ('ntf','go("home");setTimeout(ntfSheet,50)',0),
 ('live','U.live=true;const d=new Date().getDay();const P=collect("prayers",d,p=>p.t!=="זמן"&&p.tm&&p.id).filter(p=>p.s);const p0=P.find(p=>toMin(p.tm)>600)||P[0];nowMin=()=>toMin(p0.tm)-4;LIVE[liveKey(p0.s.id,p0.id)]={sid:p0.s.id,pid:p0.id,st:"soon",at:Date.now()-60000,uid:"x",cnt:3};const p1=P.find(p=>p!==p0&&Math.abs(toMin(p.tm)-toMin(p0.tm))<30);if(p1)LIVE[liveKey(p1.s.id,p1.id)]={sid:p1.s.id,pid:p1.id,st:"wait",at:Date.now()-120000,uid:"y",q:"התחילו כבר?",qat:Date.now()-150000};go("home")',350),
 ('shuls','go("shuls")',0),('shul',f'go("shul",{{id:{SID}}})',0),('shul2',f'go("shul",{{id:{SID}}})',800),
 ('times','go("times")',0),('find','go("find")',0),('acts','go("acts")',0),('wsum','go("wsum")',0),
 ('cal','go("cal")',0),('zmanim','go("zmanim")',0),('shabbat','go("shabbat")',0),('zrem','go("zrem")',0),('compass','go("compass")',0),
 ('limud','go("limud")',0),('hill','go("hill")',0),('th2','go("th2")',0),('tikkun','go("tikkun")',0),
 ('mny','S.mny=[{id:"m1",t:"מנחה",at:Date.now()+50*6e4,place:"בית אבל – רחוב הערבה 4",note:"לאמירת קדיש",uid:"x",on:"משה",j:{a:{n:"דוד",c:1},b:{n:"יוסף",c:2},c:{n:"אברהם",c:3}},cr:Date.now()}];go("mny")',0),('invite','S.mny=[{id:"e1abcdefghij",k:"shiur",t:"שיעור לכבוד חנוכת הבית",at:Date.now()+26*36e5,place:"רחוב הערבה 6, קומה 2",note:"מוסר: הרב כהן",uid:"x",on:"משה",j:{a:{n:"דוד",c:2}},cr:Date.now()},{id:"e2abcdefghij",k:"azkara",t:"אזכרה – מבקשים להשלים מניין לקדיש",at:Date.now()+4*36e5,place:"רחוב רבדים 12",uid:"y",on:"אהרן",j:{},cr:Date.now()}];go("invite")',0),('gmach','go("gmach")',0),('mikva','go("mikva")',0),
 ('board','go("board")',0),('more','go("more")',0),('more2','go("more")',800),('mine','go("mine")',0),
 ('inbox','go("inbox",{view:"mine"})',0),('guide','go("guide")',0),('terms','go("terms")',0),
 ('gab','go("gab")',0),('gabform','go("gab");setTimeout(()=>{needCloud=()=>true;reqStart(1)},50)',0),
 ('login','go("home");setTimeout(openLogin,50)',0),
 ('gabshul',f'ROLE=REAL_ROLE={{type:"gabbai",sid:{SID}}};go("shul",{{id:{SID}}})',0),
 ('gabedit',f'ROLE=REAL_ROLE={{type:"gabbai",sid:{SID}}};go("shul",{{id:{SID}}});setTimeout(()=>editShul({SID}),80)',0),
 ('gabedit2',f'ROLE=REAL_ROLE={{type:"gabbai",sid:{SID}}};go("shul",{{id:{SID}}});setTimeout(()=>editShul({SID}),80)',-900),
]
only=sys.argv[1:]
with sync_playwright() as pw:
    b,p=page(pw,errs,"localStorage.setItem('ashreichem_terms','1')")
    for n,js,sc in SC:
        if only and n not in only:continue
        p.evaluate("()=>{try{closeModal()}catch(e){};const m=document.getElementById('modals');if(m)m.innerHTML='';document.querySelectorAll('.toast,#mnyPop,#verBar').forEach(e=>e.remove());ROLE=REAL_ROLE=null;S.mny=[];U.mnyHide={};window.scrollTo(0,0)}")
        p.evaluate(f"()=>{{{js}}}");p.wait_for_timeout(700)
        if sc==0 and not n.startswith('home') and n not in('ntf','login'):p.evaluate("()=>{const h=document.querySelector('#view h2');if(h)window.scrollTo(0,h.getBoundingClientRect().top+window.scrollY-12)}")
        if sc>0:p.evaluate(f"()=>window.scrollTo(0,{sc})")
        if sc<0:p.evaluate(f"()=>{{const e=document.querySelector('#modals .sheet,#modals .modal,#modals [class*=sheet]')||document.querySelector('#modals > div > div');const sc=[...document.querySelectorAll('#modals *')].find(x=>x.scrollHeight>x.clientHeight+50);if(sc)sc.scrollTop={-sc}}}")
        p.wait_for_timeout(400);p.evaluate("()=>document.querySelectorAll('.toast,#mnyPop').forEach(e=>e.remove())")
        p.screenshot(path=os.path.join(ROOT,'guide','src',n+'.png'))
    b.close()
print('errs',errs[:8])
