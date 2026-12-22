"""Capture one 3840x2160 still per distinct shot in cues.json.

Panels come straight from the Close Read page (served locally from the repo
root): the step that owns the verse is scrolled into reading position, then
TextEffects.highlight() sets the cue's exact highlight. Act/step/credit cards
are drawn here in the site's fonts and colors.

usage: python3 capture.py cues.json OUTDIR
writes OUTDIR/<shot-hash>.png and OUTDIR/shots.json {hash: {"file", "focus": [x,y,w,h] | null, "frame": text box | null}}
"""
import functools, hashlib, http.server, io, json, sys, threading
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
W, H = 3840, 2160
BG = (250, 248, 244)  # --color-bg


def shot_key(s):
    return hashlib.sha1(json.dumps(s, sort_keys=True).encode()).hexdigest()[:12]


def serve():
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Q, directory=str(ROOT)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{srv.server_address[1]}"


FREEZE = """
.progress-bar, .section-nav, .scroll-hint { display: none !important; }
*, *::before, *::after { animation: none !important; transition: none !important; }
"""

CARD = """<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Frank+Ruhl+Libre:wght@400;500;700&family=Crimson+Text:ital,wght@0,400;0,600;1,400&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<style>
html,body{margin:0;width:1920px;height:1080px;background:#f5f0e8;color:#2a2520;}
body{display:flex;align-items:center;justify-content:center;flex-direction:column;text-align:center}
.kicker{font:500 22px Inter,sans-serif;letter-spacing:.32em;text-transform:uppercase;color:#8b5e3c;margin-bottom:34px}
.heading{font:400 92px 'Crimson Text',serif;font-style:italic;line-height:1.1}
.rule{width:120px;height:2px;background:rgba(139,94,60,.35);margin:46px auto 0}
ol{list-style:none;padding:0;margin:40px 0 0;counter-reset:s;text-align:left}
ol li{counter-increment:s;font:400 46px 'Crimson Text',serif;line-height:1.75;color:#2a2520}
ol li::before{content:counter(s);display:inline-block;width:64px;font:500 30px Inter,sans-serif;color:#8b5e3c}
.small{font:400 34px 'Crimson Text',serif;color:#5c554b;line-height:1.6;max-width:1300px}
.small i{color:#2a2520}
</style></head><body>__BODY__</body></html>"""


def card_html(s):
    if s["card"] == "act":
        body = f'<div class="kicker">{s["kicker"]}</div><div class="heading">{s["heading"]}</div><div class="rule"></div>'
    elif s["card"] == "steps":
        items = ["Divide it into parts", "Read the story on its own", "List its elements",
                 "Match them up", "Draw conclusions", "Go back to the Bible"]
        body = ('<div class="kicker">Six steps for reading a mashal</div><ol>'
                + "".join(f"<li>{i}</li>" for i in items) + "</ol>")
    else:  # credits
        body = ('<div class="kicker">The King and the Warrior</div>'
                '<div class="small">Based on Simi Peters, <i>Learning to Read Midrash</i>, chapter 2 '
                '(Urim Publications, 2004).<br>Midrash Tanhuma, Genesis and Rashi texts via Sefaria.<br><br>'
                'Read it as a Close Read: sefaria.org</div>')
    return CARD.replace("__BODY__", body)


def composite(png, box=None, scale=1.0):
    """Center a captured image on the 4K canvas."""
    im = Image.open(io.BytesIO(png)).convert("RGB")
    if scale != 1.0:
        im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
    canvas = Image.new("RGB", (W, H), BG)
    x, y = (W - im.width) // 2, (H - im.height) // 2
    canvas.paste(im, (x, y))
    return canvas, (x, y)


def main(cues_path, outdir):
    spec = json.load(open(cues_path))
    out = Path(outdir); out.mkdir(parents=True, exist_ok=True)
    shots = {}
    base = serve()
    url = f"{base}/?sheet={spec['sheet']}"
    with sync_playwright() as p:
        b = p.chromium.launch()
        page = b.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=2)
        page.goto(url); page.evaluate("document.fonts.ready"); page.wait_for_timeout(900)
        page.add_style_tag(content=FREEZE); page.wait_for_timeout(200)

        # A sharper context for the commentary card, which is narrow on the page.
        page4 = b.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=4)
        page4.goto(url); page4.evaluate("document.fonts.ready"); page4.wait_for_timeout(900)
        page4.add_style_tag(content=FREEZE)

        cardpage = b.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=2)

        def activate(pg, step, group):
            pg.evaluate("""(id) => {
              const c = document.querySelector(`.step-card[data-step-id="${CSS.escape(id)}"] .card-inner`);
              const r = c.getBoundingClientRect();
              window.scrollTo({top: r.top + scrollY + r.height / 2 - 0.5 * innerHeight, behavior: 'instant'});
            }""", step)
            pg.wait_for_function("""([id, group]) => {
              const c = document.querySelector(`.step-card[data-step-id="${CSS.escape(id)}"]`);
              const a = document.getElementById(group).querySelector('.primary-text-area .primary-text-content.active');
              return c.classList.contains('is-active') && a && !a.classList.contains('fading-out')
                && getComputedStyle(a).opacity === '1';
            }""", arg=[step, group], timeout=5000)
            pg.wait_for_timeout(250)

        for c in spec["cues"]:
            s = c["shot"]; k = shot_key(s)
            if k in shots: continue
            focus = frame = None
            if s.get("panel"):
                v = spec["verses"][s["panel"]]
                activate(page, v["step"], v["group"])
                info = page.evaluate("""([group, hl, effect, lang]) => {
                  const sec = document.getElementById(group);
                  if (hl.length) TextEffects.highlight(hl, {effect, animate: false, sectionEl: sec});
                  else TextEffects.reset(false, sec);
                  const area = sec.querySelector('.primary-text-area');
                  const r = area.getBoundingClientRect();
                  const boxes = [...sec.querySelectorAll('.primary-text-content.active .word-group.highlighted')]
                    .filter(s => !lang || s.dataset.lang === lang)
                    .flatMap(s => [...s.getClientRects()]).filter(q => q.width > 0)
                    .map(q => [q.left, q.top, q.right, q.bottom]);
                  const t = sec.querySelector('.primary-text-content.active').getBoundingClientRect();
                  return {area: [r.left, r.top, r.width, r.height], boxes, text: [t.left, t.top, t.right, t.bottom]};
                }""", [v["group"], s.get("hl", []), s.get("effect", "highlight"), s.get("lang")])
                page.wait_for_timeout(120)
                ax, ay, aw, ah = info["area"]
                # skip the panel's 4px left edge (its border/shadow) so no seam shows
                clip = {"x": ax + 4, "y": ay, "width": aw - 4, "height": ah}
                canvas, (ox, oy) = composite(page.screenshot(clip=clip))
                to = lambda x, y: (ox + (x - clip["x"]) * 2, oy + (y - clip["y"]) * 2)
                (T0, U0), (T1, U1) = to(*info["text"][:2]), to(*info["text"][2:])
                frame = [T0, U0, T1 - T0, U1 - U0]
                if s.get("zoom") and info["boxes"]:
                    # Zoom on the Hebrew lines only when Hebrew is lit, else everything lit.
                    bx = info["boxes"]
                    x0 = min(q[0] for q in bx); y0 = min(q[1] for q in bx)
                    x1 = max(q[2] for q in bx); y1 = max(q[3] for q in bx)
                    (X0, Y0), (X1, Y1) = to(x0, y0), to(x1, y1)
                    focus = [X0, Y0, X1 - X0, Y1 - Y0]
            elif s.get("title"):
                page.evaluate("window.scrollTo({top: 0, behavior: 'instant'})"); page.wait_for_timeout(300)
                canvas, _ = composite(page.screenshot())
                tb = page.evaluate("""() => { const r = document.querySelector('.title-screen').querySelectorAll('*');
                  const bs = [...r].map(e => e.getBoundingClientRect()).filter(b => b.width > 0);
                  return [Math.min(...bs.map(b => b.left)), Math.min(...bs.map(b => b.top)),
                          Math.max(...bs.map(b => b.right)), Math.max(...bs.map(b => b.bottom))]; }""")
                frame = [tb[0] * 2, tb[1] * 2, (tb[2] - tb[0]) * 2, (tb[3] - tb[1]) * 2]
            elif s.get("rashi"):
                activate(page4, "j-rashi", "section-j")
                el = page4.locator('.step-card[data-step-id="j-rashi"] .card-inner')
                png = el.screenshot()
                im = Image.open(io.BytesIO(png))
                scale = min(3000 / im.width, 1900 / im.height, 1.0)
                canvas, _ = composite(png, scale=scale)
            else:
                cardpage.set_content(card_html(s)); cardpage.evaluate("document.fonts.ready"); cardpage.wait_for_timeout(300)
                canvas, _ = composite(cardpage.screenshot())
            f = out / f"{k}.png"
            canvas.save(f)
            shots[k] = {"file": f.name, "focus": focus, "frame": frame}
            print(c["id"], k, "focus" if focus else "", flush=True)
        b.close()
    json.dump(shots, open(out / "shots.json", "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
