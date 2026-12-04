const VW = 1080, VH = 783; let ZOOM = 1;
const rec = { on: false, frames: [], dir: '' };
async function prep(p) {
  await p.setViewportSize({ width: VW, height: VH });
  const hide = p.getByRole('button', { name: '사이드바 숨기기' });
  if (await hide.count()) { await hide.first().click(); await sleep(500); }
  const css = `main [role=list]{filter:blur(12px)!important} [role=feed] article:first-of-type{filter:blur(9px)!important}
  #fakecur{position:fixed;z-index:2147483647;width:26px;height:26px;pointer-events:none;left:${VW/2}px;top:${VH/2}px;
  transition:left .6s cubic-bezier(.3,.7,.2,1),top .6s cubic-bezier(.3,.7,.2,1)}
  #fakecur svg{filter:drop-shadow(0 2px 3px #0006)}
  #fakecur.down{transform:scale(.85)}`;
  await p.evaluate((c) => { const st = document.createElement('style'); st.textContent = c; document.head.appendChild(st); }, css);
  await p.evaluate(() => { const d = document.createElement('div'); d.id = 'fakecur';
    d.innerHTML = '<svg width="26" height="26" viewBox="0 0 24 24"><path d="M4 2l16 10-7 1.5L9.5 21z" fill="#111" stroke="#fff" stroke-width="1.6"/></svg>';
    document.body.appendChild(d); });
}
async function startRec(p, name) {
  rec.dir = `./artifacts/${name}`; await fs.mkdir(rec.dir, { recursive: true });
  rec.on = true; rec.frames = []; const t0 = Date.now();
  rec.loop = (async () => { let i = 0; while (rec.on) {
    const f = `${rec.dir}/${String(i).padStart(4, '0')}.jpg`;
    await p.screenshot({ path: f, type: 'jpeg', quality: 90 }); rec.frames.push([f, Date.now() - t0]); i++; } })();
}
async function stopRec() { rec.on = false; await rec.loop;
  await fs.writeFile(`${rec.dir}/times.json`, JSON.stringify(rec.frames)); console.log('frames', rec.frames.length, rec.frames.at(-1)[1], 'ms'); }
async function cur(p, loc) {
  const b = await loc.boundingBox(); if (!b) return;
  await p.evaluate(([x, y]) => { const c = document.getElementById('fakecur'); if (!c) return; c.style.left = x + 'px'; c.style.top = y + 'px'; }, [b.x + b.width * 0.5, b.y + b.height * 0.55]);
  await sleep(750);
}
async function tap(p, loc) { await cur(p, loc);
  await p.evaluate(() => document.getElementById('fakecur')?.classList.add('down')); await sleep(120);
  await p.evaluate(() => document.getElementById('fakecur')?.classList.remove('down')); await loc.click(); }
async function typeIn(p, loc, text) { await tap(p, loc); await loc.pressSequentially(text, { delay: 70 }); }
async function prep2(p) {  // 페이지 이동 뒤 스타일·커서 다시 넣기
  if (await p.evaluate(() => !!document.getElementById('fakecur'))) return;
  await prep(p);
}
async function hideName(p) {
  await p.evaluate(() => { const f = () => { const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    let n; while ((n = w.nextNode())) { if (/이대표|DESKSUB|dlwlstn/.test(n.nodeValue) && n.parentElement) n.parentElement.style.filter = 'blur(8px)'; } };
    f(); setInterval(f, 150); });
}
