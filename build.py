"""Puts list.json into index.html, and into list.js for brimside.com/about.

python3 build.py
"""
import json, re
from html import escape
from pathlib import Path

here = Path(__file__).parent
data = json.loads((here / "list.json").read_text())
ARROW = '<span class="arr" aria-hidden="true">↗</span>'


def link(x):
    live = f' id="{x["live"]}"' if "live" in x else ""
    return f'''    <li><a href="{escape(x["url"])}" target="_blank" rel="me noopener">
      <svg class="ic" viewBox="0 0 24 24" aria-hidden="true">{x["icon"]}</svg>
      <span class="t">{escape(x["name"])}</span><span class="d"{live}>{escape(x["handle"])}</span>{ARROW}</a></li>'''


def made(x):
    return f'''          <li><a href="{escape(x["url"])}" target="_blank" rel="noopener"><img class="logo" src="{escape(x["logo"])}" width="20" height="20" alt=""><span class="t n">{escape(x["name"])}{ARROW}</span></a></li>'''


page = (here / "index.html").read_text()
for name, rows in {
    "links": [link(x) for x in data["links"]],
    "made": [made(x) for x in data["made"] if not x.get("own_block")],
}.items():
    page, n = re.subn(
        rf"(<!-- {name}: from list.json -->\n).*?(<!-- /{name} -->)",
        lambda m: m[1] + "\n".join(rows) + "\n" + m[2], page, flags=re.S)
    assert n == 1, f"{name}: {n} places in index.html"
(here / "index.html").write_text(page)

# Brimside shows the projects that have a picture, and every link not marked "brimside": false
shared = {
    "links": [{k: x[k] for k in ("name", "handle", "url", "icon")} for x in data["links"] if x.get("brimside", True)],
    "made": [{k: x[k] for k in ("name", "line", "url", "logo", "picture")} for x in data["made"] if "picture" in x],
}
for x in shared["made"]:
    for file in (x["picture"], x["logo"]):
        assert (here / file).exists(), file
(here / "list.js").write_text("window.f0list = " + json.dumps(shared, ensure_ascii=False) + ";\n")
print(len(data["links"]), "links,", len(data["made"]), "projects,", len(shared["made"]), "on Brimside")
