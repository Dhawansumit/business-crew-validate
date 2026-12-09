"""doc: Markdown -> a clean, branded HTML page and (if Chrome is installed) a PDF.
plan: compile the plan sections the skills wrote into one business plan.
demo: a small spec -> a clickable, self-contained demo page that shows the product idea working.
"""

import datetime as dt
import html
import json
import os
import re
import shutil
import subprocess

from . import common
from .profile import value as pv

CHROME_PATHS = ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
                "/Applications/Chromium.app/Contents/MacOS/Chromium",
                "C:/Program Files/Google/Chrome/Application/chrome.exe",
                "C:/Program Files (x86)/Google/Chrome/Application/chrome.exe"]
PLAN_ORDER = ["summary", "review", "market", "competitors", "buyers", "pricing", "offer", "numbers", "brand",
              "marketing", "ops", "launch", "market-size", "model", "team", "ask"]
INVESTOR_SECTIONS = {"market-size", "model", "team", "ask"}


def chrome():
    for n in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome"):
        if shutil.which(n):
            return shutil.which(n)
    return next((p for p in CHROME_PATHS if os.path.exists(p)), None)


def inline(s):
    s = html.escape(s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<!\*)\*(?!\s)(.+?)(?<!\s)\*(?!\*)", r"<em>\1</em>", s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r'<a href="\2">\1</a>', s)
    return s


def md_to_html(md):
    out, in_list, in_table, para = [], None, False, []

    def flush_para():
        if para:
            out.append("<p>" + inline(" ".join(para)) + "</p>")
            para.clear()

    lines = md.replace("\r", "").split("\n")
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        if line.startswith("|") and i + 1 < len(lines) and re.match(r"^\|?\s*:?-{2,}", lines[i + 1]):
            flush_para()
            head = [c.strip() for c in line.strip("|").split("|")]
            out.append("<table><thead><tr>" + "".join(f"<th>{inline(c)}</th>" for c in head) + "</tr></thead><tbody>")
            i += 2
            while i < len(lines) and lines[i].startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                out.append("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in cells) + "</tr>")
                i += 1
            out.append("</tbody></table>")
            continue
        m = re.match(r"^(#{1,4})\s+(.*)$", line)
        lm = re.match(r"^\s*(?:[-*]|\d+[.)])\s+(.*)$", line)
        if m:
            flush_para()
            if in_list:
                out.append(f"</{in_list}>")
                in_list = None
            lvl = len(m.group(1))
            out.append(f"<h{lvl}>{inline(m.group(2))}</h{lvl}>")
        elif lm:
            flush_para()
            kind = "ol" if re.match(r"^\s*\d", line) else "ul"
            if in_list != kind:
                if in_list:
                    out.append(f"</{in_list}>")
                out.append(f"<{kind}>")
                in_list = kind
            out.append(f"<li>{inline(lm.group(1))}</li>")
        elif not line.strip():
            flush_para()
            if in_list:
                out.append(f"</{in_list}>")
                in_list = None
        elif line.strip() in ("---", "***"):
            flush_para()
            out.append("<hr>")
        else:
            para.append(line.strip())
        i += 1
    flush_para()
    if in_list:
        out.append(f"</{in_list}>")
    return "\n".join(out)


def page(body, title, color, footer):
    return f"""<!doctype html><html><head><meta charset="utf-8"><title>{html.escape(title)}</title>
<style>
@page {{ size: A4; margin: 18mm 16mm; }}
body {{ font-family: -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif; color: #1d2230; line-height: 1.55;
       max-width: 760px; margin: 32px auto; padding: 0 20px; font-size: 14.5px; }}
h1 {{ font-size: 28px; margin: 0 0 6px; color: #11131a; border-bottom: 4px solid {color}; padding-bottom: 10px; }}
h2 {{ font-size: 19px; margin: 28px 0 8px; color: {color}; }}
h3 {{ font-size: 15.5px; margin: 20px 0 6px; }}
table {{ border-collapse: collapse; width: 100%; margin: 12px 0; font-size: 13.5px; }}
th {{ background: {color}; color: #fff; text-align: left; padding: 8px 10px; }}
td {{ border-bottom: 1px solid #e3e5ec; padding: 7px 10px; vertical-align: top; }}
code {{ background: #f3f4f8; padding: 1px 5px; border-radius: 4px; }}
.footer {{ margin-top: 40px; color: #7a8091; font-size: 12px; border-top: 1px solid #e3e5ec; padding-top: 10px; }}
</style></head><body>
{body}
<div class="footer">{html.escape(footer)}</div>
</body></html>"""


def render(md, out_base, title, notice=None):
    color = "#" + (pv("brand_color") or "#2f6fe4").lstrip("#")
    footer = " \u00b7 ".join(x for x in [pv("business_name") or "", dt.date.today().isoformat(), notice or ""] if x)
    html_path = out_base + ".html"
    with open(html_path, "w", encoding="utf-8") as fh:
        fh.write(page(md_to_html(md), title, color, footer))
    made = [html_path]
    c = chrome()
    if c:
        pdf = out_base + ".pdf"
        try:
            subprocess.run([c, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={os.path.abspath(pdf)}",
                            "file://" + os.path.abspath(html_path)], check=True, capture_output=True, timeout=120)
            made.append(pdf)
        except (subprocess.SubprocessError, OSError):
            pass
    return made


def cmd_doc(args):
    md = common.read_input(args.file)
    title = re.search(r"^#\s+(.+)$", md, re.M)
    title = title.group(1) if title else "Document"
    base = os.path.splitext(os.path.abspath(args.out or (args.file if args.file != "-" else "document")))[0]
    notice = {"contract": "Draft for discussion. Not legal advice: have a qualified lawyer review before signing.",
              "proposal": "Proposal valid for 30 days unless stated otherwise.", "plan": None, "case-study": None,
              "none": None}.get(args.kind or "none")
    made = render(md, base, title, notice)
    print("DOCUMENT  " + title)
    for m in made:
        print(f"  {m}")
    if len(made) == 1:
        print("  (open the .html and use Print > Save as PDF; Chrome was not found for automatic PDF)")
    return 0


def cmd_plan(args):
    folder = os.path.join(common.home(), "plan")
    if not os.path.isdir(folder):
        print(f"No plan sections yet. Skills save them in {folder}/<section>.md")
        return 1
    files = {os.path.splitext(f)[0]: os.path.join(folder, f) for f in os.listdir(folder) if f.endswith(".md")}
    order = [k for k in PLAN_ORDER if k in files] + sorted(k for k in files if k not in PLAN_ORDER)
    name = pv("business_name") or "Business plan"
    parts = [f"# {name}: business plan", ""]
    optional = {"marketing"} | INVESTOR_SECTIONS
    missing = [k for k in PLAN_ORDER if k not in files and k not in optional]
    if getattr(args, "list", False):
        print("PLAN SECTIONS")
        print("  written: " + (", ".join(order) if order else "none"))
        print("  missing: " + (", ".join(missing) if missing else "none") + "   (marketing is optional)")
        inv = [k for k in sorted(INVESTOR_SECTIONS) if k not in files]
        print("  for investors, also: " + (", ".join(inv) if inv else "all there"))
        return 0
    for k in order:
        with open(files[k], encoding="utf-8") as fh:
            text = fh.read().strip()
        text = re.sub(r"^#\s+", "## ", text, flags=re.M)
        parts += [text, ""]
    md = "\n".join(parts)
    out_md = os.path.join(common.home(), "business-plan.md")
    with open(out_md, "w", encoding="utf-8") as fh:
        fh.write(md)
    made = [out_md] + render(md, os.path.splitext(out_md)[0], f"{name}: business plan")
    print(f"PLAN  {len(order)} section(s): {', '.join(order)}")
    if missing:
        print(f"  not written yet: {', '.join(missing)}")
    for m in made:
        print(f"  {m}")
    return 0


DEMO_HTML = """<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>__TITLE__ (demo)</title><style>
:root { --c: __COLOR__; }
* { box-sizing: border-box; } body { margin: 0; font-family: -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif; background: #f5f6fa; color: #1d2230; }
.banner { background: #11131a; color: #fff; font-size: 13px; padding: 8px 16px; text-align: center; }
header { padding: 28px 20px 8px; max-width: 980px; margin: auto; }
h1 { margin: 0 0 6px; font-size: 26px; } .sub { color: #5c6275; margin: 0 0 18px; }
.bar { display: flex; gap: 14px; align-items: center; flex-wrap: wrap; max-width: 980px; margin: 0 auto 14px; padding: 0 20px; }
button { background: var(--c); color: #fff; border: 0; border-radius: 10px; padding: 12px 20px; font-size: 15px; font-weight: 700; cursor: pointer; }
button:disabled { opacity: .5; cursor: default; }
.metric { background: #fff; border-radius: 12px; padding: 10px 16px; box-shadow: 0 1px 3px #0001; }
.metric b { font-size: 22px; color: var(--c); display: block; }
.wrap { max-width: 940px; margin: 0 auto 40px; padding: 0 20px; overflow-x: auto; }
table { width: 100%; border-collapse: collapse; background: #fff; border-radius: 12px; overflow: hidden; box-shadow: 0 1px 3px #0001; }
th, td { padding: 11px 14px; text-align: left; border-bottom: 1px solid #eceef3; font-size: 14px; white-space: nowrap; }
th { background: #fafbfd; color: #5c6275; font-weight: 600; }
.pill { display: inline-block; padding: 3px 10px; border-radius: 999px; font-size: 12.5px; font-weight: 700; background: #eceef3; color: #5c6275; transition: all .3s; }
.pill.done { background: var(--c); color: #fff; }
</style></head><body>
<div class="banner">DEMO with sample data. Nothing here is real customer data, and the product is not live yet.</div>
<header><h1>__TITLE__</h1><p class="sub">__PROBLEM__</p></header>
<div class="bar"><button id="go">__BUTTON__</button>
<div class="metric"><b id="m">0</b>__METRIC__</div><div class="metric"><b id="d">0 / __N__</b>processed</div></div>
<div class="wrap"><table><thead><tr>__HEAD__<th>status</th></tr></thead><tbody id="rows"></tbody></table></div>
<script>
const spec = __SPEC__;
const rows = document.getElementById('rows');
spec.records.forEach((r, i) => {
  const tr = document.createElement('tr');
  tr.innerHTML = spec.columns.map(c => `<td>${r[c] ?? ''}</td>`).join('') + `<td><span class="pill" id="s${i}">${spec.steps[0]}</span></td>`;
  rows.appendChild(tr);
});
document.getElementById('go').onclick = async (e) => {
  e.target.disabled = true; let total = 0, done = 0;
  for (let i = 0; i < spec.records.length; i++) {
    const pill = document.getElementById('s' + i);
    for (let k = 1; k < spec.steps.length; k++) {
      await new Promise(r => setTimeout(r, spec.step_ms));
      pill.textContent = spec.steps[k];
      if (k === spec.steps.length - 1) pill.classList.add('done');
    }
    total += Number(spec.records[i][spec.metric_from] || spec.metric_each || 0); done++;
    document.getElementById('m').textContent = (spec.metric_prefix || '') + total.toLocaleString() + (spec.metric_suffix || '');
    document.getElementById('d').textContent = done + ' / ' + spec.records.length;
  }
};
</script></body></html>"""


def cmd_demo(args):
    spec = json.loads(common.read_input(args.file))
    for key in ("title", "records", "steps"):
        if key not in spec:
            print(f"The demo spec needs '{key}'. See the example in the biz-demo skill.")
            return 1
    spec.setdefault("columns", list(spec["records"][0].keys()) if spec["records"] else [])
    spec.setdefault("step_ms", 350)
    color = "#" + (spec.get("color") or pv("brand_color") or "#2f6fe4").lstrip("#")
    out = os.path.abspath(args.out or "demo.html")
    page_html = (DEMO_HTML.replace("__TITLE__", html.escape(spec["title"]))
                 .replace("__PROBLEM__", html.escape(spec.get("problem", "")))
                 .replace("__BUTTON__", html.escape(spec.get("button", "Run it")))
                 .replace("__METRIC__", html.escape(spec.get("metric", "saved")))
                 .replace("__N__", str(len(spec["records"])))
                 .replace("__HEAD__", "".join(f"<th>{html.escape(c)}</th>" for c in spec["columns"]))
                 .replace("__COLOR__", color)
                 .replace("__SPEC__", json.dumps(spec)))
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(page_html)
    print(f"DEMO  {len(spec['records'])} sample records, {len(spec['steps'])} steps -> {out}")
    print("  Open it in any browser. It says DEMO and sample data on every view, by design.")
    return 0
