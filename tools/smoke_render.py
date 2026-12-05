"""Offline legacy-renderer smoke check; writes only into a NEW output directory.

Run: python3 tools/smoke_render.py --browser /usr/bin/chromium --output .sulab/render-smoke
Requires the legacy renderer's playwright/numpy/Pillow and npm ci fonts.
"""
import argparse
import base64
import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import render
import guide
import reel2
from PIL import Image, ImageStat
from playwright.sync_api import sync_playwright


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--browser', required=True)
    parser.add_argument('--output', type=pathlib.Path, required=True)
    args = parser.parse_args()
    out = args.output.resolve()
    if out.exists():
        parser.error('output directory must not already exist')
    if not (render.FONT_DIR / 'Pretendard-Regular.woff2').is_file():
        parser.error('fonts missing; run npm ci first')
    out.mkdir(parents=True)
    counts = {'slides': 0, 'reel_frames': 0, 'short_videos': 0}
    def browser_doc(doc):
        # The managed system browser disallows file:// navigation. Render our
        # generated templates in memory with fonts from this workspace embedded.
        for font in render.FONT_DIR.glob('*.woff2'):
            data = base64.b64encode(font.read_bytes()).decode('ascii')
            doc = doc.replace(f'file://{font}', f'data:font/woff2;base64,{data}')
        return doc
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=args.browser)
        page = browser.new_page(viewport={'width': 1080, 'height': 1350})
        # Block any external requests: this is a local renderer regression check.
        page.route('http://**/*', lambda route: route.abort())
        page.route('https://**/*', lambda route: route.abort())
        for path in sorted(ROOT.glob('*/**/content.json')):
            if path.parts[-3] not in ('posts', 'drafts'):
                continue
            c = json.loads(path.read_text())
            if c.get('theme') == 'recorded':
                continue
            css, types = (guide.CSS, guide.TYPES) if c.get('theme') == 'guide' else (render.BASE_CSS, render.TYPES)
            folder = out / path.parent.name
            folder.mkdir()
            page.set_viewport_size({'width': 1080, 'height': 1350})
            for index, slide in enumerate(c['slides'], 1):
                hp = folder / f'{index:02d}.html'
                hp.write_text(f'<html><meta charset="utf-8"><style>{css}</style><body>{types[slide["type"]](slide,c,index,len(c["slides"]))}</body></html>')
                page.set_content(browser_doc(hp.read_text()))
                page.evaluate('document.fonts.load("700 20px P")')
                page.evaluate('document.fonts.ready')
                assert page.evaluate('document.fonts.check("700 20px P")'), 'font failed'
                page.evaluate('document.getAnimations().forEach(a=>{a.pause();a.currentTime=5000})')
                png = hp.with_suffix('.png')
                page.screenshot(path=str(png))
                with Image.open(png) as image:
                    assert image.size == (1080, 1350)
                    assert max(ImageStat.Stat(image.convert('RGB')).stddev) > 10, 'blank render'
                counts['slides'] += 1
                if index == 1:
                    video = folder / 'smoke.mp4'
                    subprocess.run(['ffmpeg', '-v', 'error', '-loop', '1', '-i', str(png),
                                    '-t', '1', '-r', '3', '-c:v', 'libx264', '-pix_fmt',
                                    'yuv420p', str(video)], check=True)
                    data = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_streams', '-of', 'json', str(video)]))
                    stream = next(s for s in data['streams'] if s['codec_type'] == 'video')
                    assert (stream['width'], stream['height'], stream['pix_fmt']) == (1080, 1350, 'yuv420p')
                    counts['short_videos'] += 1
            page.set_viewport_size({'width': 1080, 'height': 1920})
            for index, (_, body) in enumerate(reel2.scenes(c)):
                if index not in (0, 1, len(c['slides']) - 1):
                    continue
                hp = folder / f'reel-{index}.html'
                hp.write_text(f'<html><meta charset="utf-8"><style>{reel2.CSS}</style><body>{body}</body></html>')
                page.set_content(browser_doc(hp.read_text()))
                page.evaluate('document.fonts.ready')
                page.evaluate('document.getAnimations().forEach(a=>{a.pause();a.currentTime=1300})')
                page.screenshot(path=str(hp.with_suffix('.png')))
                counts['reel_frames'] += 1
        browser.close()
    (out / 'result.json').write_text(json.dumps(counts, indent=2))
    print(json.dumps(counts))


if __name__ == '__main__':
    main()
