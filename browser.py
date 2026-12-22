"""Only run locally reviewed scenarios in an isolated test environment."""
import json
import os
import sys
import runpy
from harness import STATE, SIZES, read, snapshot, digest

def capture():
    folder=STATE/'ui'
    folder.mkdir(parents=True,exist_ok=True)
    manifest=folder/'run.json'
    manifest.unlink(missing_ok=True)
    try:
        from playwright.sync_api import sync_playwright
        head,paths=snapshot()
        task=read(STATE/'task.json')
        if task['ui'] is not True:
            raise ValueError('ui')
        scenario=runpy.run_path(str(STATE/'scenario.py'))['scenario']
        data={'head':head,'id':task['id'],'runs':{}}
        with sync_playwright() as pw:
            browser=pw.chromium.launch(executable_path=os.getenv('BEESKY_CHROME'))
            for name,(w,h) in SIZES.items():
                ctx=browser.new_context(viewport={'width':w,'height':h},has_touch=name!='desktop',is_mobile=name!='desktop')
                ctx.tracing.start(screenshots=True,snapshots=True)
                page=ctx.new_page()
                page.set_default_timeout(7000)
                errors=[]
                page.on('pageerror',lambda e: errors.append('pageerror'))
                page.on('console',lambda m: errors.append('console') if m.type=='error' else None)
                page.on('requestfailed',lambda r: errors.append('network'))
                page.on('response',lambda r: errors.append('HTTP '+str(r.status)) if r.status>=400 else None)
                actions=[]
                try:
                    scenario(page,actions)
                    if not actions or page.evaluate('document.documentElement.scrollWidth > innerWidth'):
                        errors.append('actions/layout')
                except Exception as exc:
                    errors.append(type(exc).__name__)
                image=folder/(name+'.png')
                trace=folder/(name+'.zip')
                page.screenshot(path=image,full_page=True)
                ctx.tracing.stop(path=trace)
                ctx.close()
                data['runs'][name]={'size':[w,h],'actions':actions,'passed':not errors,
                    'errors':errors,'png':digest(image),'zip':digest(trace)}
                print(name,errors or 'OK',file=sys.stderr)
            browser.close()
        if snapshot()!=(head,paths):
            raise ValueError('HEAD changed')
        manifest.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
        return int(any(not r['passed'] for r in data['runs'].values()))
    except Exception as exc:
        print('BLOCKED ·',type(exc).__name__,str(exc).splitlines()[0][:160],file=sys.stderr)
        return 2
