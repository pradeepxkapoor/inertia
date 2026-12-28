"""Exercise the local review player, frame stepping and plate inspection."""
from pathlib import Path
import sys, os, subprocess, shutil, tempfile, re
import imageio_ffmpeg
from playwright.sync_api import sync_playwright
qa=Path(__file__).resolve().parent
root=qa.parent
origin=root/'deliverables'
def setup(folder):
    import cv2 as cv
    for name in ('program.js','INERTIA.html','angles.js'):
        shutil.copyfile(origin/name,folder/name)
    shutil.copytree(origin/'type',folder/'type')
    (folder/'Prints').mkdir()
    for film,texture in [('Tangent','rock_face'),('The-Braking-Distance','asphalt_01')]:
        # Use local material studies when testing before rendering the films.
        img=cv.imread(str(root/'shared'/'assets'/(texture+'_diff_2k.jpg')))
        img=cv.resize(img,(1280,540))
        poster=folder/(film+'.jpg')
        assert cv.imwrite(str(poster),img)
        detail=folder/(film+'.png')
        assert cv.imwrite(str(detail),img)
        dest=folder/'Angles'/film
        dest.mkdir(parents=True,exist_ok=True)
        for j in range(81):
            shutil.copyfile(poster,dest/f'{j:04d}.jpg')
        subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-v','error','-y','-loop','1','-i',str(poster),
                        '-vf','scale=640:270','-c:v','libx264','-t','24','-r','24','-pix_fmt','yuv420p','-preset','ultrafast',str(folder/(film+'.mp4'))],check=True)
        for ending in ('-Scope','-X-ray','-X-ray-Scope'):
            shutil.copyfile(folder/(film+'.mp4'),folder/(film+ending+'.mp4'))
        shutil.copyfile(poster,folder/(film+'-X-ray.jpg'))
        for frame in re.findall(r"\[(\d+),'[^']+'\]",(folder/'program.js').read_text(encoding='utf8')):
            name=film+'-'+str(frame).zfill(4)
            shutil.copyfile(poster,folder/'Prints'/(name+'.jpg'))
            shutil.copyfile(detail,folder/'Prints'/(name+'.png'))
        movie,ident=('tangent','0091') if film=='Tangent' else ('braking','0084')
        shot=root/'work'/movie/'rushes'/(ident+'.png')
        name=film+'-'+ident
        interior=origin/'Prints'/(name+'-inside.jpg')
        if shot.is_file() and interior.is_file():
            assert cv.imwrite(str(folder/'Prints'/(name+'.png')),cv.imread(str(shot)))
            assert cv.imwrite(str(folder/'Prints'/(name+'-inside.png')),cv.imread(str(interior)))
        else:shutil.copyfile(detail,folder/'Prints'/(name+'-inside.png'))
def check(folder):
    with sync_playwright() as p:
        browser=p.chromium.launch(channel='chrome',headless=True)
        for width,height in [(1520,1080),(390,844),(740,840)]:
            page=browser.new_page(viewport={'width':width,'height':height})
            errors=[]
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto((folder/'INERTIA.html').as_uri())
            for n,film in enumerate(('Tangent','The-Braking-Distance')):
                if n:page.locator('#second').click()
                page.wait_for_function('document.querySelector("video").readyState>=1 && Array.from(document.querySelectorAll(".stills img")).length===4 && Array.from(document.querySelectorAll(".stills img")).every(el=>el.complete && el.naturalWidth>0)')
                page.evaluate('document.fonts.ready')
                obs=page.evaluate('''() => {const v=document.querySelector('video');return [document.documentElement.scrollWidth, v.duration,v.videoWidth,v.videoHeight,document.querySelector('h2').textContent]}''')
                print(width,obs)
                assert obs[0]<=width and obs[1]==24 and obs[-1]==film.replace('-',' ')
                if folder==origin:assert obs[2:4]==[2560,1080]
                page.screenshot(path=str(qa/f'{film}-{width}.jpg'),quality=90)
                page.locator('#play').click()
                page.wait_for_function('document.querySelector("video").currentTime>.17')
                page.locator('#switchView').click()
                page.wait_for_function('document.getElementById("innerFilm").currentTime>.48 && !document.getElementById("innerFilm").seeking')
                assert page.locator('#innerFilm').evaluate('el=>el.muted && !el.paused')
                assert page.locator('#open').get_attribute('href')==film+'-X-ray.mp4'
                page.wait_for_function('Math.abs(document.getElementById("innerFilm").currentTime-document.getElementById("vid").currentTime)<.06')
                page.locator('#play').click()
                page.locator('#speed').select_option('.5')
                assert page.locator('#vid').evaluate('v=>v.playbackRate')==.5
                page.locator('#seek').evaluate('el=>{el.value=392;el.dispatchEvent(new Event("input"))}')
                page.wait_for_function('!document.querySelector("video").seeking')
                page.keyboard.press('ArrowRight')
                page.wait_for_function('!document.querySelector("video").seeking')
                assert 393<=page.locator('#vid').evaluate('v=>v.currentTime')*24<394
                page.wait_for_function('!document.getElementById("innerFilm").seeking')
                assert 393<=page.locator('#innerFilm').evaluate('v=>v.currentTime')*24<394
                if width==1520:page.screenshot(path=str(qa/f'negative-{film}.jpg'),quality=93)
                page.keyboard.press('x')
                assert page.locator('#switchView').get_attribute('aria-pressed')=='false'
                assert page.locator('#open').get_attribute('href')==film+'.mp4'
                page.locator('#prev').click()
                page.wait_for_function('!document.querySelector("video").seeking')
                assert 392<=page.locator('#vid').evaluate('v=>v.currentTime')*24<393
                page.locator('#mute').click()
                assert page.locator('#vid').evaluate('v=>v.muted')==bool(1-n)
                page.locator('#walk').click()
                for key,expected in [(None,40),('ArrowRight',41),('Home',0),('End',80),('Shift+ArrowLeft',75)]:
                    if key:page.keyboard.press(key)
                    page.wait_for_function(f'document.getElementById("view").dataset.position==="{expected}"')
                page.locator('#centre').click()
                page.wait_for_function('document.getElementById("view").dataset.position==="40"')
                bounds=page.locator('#view').bounding_box()
                page.mouse.move(bounds['width']*.5,bounds['y']+bounds['height']*.5)
                page.mouse.down()
                page.mouse.move(bounds['width']*.25,bounds['y']+bounds['height']*.5,steps=6)
                page.mouse.up()
                page.wait_for_function('Number(document.getElementById("view").dataset.position)<30')
                if n==1:page.screenshot(path=str(qa/f'camera-{width}.jpg'),quality=90)
                page.keyboard.press('Escape')
                assert not page.locator('#arc').evaluate('el=>el.open')
                page.locator('#lookIn').click()
                page.wait_for_function('!document.getElementById("layer").hidden')
                assert page.locator('#zoom').evaluate('dlg=>dlg.scrollWidth<=dlg.clientWidth')
                if folder==origin:
                    assert page.locator('#inside').evaluate('im=>[im.naturalWidth,im.naturalHeight]')==[7680,3240]
                page.screenshot(path=str(qa/f'inside-{film}-{width}.jpg'),quality=92)
                page.keyboard.press('ArrowRight')
                assert page.locator('#split').input_value()=='632'
                page.locator('#inner').click()
                assert page.locator('#split').input_value()=='1000'
                page.locator('#outer').click()
                assert page.locator('#split').input_value()=='0'
                b=page.locator('#detail').bounding_box()
                page.mouse.move(b['x']+.2*b['width'],b['y']+.5*b['height'])
                page.mouse.down()
                page.mouse.move(b['x']+.7*b['width'],b['y']+.5*b['height'],steps=6)
                page.mouse.up()
                assert 695<int(page.locator('#split').input_value())<705
                page.locator('#actual').click()
                page.locator('#larger').click()
                page.keyboard.press('ArrowRight')
                assert page.evaluate('document.getElementById("inside").style.transform===document.getElementById("detail").style.transform')
                page.keyboard.press('Escape')
                for slot,pic in enumerate(page.locator('.stills button').all()):
                    pic.click()
                    page.wait_for_function('document.querySelector("#detail").style.opacity==="1"')
                    if folder==origin:
                        assert page.locator('#detail').evaluate('im=>[im.naturalWidth,im.naturalHeight]')==[7680,3240]
                    group=page.locator('#details button')
                    assert group.count()==3
                    assert page.locator('#zoom').evaluate('dlg=>dlg.scrollWidth<=dlg.clientWidth')
                    for b in group.all():
                        b.click()
                        assert b.get_attribute('aria-pressed')=='true'
                        if folder==origin:
                            assert page.locator('#detail').evaluate('im=>!im.style.transform.includes("NaN")')
                    page.locator('#fit').click()
                    assert page.locator('#details [aria-pressed=true]').count()==0
                    if slot==2:
                        group.nth(1).click()
                        page.wait_for_function('document.getElementById("detail").getAnimations().every(a=>a.playState!=="running")')
                        page.screenshot(path=str(qa/f'print-{film}-{width}.jpg'),quality=93)
                    page.locator('#actual').click()
                    assert 'scale(1)' in page.locator('#detail').evaluate('im=>im.style.transform')
                    page.locator('#larger').click()
                    page.keyboard.press('ArrowRight')
                    page.keyboard.press('0')
                    page.keyboard.press('1')
                    assert 'scale(1)' in page.locator('#detail').evaluate('im=>im.style.transform')
                    page.locator('#fit').click()
                    page.keyboard.press('Escape')
                page.evaluate('scrollTo(0,0)')
            assert not errors,errors
            page.close()
        browser.close()
if '--test' in sys.argv:
    with tempfile.TemporaryDirectory(dir=qa) as td:
        f=Path(td); setup(f); check(f)
else:check(origin)
