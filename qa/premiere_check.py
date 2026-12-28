"""Screen the release offline in Chrome and check the actual files linked by the menu."""
from pathlib import Path
import os,shutil,sys,json,subprocess
from playwright.sync_api import sync_playwright
qa=Path(__file__).resolve().parent
root=qa.parent
origin=root/'deliverables'
sys.path.insert(0,str(root/'show'))
from names import reels,program
def prep():
    import cv2 as cv
    folder=qa/'lobby'
    folder.mkdir(exist_ok=True)
    if not (folder/'Inertia-Release.jpg').exists():
        subprocess.run([sys.executable,'show/keyart.py','--proof','--folder','qa/landscape','--out','qa/lobby'],check=True,cwd=root)
    subprocess.run([sys.executable,'show/postcards.py','--proof','--out',str(folder)],check=True,cwd=root)
    for f in ['Premiere.html','premiere.js','cameras.js','glass.js','reels.js','takes.js']:shutil.copyfile(origin/f,folder/f)
    shutil.copytree(origin/'Takes',folder/'Takes',dirs_exist_ok=True)
    for dir in ['type','Prints']:(folder/dir).mkdir(exist_ok=True)
    # Rehearsal controls use small working prints in this disposable copy.
    for file in folder.glob('Inertia-*.jpg'):
        assert cv.imwrite(str(folder/'Prints'/(file.stem+'.png')),cv.imread(str(file)))
    shutil.copyfile(qa/'Inertia-Colour-Test.mp4',folder/'Inertia.mp4')
    shutil.copyfile(folder/'Inertia-Crossing.jpg',folder/'Inertia.jpg')
    for f in ['type/Archivo.ttf','Prints/Tangent-0091.jpg','Prints/The-Braking-Distance-0084.jpg']:shutil.copyfile(origin/f,folder/f)
    for car,key,f in [('braking','The-Braking-Distance',73),('tangent','Tangent',103)]:
        src=root/car/'making'/'bench.mp4'
        if src.is_file():
            v=cv.VideoCapture(str(src));v.set(cv.CAP_PROP_POS_FRAMES,f);im=v.read()[1];v.release()
        else:im=cv.imread(str(origin/'Prints'/'Tangent-0308.jpg'))
        assert cv.imwrite(str(folder/(key+'-Bench.jpg')),im)
    # The layout fixtures keep both lenses on one real still and print
    # a moving timecode. Only for testing controls in a rehearsal folder.
    import imageio_ffmpeg as ff, numpy as np
    for name,first,last,n in [
        ('Bloom','tangent/bloom/current/0225.png','tangent/bloom/flower/0225.png',96),
        ('Tide','braking/tide/proofs/flight216.png','braking/tide/proofs/tungsten216.png',96),
        ('Crossing','qa/horizon/j/1261.png','qa/horizon/reverse2/1261.png',100)]:
        dest=folder/'Cameras'/(name+'.mp4')
        if dest.is_file():continue
        dest.parent.mkdir(exist_ok=True,parents=True)
        frames=np.vstack([cv.resize(cv.imread(str(root/p)),(896,378)) for p in [first,last]])
        cmd=[ff.get_ffmpeg_exe(),'-loglevel','error','-y','-f','rawvideo','-pixel_format','bgr24',
             '-video_size','896x756','-framerate','24','-i','pipe:0','-an','-c:v','libx264','-threads','2',
             '-pix_fmt','yuv420p','-g','6','-preset','ultrafast',str(dest)]
        with subprocess.Popen(cmd,stdin=subprocess.PIPE) as job:
            for k in range(n):
                img=frames.copy()
                for base in (0,378):
                    cv.putText(img,'CONTROL TEST  %03d'%k,(15,27+base),cv.FONT_HERSHEY_SIMPLEX,.6,(153,235,255),2)
                job.stdin.write(img.tobytes())
            job.stdin.close()
            assert job.wait()==0
    return folder

def glass_test(page,width,final):
    page.locator('#thumbs button').nth(0).click()
    page.locator('#full').click()
    page.wait_for_selector('#glass[open]')
    photo=page.locator('#glassStage img')
    page.wait_for_function('glassState.innerText.includes("×")')
    if final:assert photo.evaluate('im=>im.naturalWidth===7680 && im.naturalHeight===3240')
    assert page.locator('#glassTitle').inner_text()=='The crossing'
    assert page.locator('#glass').evaluate('el=>el.scrollWidth<=el.clientWidth+1 && el.scrollHeight<=el.clientHeight+1')
    page.locator('#glassFit').click()
    assert page.locator('#glassMinus').is_disabled()
    page.locator('#details button').nth(0).click()
    assert page.locator('#details button').nth(0).get_attribute('aria-pressed')=='true'
    capture=qa/f'print-{width}.jpg'
    page.screenshot(path=str(capture),quality=95)
    # A loaded 8K image can still be blank on the first paint. Test pixels
    # from the picture itself, clear of the viewer controls and the margins.
    import cv2 as cv
    gray=cv.imread(str(capture),cv.IMREAD_GRAYSCALE)
    h,w=gray.shape
    centre=gray[2*h//5:3*h//5,w//4:3*w//4]
    assert centre.mean()>10 and centre.std()>6,(width,centre.mean(),centre.std())
    page.keyboard.press('1')
    assert page.locator('#glassLevel').inner_text()=='100%'
    initial=photo.bounding_box()
    b=page.locator('#glassStage').bounding_box()
    x=b['x']+b['width']*.5
    y=b['y']+b['height']*.5
    page.mouse.move(x,y);page.mouse.down()
    page.mouse.move(x-57,y+36,steps=4);page.mouse.up()
    assert abs(photo.bounding_box()['x']-initial['x']+57)<2
    page.keyboard.press('ArrowRight')
    assert abs(photo.bounding_box()['x']-initial['x']+57+55)<2
    page.keyboard.press('0')
    assert page.locator('#glassMinus').is_disabled()
    page.locator('#glassPlus').click()
    assert page.locator('#glassMinus').is_enabled()
    page.locator('#watchShot').click()
    page.wait_for_function('theater.open && !reel.paused && reel.currentTime>37.51 && reel.readyState>1')
    assert page.locator('#reel').evaluate('el=>el.currentTime<43')
    page.locator('#reel').evaluate('el=>{el.pause();el.currentTime=405/24}')
    page.wait_for_function('!inspect.hidden && !reel.seeking')
    page.locator('#inspect').click()
    page.wait_for_function('glass.open && glassState.innerText.includes("×")')
    assert page.locator('#glassTitle').inner_text()=='The fork'
    assert page.locator('#watchShot').is_hidden()
    page.locator('#details button').nth(2).click()
    page.keyboard.press('Escape')
    page.wait_for_function('!glass.open && theater.open && reel.paused')
    assert abs(page.locator('#reel').evaluate('el=>el.currentTime')-405/24)<.001
    page.locator('#reel').evaluate('el=>el.play()')
    page.locator('#reel').press('z')
    page.wait_for_function('glass.open && reel.paused && glassState.innerText.includes("×")')
    page.keyboard.press('z')
    page.wait_for_function('!glass.open && !reel.paused')
    page.locator('#dismiss').click()
    page.wait_for_function('!theater.open')
    print(width,'8K controls and film return passed',flush=True)

def camera_test(page,width,final):
    page.locator('#seeCameras').click()
    page.wait_for_selector('#lenses[open]')
    for j,n in enumerate([96,96,100]):
        if j:page.locator('#cameraChoices button').nth(j).click()
        page.wait_for_function('twins.readyState>=2 && !twins.paused && twins.currentTime>.07')
        assert page.locator('#lensMissing').is_hidden()
        v=page.locator('#twins').evaluate('v=>[v.videoWidth,v.videoHeight,v.duration,v.getAttribute("src")]')
        assert v[:2]==([1920,1620] if final else [896,756])
        assert abs(v[2]*24-n)<.02 and v[3].endswith(['Bloom.mp4','Tide.mp4','Crossing.mp4'][j]),v
        page.keyboard.press('Space')
        assert page.locator('#twins').evaluate('v=>v.paused')
        page.locator('#frameSeek').evaluate("v=>{v.value=48;v.dispatchEvent(new Event('input'));}")
        page.keyboard.press('ArrowRight')
        page.wait_for_function('!twins.seeking && Math.floor(twins.currentTime*24)===49')
        assert page.locator('#frameNumber').inner_text()==('Frame 1305' if j==2 else 'Frame 217')
        page.locator('#backFrame').click()
        page.wait_for_function('!twins.seeking && Math.floor(twins.currentTime*24)===48')
        for k,name in enumerate(('a','b','both')):
            page.locator('#lensTypes button').nth(k).click()
            assert page.locator('#lensScreen').get_attribute('data-view')==name
            rect=page.locator('#lensScreen').bounding_box()
            assert abs(rect['width']/rect['height']-(32/27 if k==2 else 64/27))<.025,rect
            assert page.locator('#lenses').evaluate('d=>d.scrollWidth<=d.clientWidth && d.scrollHeight<=d.clientHeight+1')
            assert page.locator('#twins').evaluate('v=>Math.floor(v.currentTime*24)===48')
        if j==0 or (width==1512 and j==2):page.screenshot(path=str(qa/f'cameras-{width}-{j}.jpg'),quality=92)
    page.keyboard.press('Escape')
    page.wait_for_function('!lenses.open && !twins.hasAttribute("src")')

def test(folder):
    final=folder==origin
    assert (folder/'reels.js').read_text(encoding='utf8')==program()
    with sync_playwright() as p:
        browser=p.chromium.launch(channel='chrome',headless=True)
        for width,height in [(1512,982),(1024,768),(785,420),(390,844),(340,700)]:
            page=browser.new_page(viewport=dict(width=width,height=height))
            errors=[]
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.on('requestfailed',lambda r:errors.append(r.url) if r.resource_type in ['image','font','stylesheet','script'] else None)
            page.goto((folder/'Premiere.html').as_uri())
            page.evaluate('document.fonts.ready')
            page.evaluate('Array.from(document.images).forEach(img=>img.loading="eager")')
            page.wait_for_function('Array.from(document.images).filter(el=>el.hasAttribute("src")).every(el=>el.complete&&el.naturalWidth>0)')
            dw,mw=page.evaluate('[document.documentElement.scrollWidth, innerWidth]')
            assert dw==mw,(dw,mw)
            assert page.locator('.entry').count()==4
            page.screenshot(path=str(qa/f'lobby-{width}.jpg'),quality=94,full_page=True)
            print(width,'programme fits',flush=True)
            assert page.locator('#thumbs button').count()==7
            assert page.locator('#playAll small').text_content()=='06:08'
            for j in range(7):
                page.locator('#thumbs button').nth(j).click()
                page.wait_for_function('document.getElementById("photograph").complete && document.getElementById("photograph").naturalWidth>0')
                png=page.locator('#full').get_attribute('href')
                scene=page.locator('#sceneDownload').get_attribute('href')
                assert png==page.locator('#plateDownload').get_attribute('href')
                assert page.locator('#position').inner_text()==f'{j+1:02} / 07'
                if final:
                    for f in (png,scene):assert (folder/f).is_file(),f
            page.locator('#nextPrint').click()
            assert page.locator('#position').inner_text().startswith('01')
            page.keyboard.press('ArrowLeft')
            assert page.locator('#position').inner_text().startswith('07')
            page.locator('#nextPrint').click()
            glass_test(page,width,final)
            for k in range(2):
                page.locator('.compare').nth(k).click()
                page.wait_for_selector('#proof[open]')
                assert page.locator('#versions button').count()==5
                for n in range(5):
                    page.locator('#versions button').nth(n).click()
                    page.wait_for_function('[earlier,later].every(el=>el.complete&&el.naturalWidth>0)')
                    page.keyboard.press('ArrowRight')
                    assert page.locator('#scrub').input_value()=='515'
                    page.locator('#bEnd').click()
                    assert page.locator('#scrub').input_value()=='0'
                    page.locator('#aEnd').click()
                    x=page.locator('#comparison').bounding_box()
                    page.mouse.click(x['x']+.47*x['width'],x['y']+.58*x['height'])
                    assert abs(int(page.locator('#scrub').input_value())-470)<6
                page.locator('#magnify').click()
                assert page.locator('#magnify').get_attribute('aria-pressed')=='true'
                if k:
                    page.locator('#versions button').nth(1).click()
                    page.screenshot(path=str(qa/f'pair-{width}.jpg'),quality=92)
                assert page.locator('#proof').evaluate('el=>el.scrollWidth<=el.clientWidth')
                page.keyboard.press('Escape')
            camera_test(page,width,final)
            if final:
                links=page.locator('a[href]').evaluate_all('els=>els.map(a=>a.getAttribute("href"))')
                for href in links:
                    if href.startswith('#'):assert page.locator(href).count()==1,href
                    else:assert (folder/href.split('#')[0]).is_file(),href
                indices=range(len(reels)) if width in [390,1512] else [0,4,5]
                for i in indices:
                    stem,title,n,cov=list(reels.values())[i]
                    page.locator('#launchPlay' if not i else '#studioPlay' if i==5 else f'[data-play="{i}"]').click()
                    page.wait_for_function('reel.currentTime>.12 && reel.readyState>1')
                    details=page.locator('video#reel').evaluate('v=>[v.videoWidth,v.videoHeight,v.duration,v.getAttribute("src")]')
                    assert details==[1920,1080,n/24,stem+'.mp4'],details
                    assert page.locator('#playing').inner_text()==title
                    assert page.locator('#save').get_attribute('href')==stem+'.mp4'
                    if not i or i==4:
                        page.screenshot(path=str(qa/f'screen-{i}-{width}.jpg'),quality=90)
                    assert page.locator('#jump option').count()>4
                    page.locator('#jump').select_option(index=2)
                    page.wait_for_function('!reel.seeking&&reel.currentTime>1')
                    assert page.locator('#missing').is_hidden()
                    sizes=page.locator('#theater').evaluate('d=>[d.scrollWidth,d.clientWidth,d.scrollHeight,d.clientHeight]')
                    assert sizes[0]<=sizes[1] and sizes[2]<=sizes[3]+1,sizes
                    page.keyboard.press('Escape')
                    page.wait_for_function('!theater.open && !reel.hasAttribute("src")')
                if width in [390,1512]:
                    page.locator('#playAll').click()
                    for i,info in enumerate(reels.values()):
                        page.wait_for_function('file=>reel.getAttribute("src")===file&&reel.currentTime>.12&&!reel.paused',arg=info[0]+'.mp4')
                        page.locator('#reel').evaluate('v=>v.currentTime=v.duration-.23')
                    page.wait_for_function('reel.ended')
                    page.locator('#forward').click()
                    page.wait_for_function('reel.getAttribute("src")==="Inertia.mp4" && reel.currentTime>.05')
                    page.locator('#dismiss').click()
                    page.wait_for_function('!theater.open')
                    page.locator('.silver .links a').first.click()
                    page.wait_for_function('document.getElementById("second")?.getAttribute("aria-pressed")==="true"')
                    page.locator('.wordmark').click()
                    page.wait_for_selector('#launchPlay')
            assert not errors,errors
            page.close()
        browser.close()
if __name__=='__main__':test(prep() if '--proof' in sys.argv else origin)
