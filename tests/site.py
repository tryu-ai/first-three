"""Exercise the whole game including every local video and the score checker."""
import argparse,os,json,tempfile
from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
def test(b,w,location,runfull,folder):
    ctx=b.new_context(viewport={'width':w,'height':900},locale='zh-CN',accept_downloads=True)
    ctx.set_default_timeout(10000)
    p=ctx.new_page();errors=[];network=[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.on('request',lambda r:network.append((r.method,r.url)))
    def wait(expr):
        import time
        deadline=time.monotonic()+12
        while time.monotonic()<deadline:
            if p.evaluate('()=>('+expr+')'):return
            p.wait_for_timeout(40)
        raise AssertionError((expr,p.evaluate('[mode,turn,phase,players.map(v=>[v.duration,v.currentTime,v.readyState,v.error?.message])]'),errors))
    p.goto(location+'#zh');wait('players.every(v=>v.readyState>=2)')
    def noedge():assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(w,p.url)
    def click(s):p.locator(s).click()
    def strval(s):return p.locator('#'+s).inner_text()
    noedge()
    assert p.evaluate('players.every(v=>v.muted&&v.duration===3&&v.videoWidth===640)')
    if folder and w in (1360,390):
        p.screenshot(path=str(folder/('home'+str(w)+'.png')))
    if runfull:
        for i in range(11):
            wait('players.every(v=>v.readyState>=2&&v.duration===3)')
            click('#watch')
            if i==0:
                wait('players.every(v=>v.currentTime>.12)');click('#watch')
                assert p.evaluate('players.every(v=>v.paused)');click('#watch')
            if i==0 or runfull=='real':
                wait('mode==="ended"')
            else:wait('players.every(v=>v.currentTime>0)')
            noedge();idx=p.evaluate('pair().findIndex(q=>q.ok)')
            if i%2:idx=1-idx
            if i==0:p.keyboard.press('A' if idx==0 else 'B')
            else:click('#'+('A' if not idx else 'B')+' button')
            wait('players.every(v=>v.readyState>=2&&v.duration===5&&v.currentTime>0)')
            assert int(strval('answered'))==i+1 and int(strval('hits'))==i//2+1
            assert p.locator('.panel.win').count()==1
            if i in (0,10) or runfull=='real':wait('mode==="ended"')
            if i==0:
                click('#watch');wait('players.every(v=>v.duration===3&&v.currentTime>0)')
                click('#suffix');wait('players.every(v=>v.duration===5&&v.currentTime>0)')
            if i%2:click('#lang')
            noedge();click('#next')
        assert p.locator('#result').is_visible() and p.evaluate('score()')==[6,4]
        with p.expect_download() as r:click('#card')
        png=Path(r.value.path()).read_bytes()
        assert png[:4]==b'\x89PNG'
        if folder:(folder/'example-card.png').write_bytes(png)
        click('#restart');assert strval('answered')=='0'
    else:
        click('#watch');wait('players.every(v=>v.currentTime>.1)')
        click('#B button');wait('players.every(v=>v.currentTime>0&&v.duration===5)');click('#next')
    click('#audit')
    assert (strval('matched'),strval('pooled'),strval('ratio'))==('0.554','0.734','1.65%')
    if folder:p.screenshot(path=str(folder/('lab'+str(w)+'.png')))
    for k,s in [('both','0.524'),('primary','0.555'),('family','0.500')]:
        click(f'[data-key={k}]');assert strval('matched')==s
        noedge();click('#lang');noedge()
    click('#cellsCaption');noedge()
    with p.expect_download() as r:click('#template')
    example=Path(r.value.path()).read_bytes();assert len(example.splitlines())==3119
    click('[data-key=upload]')
    def upload(q):
        p.locator('#file').set_input_files(dict(name='temp.csv',mimeType='text/csv',buffer=q))
    upload(example);wait('!document.getElementById("numbers").hidden');assert strval('matched')=='0.500'
    noedge();click('#clear')
    upload(b'task,policy,success,score\n<bad>,r,0,1\nx,z,1,2')
    wait('document.getElementById("msg").textContent.length>1')
    assert not p.locator('#numbers').is_visible()
    p.locator('#csv').fill('task,policy,success,score\nTestQ,AAA,0,.11\nTestQ,AAA,1,.30')
    click('#apply');assert strval('matched')=='—'
    p.locator('#min').select_option('1');assert strval('matched')=='1.000'
    with p.expect_download() as r:click('#save')
    payload=Path(r.value.path()).read_text()
    assert 'TestQ' not in payload and 'AAA' not in payload and '1.000' in payload
    p.locator('#csv').fill('modified');assert not p.locator('#numbers').is_visible()
    click('#example');noedge();click('#clear');click('#quiz');noedge()
    assert not errors,errors
    u=urlparse(location)
    assert all(m=='GET' and urlparse(url).netloc==u.netloc and urlparse(url).scheme==u.scheme for m,url in network)
    print(w,'OK',len(network),'requests',runfull or 'short',flush=True)
    ctx.close()
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--url',default=(ROOT/'index.html').as_uri())
    ap.add_argument('--real',action='store_true');ap.add_argument('--shots',type=Path);ap.add_argument('--mobile',action='store_true')
    opt=ap.parse_args()
    with sync_playwright() as api:
        b=api.chromium.launch(channel='chrome')
        for i,width in enumerate([1360,390,320,768,1024]):
            deep=i==(1 if opt.mobile else 0)
            test(b,width,opt.url,('real' if opt.real else 'fast') if deep else '',opt.shots)
        b.close()
