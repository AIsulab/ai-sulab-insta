import pathlib, subprocess, math, shutil
from playwright.sync_api import sync_playwright
URL = "https://claude.com/resources/articles/claude-projects-beta-on-team-and-enterprise"
FPS = 30
def ease(x): return 0.5 - 0.5*math.cos(math.pi*x)
def shoot(pg, d, n):
    for _ in range(n):
        pg.screenshot(path=str(d / f"{shoot.i:05d}.jpg"), type="jpeg", quality=92); shoot.i += 1
def scroll_to(pg, d, y, sec):
    y0 = pg.evaluate("scrollY"); n = int(sec*FPS)
    for k in range(1, n+1):
        pg.evaluate(f"window.scrollTo(0,{y0 + (y-y0)*ease(k/n)})"); shoot(pg, d, 1)
def mark(pg, idx):
    pg.evaluate(f"""()=>{{const e=[...document.querySelectorAll('h1,h2,h3,p,li')].find(x=>x.innerText.startsWith({idx!r}));
      e.style.transition='background-size .8s';e.style.backgroundImage='linear-gradient(#D9FF6A,#D9FF6A)';
      e.style.backgroundRepeat='no-repeat';e.style.backgroundSize='0% 100%';e.style.borderRadius='6px';
      requestAnimationFrame(()=>requestAnimationFrame(()=>e.style.backgroundSize='100% 100%'));}}""")
def top_of(pg, idx, off=200):
    return pg.evaluate(f"[...document.querySelectorAll('h1,h2,h3,p,li')].find(x=>x.innerText.startsWith({idx!r})).getBoundingClientRect().top + scrollY - {off}")
def scene(name, steps):
    d = pathlib.Path(name); shutil.rmtree(d, ignore_errors=True); d.mkdir(); shoot.i = 0
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width":1080,"height":784})
        pg.goto(URL, wait_until="networkidle"); pg.get_by_role("button", name="Reject all cookies").click(); pg.wait_for_timeout(800)
        pg.add_style_tag(content="html{zoom:1.25}")
        pg.wait_for_timeout(500)
        for st in steps: st(pg, d)
        b.close()
    subprocess.run(["ffmpeg","-y","-loglevel","error","-framerate",str(FPS),"-i",str(d/"%05d.jpg"),"-vf","format=yuv420p","-c:v","libx264","-crf","16",f"{name}.mp4"],check=True)
    print(name, shoot.i/FPS, "s")
H1, CL1, CL2, ADM, USE = "Claude projects are now", "Your existing projects are now called", "Upgrading a classic", "As the Project coordinator", "A project uses plan limits"
scene("b4", [lambda pg,d: pg.evaluate(f"window.scrollTo(0,{top_of(pg,H1,180)})"), lambda pg,d: shoot(pg,d,60),
             lambda pg,d: scroll_to(pg,d,top_of(pg,CL1),2.2), lambda pg,d: mark(pg,CL1), lambda pg,d: shoot(pg,d,75),
             lambda pg,d: mark(pg,CL2), lambda pg,d: shoot(pg,d,135)])
scene("b5", [lambda pg,d: pg.evaluate(f"window.scrollTo(0,{top_of(pg,ADM,300)})"), lambda pg,d: shoot(pg,d,30),
             lambda pg,d: scroll_to(pg,d,top_of(pg,ADM),1.6), lambda pg,d: mark(pg,ADM), lambda pg,d: shoot(pg,d,90),
             lambda pg,d: mark(pg,USE), lambda pg,d: shoot(pg,d,135)])
for n in ("b4","b5"):
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",f"{n}.mp4","-vf","fps=1/2.5,scale=360:-1,tile=4x1","-frames:v","1",f"{n}_sheet.jpg"],check=True)
