import sys,subprocess,os,json,numpy as np
from playwright.sync_api import sync_playwright
L=json.load(open('timeline/layout.json')); A=np.array(L['anchors'])
a,b,name=float(sys.argv[1]),float(sys.argv[2]),sys.argv[3]
n=round((b-a)*30); tmp=f"build/{name}.tmp.mp4"
ff=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","image2pipe","-framerate","30","-c:v","mjpeg","-i","-",
 "-c:v","libx264","-crf","18","-preset","veryfast","-pix_fmt","yuv420p","-r","30",tmp],stdin=subprocess.PIPE)
with sync_playwright() as p:
    br=p.chromium.launch(executable_path=os.environ.get("CHROME","/usr/bin/google-chrome"))
    pg=br.new_page(viewport={"width":1920,"height":1080})
    pg.goto('file://'+os.path.abspath('explainer.html')); pg.wait_for_timeout(300)
    for i in range(n):
        t=a+i/30; T=float(np.interp(t,A[:,0],A[:,1]))
        pg.evaluate(f"render({T})")
        ff.stdin.write(pg.screenshot(type="jpeg",quality=92))
    br.close()
ff.stdin.close()
if ff.wait()==0: os.rename(tmp,f"build/{name}.mp4")
