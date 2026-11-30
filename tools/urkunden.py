"""Rendert beide Urkunden als PNG aus export.json – ohne Netz, mit lokalen Schriften.

Aufruf: python3 urkunden.py export.json ausgabeordner
"""
import asyncio, base64, json, os, sys, pathlib
from playwright.async_api import async_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
FONTS = ROOT / "tools" / "fonts"
CSS = "\n".join(
    f"@font-face{{font-family:'{fam}';font-weight:{w};src:url(https://fonts.local/{f}) format('woff2')}}"
    for fam, w, f in [("Fredoka", 500, "fredoka-latin-500-normal.woff2"), ("Fredoka", 600, "fredoka-latin-600-normal.woff2"),
                      ("Fredoka", 700, "fredoka-latin-700-normal.woff2"), ("Nunito Sans", 400, "nunito-sans-latin-400-normal.woff2"),
                      ("Nunito Sans", 600, "nunito-sans-latin-600-normal.woff2"), ("Nunito Sans", 800, "nunito-sans-latin-800-normal.woff2")])

def chrome():
    for p in ("/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser"):
        if os.path.exists(p): return p
    return None

async def main(src, out):
    d = json.load(open(src, encoding="utf-8"))
    seed = {"lauf-demo-setup": d["setup"]}
    for p in (0, 1):
        seed[f"lauf-demo-p{p}"] = {"days": d["runs"][p], "icon": d["icons"][p]}
    init = "".join(f"localStorage.setItem({json.dumps(k)}, {json.dumps(json.dumps(v))});" for k, v in seed.items())
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path=chrome()) if chrome() else await pw.chromium.launch()
        pg = await b.new_page()
        await pg.route("**/config.js", lambda r: r.fulfill(body="window.LAUF_CONFIG={firebase:null};", content_type="text/javascript"))
        await pg.route("https://fonts.googleapis.com/**", lambda r: r.fulfill(body=CSS, content_type="text/css"))
        await pg.route("https://fonts.local/**", lambda r: r.fulfill(path=str(FONTS / r.request.url.rsplit("/", 1)[1]), content_type="font/woff2"))
        await pg.route("https://fonts.gstatic.com/**", lambda r: r.abort())
        await pg.add_init_script(init + "const RD=Date;const T=new RD('2026-12-24T20:00:00+01:00').getTime();class FD extends RD{constructor(...a){if(a.length)super(...a);else super(T)}static now(){return T}};window.Date=FD;")
        await pg.goto((ROOT / "index.html").as_uri() + "#bericht")
        await pg.wait_for_timeout(2500)
        urls = await pg.evaluate("window.__laufCerts()")
        os.makedirs(out, exist_ok=True)
        for i, u in enumerate(urls):
            open(os.path.join(out, f"urkunde-{i}.png"), "wb").write(base64.b64decode(u.split(",", 1)[1]))
        await b.close()

if __name__ == "__main__":
    asyncio.run(main(sys.argv[1], sys.argv[2]))
