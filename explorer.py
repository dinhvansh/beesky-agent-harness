"""Bounded UI exploration on a self-contained, synthetic HTML fixture only."""
import base64
import hashlib
import html
import json
import os
from pathlib import Path
import time

from harness import SIZES

# Examine visible controls and open popovers after each transition.
AUDIT = """() => {
 const issues = [];
 if(document.documentElement.scrollWidth > document.documentElement.clientWidth+1) issues.push('horizontal overflow');
 for(const node of document.querySelectorAll('button,input,select,textarea,[role=button]')){
   if(!node.getClientRects().length || node.closest('[hidden]')) continue;
   const rect=node.getBoundingClientRect(), id=node.id || node.tagName;
   if(rect.left < -1 || rect.right > document.documentElement.clientWidth+1) issues.push(id+' outside viewport');
   if(node.scrollWidth>node.clientWidth+2 && node.tagName==='BUTTON') issues.push(id+' text clipped');
   const sub=document.getElementById(node.getAttribute('aria-controls'));
   if(sub && node.hasAttribute('aria-expanded')){
     const open=node.getAttribute('aria-expanded')==='true';
     if(open!==Boolean(sub.getClientRects().length)) issues.push(id+' aria mismatch');
     if(open) for(const child of sub.querySelectorAll('button,[role=option]')){
       let b=child.getBoundingClientRect(), x=b.left+b.width/2,y=b.top+b.height/2;
       if(y>=0 && y<document.documentElement.clientHeight && !child.contains(document.elementFromPoint(x,y))) issues.push(id+' option obscured');
     }
   }
 }
 return [...new Set(issues)];
}"""

def explore(source, folder, *, budget=12, seconds=90):
    from playwright.sync_api import sync_playwright
    raw=source.read_bytes()
    if not 0<len(raw)<=2_000_000 or not 1<=budget<=30:
        raise ValueError('Invalid fixture or budget')
    folder.mkdir(parents=True,exist_ok=True)
    end=time.monotonic()+seconds
    url='https://beesky.invalid/'
    data={'source':hashlib.sha256(raw).hexdigest(),'runs':{}}
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.getenv('BEESKY_CHROME'))
        for device,(width,height) in SIZES.items():
            ctx=browser.new_context(viewport={'width':width,'height':height},
                has_touch=width<1000,is_mobile=width<1000,service_workers='block',accept_downloads=False)
            def route(r):
                if r.request.url==url and r.request.is_navigation_request():
                    r.fulfill(body=raw,content_type='text/html; charset=utf-8',headers={
                        'Content-Security-Policy':"default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; form-action 'none'; frame-src 'none'; base-uri 'none'"})
                else:
                    r.abort()
            ctx.route('**/*',route)
            page=ctx.new_page()
            page.set_default_timeout(3500)
            issues=[]
            page.on('pageerror',lambda exc:issues.append('page error'))
            page.on('console',lambda m:issues.append('console error') if m.type=='error' else None)
            page.goto(url)
            actions=[]
            shots=[]
            def inspect(action):
                if time.monotonic()>end:
                    raise TimeoutError('Exploration budget')
                actions.append(action)
                defects=page.evaluate(AUDIT)
                issues.extend(defects)
                if action=='start' or defects or action.startswith('open'):
                    filename=f'{device}-{len(actions)}.png'
                    page.screenshot(path=folder/filename,full_page=False,animations='disabled')
                    shots.append(filename)
            def tap(loc):
                loc.tap() if width<1000 else loc.click()
            inspect('start')
            controls=page.locator('button:visible:enabled, input:visible:enabled, select:visible:enabled')
            initial=controls.count()
            if not initial:
                issues.append('no controls exercised')
            for i in range(initial):
                if len(actions)-1>=budget:
                    issues.append('step budget reached')
                    break
                page.goto(url)
                control=controls.nth(i)
                tag=control.evaluate('n=>n.tagName')
                try:
                    if tag=='INPUT' and control.get_attribute('type') in (None,'text','search'):
                        control.fill('  ')
                        control.press('Tab')
                        inspect(f'whitespace + Tab {i}')
                    elif tag=='SELECT':
                        if control.locator('option').count()>1:
                            control.select_option(index=1)
                            inspect(f'select {i}')
                        else:
                            issues.append('select not exercised')
                    else:
                        popup=control.get_attribute('aria-controls')
                        tap(control)
                        inspect(('open ' if popup else 'click ')+str(i))
                        if popup:
                            if len(actions)-1>=budget:
                                issues.append('step budget reached')
                                break
                            if control.get_attribute('aria-expanded')!='true':
                                issues.append('popup did not open')
                            page.keyboard.press('Escape')
                            if control.get_attribute('aria-expanded')!='false':
                                issues.append('Escape did not close popup')
                            inspect(f'Escape {i}')
                except Exception as exc:
                    issues.append('interaction '+str(i)+' '+type(exc).__name__)
            data['runs'][device]={'actions':actions,'issues':list(dict.fromkeys(issues)),'shots':shots}
            ctx.close()
        browser.close()
    data['status']='FAILED' if any(r['issues'] for r in data['runs'].values()) else 'REVIEW_READY'
    (folder/'exploration.json').write_text(json.dumps(data,indent=2),encoding='utf8')
    return data

def report(pairs,destination):
    parts=['''<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>BeeSky · Kiểm thử giao diện</title>
    <style>body{font:16px/1.5 system-ui;color:#1c2d43;margin:4% auto;padding:0 5%;max-width:1080px;background:#f7f9fc}small{font-weight:bold;letter-spacing:2px}section{display:grid;grid-template-columns:1fr 1fr;gap:18px}article{border-top:4px solid #148262;background:white;border-radius:10px;padding:18px;min-width:0}article.bad{border-color:#d04230}img{width:100%;max-width:390px;display:block;margin:auto}summary{cursor:pointer;padding:12px 0}h1{line-height:1.15}@media(max-width:660px){section{grid-template-columns:1fr}}</style>
    <small>BEESKY &nbsp; / &nbsp; UI QA</small><h1>Dropdown phòng ban trên mobile</h1><p>Trang thử nghiệm dùng dữ liệu giả. Cùng một bộ kiểm tra chạy trên hai phiên bản. Bản đầu có CSS đẩy danh sách sang phải ở màn hình dưới 481 px. Bản sau bỏ quy tắc này.</p>''']
    for device in ('mobile','tablet','desktop'):
        parts.append(f'<h2>{device.title()} · {SIZES[device][0]} px</h2><section>')
        for label,folder,data in pairs:
            r=data['runs'][device]
            summary=' · '.join(r['issues']) or 'Không phát hiện lỗi trong các phép thử'
            image=base64.b64encode((folder/r['shots'][-1]).read_bytes()).decode()
            css='bad' if r['issues'] else ''
            parts.append(f'<article class="{css}"><b>{html.escape(label)}</b><p>{html.escape(summary)}</p><img alt="Ảnh Chromium" src="data:image/png;base64,{image}"><details><summary>Thao tác</summary>{html.escape(" → ".join(r["actions"]))}</details></article>')
        parts.append('</section>')
    destination.write_text(''.join(parts)+'</html>',encoding='utf8')
