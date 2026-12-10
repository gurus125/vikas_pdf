#!/usr/bin/env python3
"""Build the textbook PDFs: 4 volumes + complete edition.

usage: python3 build/build.py [--vol N] [--fast]
"""
import glob
import html
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "build"))

from references import REFS  # noqa: E402
import figs_abd, figs_pelvis, figs_small, diagrams  # noqa: E402

C = os.path.join(ROOT, "content")
OUT = os.path.join(ROOT, "output")
TMP = os.path.join(ROOT, "build", "_tmp")
os.makedirs(OUT, exist_ok=True)
os.makedirs(TMP, exist_ok=True)

BOOK = "COMPLETE ULTRASOUND DISEASES &amp; RADIOLOGY TERMINOLOGY – A TO Z"
BOOK_PLAIN = "Complete Ultrasound Diseases & Radiology Terminology – A to Z"
EDITION = "First edition · December 2026"


def load(p, default=None):
    fp = os.path.join(C, p)
    if not os.path.exists(fp):
        return default
    with open(fp, encoding="utf-8") as f:
        return json.load(f)


def esc(s):
    s = html.escape(str(s or ""), quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    return s


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


# ---------------------------------------------------------------- data
CHAPTERS = []
for fp in sorted(glob.glob(os.path.join(C, "diseases", "*.json"))):
    with open(fp, encoding="utf-8") as f:
        CHAPTERS.append(json.load(f))
CHAPTERS.sort(key=lambda c: c["chapter_no"])
DIS = {}
for ch in CHAPTERS:
    for sec in ch["sections"]:
        for d in sec["diseases"]:
            d["_chapter"] = ch["chapter_id"]
            DIS[d["id"]] = d

IMAGES = []
for fp in sorted(glob.glob(os.path.join(C, "images", "commons_*.json"))):
    with open(fp, encoding="utf-8") as f:
        try:
            IMAGES += json.load(f)
        except Exception:
            pass
IMAGES = [im for im in IMAGES if os.path.exists(os.path.join(ROOT, im.get("file", "")))]

FIGS = figs_abd.build() + figs_pelvis.build() + figs_small.build() + diagrams.build()
FIG_BY_KEY = {f["key"]: f for f in FIGS}


def rasterize_panels():
    """Pre-render speckle-filtered schematic panels to JPEG (keeps PDFs small)."""
    import hashlib
    pdir = os.path.join(TMP, "panels")
    os.makedirs(pdir, exist_ok=True)
    jobs = []
    for f in FIGS:
        new = []
        for p in f["panels"]:
            if "feTurbulence" not in p:
                new.append(p)
                continue
            h = hashlib.md5(p.encode()).hexdigest()[:16]
            jpg = os.path.join(pdir, h + ".jpg")
            if not os.path.exists(jpg):
                sp = os.path.join(pdir, h + ".svg")
                open(sp, "w", encoding="utf-8").write(p)
                jobs.append({"svg": sp, "out": jpg})
            new.append(f'<img class="sono-img" src="file://{jpg}"/>')
        f["panels"] = new
    if jobs:
        jp = os.path.join(pdir, "jobs.json")
        json.dump(jobs, open(jp, "w"))
        subprocess.run(["node", os.path.join(ROOT, "build", "rasterize.js"), jp], check=True)


rasterize_panels()

PREFIX_CH = {"liv": "liver", "gb": "gallbladder", "bil": "gallbladder", "pan": "pancreas", "spl": "spleen", "adr": "spleen",
             "rp": "spleen", "kid": "kidney", "uri": "kidney", "gi": "gi", "per": "gi", "aw": "gi", "mal": "male",
             "gyn": "gynae", "ob": "obstetrics", "vas": "vascular", "thy": "neck", "neck": "neck", "br": "breast",
             "msk": "msk", "ch": "chest"}

# attach figures and images to diseases or chapter ends
ATT_D = {}      # disease id -> list of ("fig", key) / ("img", im)
ATT_CH_END = {}  # chapter id -> list
ATT_CH_NORMAL = {}  # chapter id -> list of normal images
for f in FIGS:
    if f["chapter"] == "basics":
        continue
    target = next((a for a in f["attach"] if a in DIS), None)
    if target:
        ATT_D.setdefault(target, []).append(("fig", f["key"]))
    elif f["key"].startswith("dg-"):
        ATT_CH_NORMAL.setdefault(f["chapter"], []).insert(0, ("fig", f["key"]))
    else:
        ATT_CH_END.setdefault(f["chapter"], []).append(("fig", f["key"]))
for im in IMAGES:
    tid = im["target_id"]
    if tid in DIS:
        ATT_D.setdefault(tid, []).append(("img", im))
    else:
        ch = PREFIX_CH.get(tid.split("-")[0])
        if im.get("kind") == "normal" or tid.endswith("-normal") or "normal" in tid:
            ATT_CH_NORMAL.setdefault(ch, []).append(("img", im))
        elif ch:
            ATT_CH_END.setdefault(ch, []).append(("img", im))


# ---------------------------------------------------------------- html helpers
class Doc:
    def __init__(self, vol):
        self.vol = vol
        self.parts = []
        self.toc = []  # (level, text, id)
        self.fig_no = {}
        self.used_images = []
        self.refs_used = set()

    def h(self, level, text, hid, cls="", extra=""):
        if level <= 3:
            self.toc.append((level, text, hid))
        self.parts.append(f'<h{level} id="{hid}" class="{cls}">{esc(text)}</h{level}>{extra}')

    def add(self, s):
        self.parts.append(s)


ROLE_CLS = {"Diagnostic": "diagnostic", "Suggestive": "suggestive", "Supportive": "supportive", "Screening": "screening"}


def role_badge(role):
    r = (role or "").split()[0].strip(" ,;/") if role else ""
    cls = ROLE_CLS.get(r, "supportive")
    return f'<span class="role role-{cls}">USG: {esc(role)}</span>'


def fig_html(doc, key, chap_label):
    f = FIG_BY_KEY[key]
    n = doc.fig_no.setdefault(chap_label, 0) + 1
    doc.fig_no[chap_label] = n
    kind = "diagram" if key.startswith("dg-") and key != "dg-artefacts" else "schem"
    pill = ('<span class="pill pill-diag">Labelled diagram (drawn)</span>' if kind == "diagram"
            else '<span class="pill pill-schem">Schematic illustration (drawn) – not a real scan</span>')
    cols = f["cols"]
    panels = "".join(f'<div class="panel">{p}</div>' for p in f["panels"])
    cls = "fig-diagram" if kind == "diagram" else "fig-schem"
    return (f'<figure class="fig {cls} cols{cols}"><div class="panels">{panels}</div>'
            f'<figcaption><b>Fig. {chap_label}.{n} – {esc(f["title"])}.</b> {pill} {esc(f["caption"])}</figcaption></figure>')


def img_html(doc, im, chap_label):
    n = doc.fig_no.setdefault(chap_label, 0) + 1
    doc.fig_no[chap_label] = n
    doc.used_images.append(im)
    src = "file://" + os.path.join(ROOT, im["file"])
    meta = " · ".join(x for x in [im.get("modality", ""), im.get("view", "") if im.get("view") not in ("", "unknown") else ""] if x)
    credit = (f'Image: {esc(im.get("author", "unknown"))}, <i>{esc(im.get("commons_title", ""))}</i>, Wikimedia Commons, '
              f'licence {esc(im.get("license", ""))}. ' + ("Cropped to the ultrasound panel and resized." if "crop" in (im.get("caption", "") + im.get("note", "")).lower() else "Resized only."))
    return (f'<figure class="fig fig-real"><img src="{src}"/><figcaption><b>Fig. {chap_label}.{n}</b> '
            f'<span class="pill pill-real">Real ultrasound image</span> {esc(im.get("caption", ""))}'
            f'{" <i>(" + esc(meta) + ")</i>" if meta else ""}<br/><span class="credit">{credit}</span></figcaption></figure>')


def attachments(doc, items, chap_label):
    out = []
    for kind, x in items:
        out.append(fig_html(doc, x, chap_label) if kind == "fig" else img_html(doc, x, chap_label))
    return "".join(out)


def ul(items):
    return "<ul>" + "".join(f"<li>{esc(i)}</li>" for i in items) + "</ul>"


def disease_html(doc, d, num, chap_label):
    hid = "d-" + d["id"]
    title = f"{num} {d['name']}"
    doc.toc.append((3, title, hid))
    for r in d.get("refs", []):
        doc.refs_used.add(r)
    tags = "".join(f'<span class="tag">{esc(t)}</span>' for t in d.get("tags", []))
    rows = []

    def row(no, label, content, cls=""):
        if content:
            badge = f'<span class="no">{no}</span>' if no else ""
            rows.append(f'<tr class="{cls}"><th>{badge}{label}</th><td>{content}</td></tr>')
    row("2", "Medical terminology / alternative names", esc(d.get("alt_names")))
    row("3", "Organ involved", esc(d.get("organ")))
    row("4", "Normal USG appearance", esc(d.get("normal")))
    row("5", "Abnormal USG appearance <small>(B-mode)</small>", esc(d.get("abnormal")))
    if d.get("doppler") and d["doppler"].strip().lower() not in ("", "not routinely required", "not routinely required."):
        row("5a", "Colour / spectral Doppler", esc(d.get("doppler")))
    if d.get("advanced"):
        row("5b", "Elastography / CEUS / advanced", esc(d.get("advanced")))
    if d.get("grading"):
        row("", "Grading / classification", esc(d.get("grading")))
    row("6", "Characteristic sonographic signs", ul(d.get("signs", [])))
    rep = f'<div class="report">“{esc(d.get("report"))}”</div>'
    if d.get("impression"):
        rep += f'<div class="impr"><b>Impression:</b> {esc(d["impression"])}</div>'
    row("7", "Typical USG report wording", rep)
    row("8", "Differential diagnoses", esc("; ".join(d.get("ddx", []))))
    row("9", "Role of ultrasound", f'{role_badge(d.get("usg_role"))} {esc(d.get("usg_role_note"))}')
    row("10", "Limitations of USG", esc(d.get("limitations")))
    row("11", "Additional investigations", esc(d.get("next_investigations")))
    row("", "सरल हिंदी में", f'<span class="hi">{esc(d.get("hindi_explanation"))}</span>', "hirow")
    row("", "Exam / clinical pearl", esc(d.get("pearl")), "pearl")
    refs = ", ".join(sorted(set(d.get("refs", []))))
    row("", "References", f'<span class="refkeys">{esc(refs)}</span>')
    att = attachments(doc, ATT_D.get(d["id"], []), chap_label)
    doc.add(f'<section class="disease"><table class="dt"><thead><tr><th colspan="2" class="dhead"><h3 id="{hid}">{esc(title)}</h3>'
            f'<div class="dmeta"><span class="hiname">{esc(d.get("hindi_name"))}</span>{tags}{role_badge(d.get("usg_role"))}</div></th></tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></section>{att}')


def chapter_html(doc, ch):
    no = ch["chapter_no"]
    hid = f"ch-{ch['chapter_id']}"
    doc.add('<div class="chapter-start"></div>')
    doc.h(1, f"Chapter {no}. {ch['chapter_title']}", hid, "chap",
          f'<div class="chap-hi">{esc(ch.get("chapter_hindi"))}</div>')
    doc.add(f'<div class="intro"><p>{esc(ch.get("intro"))}</p></div>')
    if ch.get("intro_hindi"):
        doc.add(f'<div class="hindi-box"><b>सरल हिंदी:</b> {esc(ch["intro_hindi"])}</div>')
    if ch.get("technique_points"):
        doc.add(f'<div class="tech"><b>Scanning technique – key points</b>{ul(ch["technique_points"])}</div>')
    normals = ATT_CH_NORMAL.get(ch["chapter_id"], [])
    if normals:
        doc.add(f'<h4 class="sub">Normal anatomy and normal appearance</h4>{attachments(doc, normals, str(no))}')
    # conditions list
    k = 0
    for s_i, sec in enumerate(ch["sections"], 1):
        doc.h(2, f"{no}.{s_i} {sec['title']}", f"{hid}-s{s_i}", "sec")
        for d in sec["diseases"]:
            k += 1
            disease_html(doc, d, f"{no}.{k}", str(no))
    end = ATT_CH_END.get(ch["chapter_id"], [])
    if end:
        doc.h(2, f"{no}.{len(ch['sections']) + 1} Additional illustrations", f"{hid}-extra", "sec")
        doc.add(attachments(doc, end, str(no)))


# ---------------------------------------------------------------- volume 1 parts
def part_basics(doc):
    doc.add('<div class="chapter-start"></div>')
    doc.h(1, "Part A. Ultrasound Fundamentals for the Clinician", "part-a", "chap",
          '<div class="chap-hi">अल्ट्रासाउंड की मूल बातें</div>')
    src = open(os.path.join(C, "basics.html"), encoding="utf-8").read()

    def repl_h2(m):
        doc.toc.append((2, html.unescape(re.sub("<.*?>", "", m.group(2))), m.group(1)))
        return m.group(0)
    re.sub(r'<h2 id="([^"]+)">(.*?)</h2>', repl_h2, src)
    src = re.sub(r"\{\{FIG:([\w-]+)\}\}", lambda m: fig_html(doc, m.group(1), "A"), src)
    doc.add(src)


def part_terms(doc):
    data = load("terminology.json")
    if not data:
        return
    doc.add('<div class="chapter-start"></div>')
    doc.h(1, "Part B. Ultrasound Terminology Dictionary", "part-b", "chap", '<div class="chap-hi">अल्ट्रासाउंड शब्दावली – अर्थ, हिंदी और रिपोर्ट में प्रयोग</div>')
    doc.add('<p class="lead">Each term gives: (1) medical definition, (2) meaning in simple Hindi, (3) appearance on ultrasound, (4) diseases that commonly show it, and (5) an example of how it is written in a USG report.</p>')
    n = 0
    for gi, g in enumerate(data["groups"], 1):
        doc.h(2, f"B.{gi} {g['title']}", f"b-{gi}", "sec")
        for t in g["terms"]:
            n += 1
            rows = [("1", "Definition", esc(t.get("definition"))), ("2", "Hindi", f'<span class="hi">{esc(t.get("hindi"))}</span>'),
                    ("3", "Appearance on USG", esc(t.get("appearance"))), ("4", "Seen in", esc("; ".join(t.get("diseases", [])))),
                    ("5", "In a report", f'<span class="report-inline">“{esc(t.get("report_example"))}”</span>' if t.get("report_example") else "")]
            if t.get("note"):
                rows.append(("", "Note", esc(t["note"])))
            body = "".join(f'<tr><th>{"<span class=no>" + a + "</span>" if a else ""}{b}</th><td>{c}</td></tr>' for a, b, c in rows if c)
            doc.add(f'<div class="term"><h4 id="t-{slug(t["term"])}-{n}">{esc(t["term"])}</h4><table class="tt">{body}</table></div>')


def part_signs(doc):
    data = load("signs.json")
    if not data:
        return
    doc.add('<div class="chapter-start"></div>')
    doc.h(1, "Part C. Important Radiological Signs in Ultrasound", "part-c", "chap", '<div class="chap-hi">अल्ट्रासाउंड के महत्वपूर्ण रेडियोलॉजिकल संकेत</div>')
    doc.add('<p class="lead">Each sign states the modality in which it is described. Several famous sign names are shared by CT, MRI, X-ray or barium studies with a different meaning – these are compared at the end of this part.</p>')
    doc.h(2, "C.1 Ultrasound signs (A–Z)", "c-1", "sec")
    for s in sorted(data["signs"], key=lambda x: x["name"].lower()):
        rows = [("Modality", f'<b>{esc(s.get("modality"))}</b>'), ("Appearance", esc(s.get("appearance"))), ("Why it occurs", esc(s.get("mechanism"))),
                ("Associated conditions", esc("; ".join(s.get("diseases", [])))), ("Significance", esc(s.get("significance"))),
                ("सरल हिंदी", f'<span class="hi">{esc(s.get("hindi"))}</span>'), ("Do not confuse with", esc(s.get("not_to_confuse")))]
        body = "".join(f"<tr><th>{a}</th><td>{b}</td></tr>" for a, b in rows if b)
        doc.add(f'<div class="term sign"><h4 id="s-{slug(s["name"])}">{esc(s["name"])} <span class="cat">{esc(s.get("category"))}</span></h4><table class="tt">{body}</table></div>')
    if data.get("cross_modality"):
        doc.h(2, "C.2 Same name, different modality – signs compared", "c-2", "sec")
        rows = "".join(f'<tr><td><b>{esc(c["name"])}</b></td><td>{esc(c.get("us"))}</td><td>{esc(c.get("ct_mri"))}</td><td>{esc(c.get("xray"))}</td><td>{esc(c.get("note"))}</td></tr>'
                       for c in data["cross_modality"])
        doc.add(f'<table class="grid small"><thead><tr><th>Sign</th><th>Ultrasound</th><th>CT / MRI</th><th>X-ray / barium / fluoroscopy</th><th>Key distinction</th></tr></thead><tbody>{rows}</tbody></table>')


def part_measure(doc):
    data = load("measurements.json")
    if not data:
        return
    doc.add('<div class="chapter-start"></div>')
    doc.h(1, "Part D. Normal Adult Ultrasound Measurements", "part-d", "chap", '<div class="chap-hi">सामान्य अल्ट्रासाउंड माप (वयस्क)</div>')
    doc.add('<p class="lead">Reference values differ between textbooks, populations and machines. Values marked "commonly quoted" are widely used working limits, not absolute cut-offs. Always interpret a measurement with the clinical picture and, where available, with previous scans.</p>')
    if data.get("factors_general"):
        doc.add(f'<div class="tech"><b>Factors that change measurements</b>{ul(data["factors_general"])}</div>')
    for i, t in enumerate(data["tables"], 1):
        doc.h(2, f"D.{i} {t['title']}", f"d-{i}", "sec")
        rows = "".join(f'<tr><td><b>{esc(r.get("parameter"))}</b></td><td class="val">{esc(r.get("normal"))}</td><td>{esc(r.get("how_measured"))}</td><td>{esc(r.get("factors"))}</td></tr>'
                       for r in t["rows"])
        doc.add(f'<table class="grid small meas"><thead><tr><th>Parameter</th><th>Normal value</th><th>How measured</th><th>Factors affecting</th></tr></thead><tbody>{rows}</tbody></table>')
        for r in t["rows"]:
            for k in r.get("refs", []):
                doc.refs_used.add(k)


def part_sentences(doc):
    data = load("sentences.json")
    if not data:
        return
    doc.add('<div class="chapter-start"></div>')
    doc.h(1, "Part E. Commonly Used USG Report Sentences – with Hindi Explanation", "part-e", "chap", '<div class="chap-hi">रिपोर्ट में लिखे जाने वाले सामान्य वाक्य और उनका सरल हिंदी अर्थ</div>')
    n = 0
    for i, g in enumerate(data["groups"], 1):
        doc.h(2, f"E.{i} {g['title']}", f"e-{i}", "sec")
        rows = []
        for it in g["items"]:
            n += 1
            rows.append(f'<tr><td class="num">{n}</td><td><b>{esc(it.get("en"))}</b><div class="meaning">{esc(it.get("meaning"))}</div></td><td class="hi">{esc(it.get("hindi"))}</td></tr>')
        doc.add(f'<table class="grid sent"><thead><tr><th>#</th><th>Report sentence &amp; meaning</th><th>सरल हिंदी</th></tr></thead><tbody>{"".join(rows)}</tbody></table>')


# ---------------------------------------------------------------- volume 4
ABBR = load("abbreviations.json", [])


def glossary_entries():
    defs = load("glossary_defs.json", {}) or {}
    E = []
    for d in DIS.values():
        g = defs.get(d["id"], {})
        E.append({"term": d["name"], "full": g.get("full_form", ""), "also": d.get("alt_names", ""),
                  "def": g.get("definition", ""), "hi": d.get("hindi_name", ""), "organ": d.get("organ", ""),
                  "sig": g.get("significance") or f'USG {d.get("usg_role", "").lower()}: {d.get("usg_role_note", "")}',
                  "link": "d-" + d["id"]})
    terms = load("terminology.json", {"groups": []})
    seen = {e["term"].lower() for e in E}
    for gr in terms["groups"]:
        for t in gr["terms"]:
            if t["term"].lower() in seen:
                continue
            seen.add(t["term"].lower())
            E.append({"term": t["term"], "full": "", "also": "", "def": t.get("definition", ""), "hi": t.get("hindi", ""),
                      "organ": "USG term – " + gr["title"], "sig": t.get("note") or ("Seen in: " + ", ".join(t.get("diseases", [])[:4])), "link": ""})
    signs = load("signs.json", {"signs": []})
    for s in signs["signs"]:
        if s["name"].lower() in seen:
            continue
        seen.add(s["name"].lower())
        E.append({"term": s["name"], "full": "", "also": "", "def": s.get("appearance", ""), "hi": s.get("hindi", ""),
                  "organ": "Sign – " + s.get("modality", ""), "sig": s.get("significance", ""), "link": ""})
    for a in ABBR:
        if a["abbr"].lower() in seen:
            continue
        E.append({"term": a["abbr"], "full": a.get("full", ""), "also": "", "def": a.get("definition", ""), "hi": a.get("hindi", ""),
                  "organ": a.get("organ", ""), "sig": a.get("significance", ""), "link": ""})
    E.sort(key=lambda e: re.sub(r"[^a-z0-9]", "", e["term"].lower()))
    return E


def part_master(doc):
    doc.add('<div class="chapter-start"></div>')
    doc.h(1, "Part F. Rapid Revision – Master Table of All Conditions", "part-f", "chap", '<div class="chap-hi">सभी बीमारियों की त्वरित पुनरावृत्ति तालिका</div>')
    doc.add('<p class="lead">Every condition in Volumes 2 and 3 with its organ, the role of ultrasound, the single most useful sonographic clue and the usual next test. Use it for last-minute revision; the full tables are in the organ chapters.</p>')
    for ch in CHAPTERS:
        doc.h(2, f"F.{ch['chapter_no']} {ch['chapter_title']}", f"f-{ch['chapter_id']}", "sec")
        rows, k = [], 0
        for sec in ch["sections"]:
            for d in sec["diseases"]:
                k += 1
                nxt = d.get("next_investigations", "")
                nxt = re.split(r"(?<=[.;])\s", nxt)[0]
                rows.append(f'<tr><td class="num">{ch["chapter_no"]}.{k}</td><td><b>{esc(d["name"])}</b><div class="hi small">{esc(d.get("hindi_name"))}</div></td>'
                            f'<td>{role_badge(d.get("usg_role"))}</td><td>{esc((d.get("signs") or [""])[0])}</td><td>{esc(nxt)}</td></tr>')
        doc.add(f'<table class="grid small master"><thead><tr><th>#</th><th>Condition</th><th>USG role</th><th>Key USG clue</th><th>Usual next test</th></tr></thead><tbody>{"".join(rows)}</tbody></table>')


def part_glossary(doc):
    doc.add('<div class="chapter-start"></div>')
    doc.h(1, "Part G. A–Z Medical Glossary of Ultrasound Diseases and Terms", "part-g", "chap", '<div class="chap-hi">अ से ज्ञ नहीं – A से Z: रोग और शब्दों की वर्णानुक्रमिक शब्दावली</div>')
    doc.add('<p class="lead">For each entry: full form (where applicable), English definition, Hindi meaning, organ involved and clinical significance. Disease entries link to their full table.</p>')
    E = glossary_entries()
    cur = None
    buf = []

    def flush():
        if buf:
            doc.add('<div class="gloss">' + "".join(buf) + "</div>")
            buf.clear()
    for e in E:
        L = e["term"][0].upper()
        if not L.isalpha():
            L = "#"
        if L != cur:
            flush()
            cur = L
            doc.h(2, f"{L}", f"g-{L if L != '#' else 'num'}", "sec letter")
        name = esc(e["term"])
        if e["link"]:
            name = f'<a href="#{e["link"]}">{name}</a>'
        parts = [f'<div class="gterm">{name}</div>']
        if e["full"]:
            parts.append(f'<div><span class="gl">Full form:</span> {esc(e["full"])}</div>')
        elif e["also"]:
            parts.append(f'<div><span class="gl">Also:</span> {esc(e["also"][:160])}{"…" if len(e["also"]) > 160 else ""}</div>')
        if e["def"]:
            parts.append(f'<div><span class="gl">Definition:</span> {esc(e["def"])}</div>')
        if e["hi"]:
            parts.append(f'<div class="hi"><span class="gl">हिंदी:</span> {esc(e["hi"])}</div>')
        if e["organ"]:
            parts.append(f'<div><span class="gl">Organ:</span> {esc(e["organ"])}</div>')
        if e["sig"]:
            parts.append(f'<div><span class="gl">Significance:</span> {esc(e["sig"])}</div>')
        buf.append('<div class="gentry">' + "".join(parts) + "</div>")
    flush()


def part_refs(doc, label, all_refs=False):
    doc.add('<div class="chapter-start"></div>')
    doc.h(1, f"{label}. References and Further Reading", f"refs-{doc.vol}", "chap")
    keys = sorted(REFS) if all_refs else sorted(k for k in doc.refs_used if k in REFS) or sorted(REFS)
    doc.add('<p class="lead">Content was prepared from standard radiology and sonography textbooks, international consensus guidelines and reliable open educational resources. The reference keys shown in each disease table refer to this list. Guidelines are updated periodically – always check the current version.</p>')
    doc.add('<ol class="refs">' + "".join(f'<li><b>{k}</b> – {esc(REFS[k])}</li>' for k in keys) + "</ol>")
    if doc.used_images:
        doc.h(2, f"{label}.1 Image credits (real ultrasound images)", f"credits-{doc.vol}", "sec")
        doc.add('<p>Real ultrasound images are reproduced from Wikimedia Commons under the licences stated (CC BY / CC BY-SA / CC0 / public domain). They were resized (and in one case cropped, as stated in its credit). Licence texts: creativecommons.org/licenses.</p>')
        rows = "".join(f'<tr><td>{esc(im.get("commons_title"))}</td><td>{esc(im.get("author"))}</td><td>{esc(im.get("license"))}</td><td class="url">{esc(im.get("source_url"))}</td></tr>'
                       for im in doc.used_images)
        doc.add(f'<table class="grid small"><thead><tr><th>File</th><th>Author</th><th>Licence</th><th>Source</th></tr></thead><tbody>{rows}</tbody></table>')


# ---------------------------------------------------------------- volumes
VOLS = {
    1: ("Volume 1", "Foundations, Terminology, Signs, Measurements & Reporting Language"),
    2: ("Volume 2", "Abdomen – Liver, Biliary, Pancreas, Spleen, Retroperitoneum, Urinary Tract, Bowel & Peritoneum"),
    3: ("Volume 3", "Pelvis, Obstetrics, Small Parts, Vascular Doppler, Chest & Musculoskeletal"),
    4: ("Volume 4", "A–Z Glossary & Rapid Revision"),
}


def front(doc):
    v, sub = VOLS[doc.vol]
    nd = len(DIS)
    doc.add(f'''<div class="cover">
<div class="cover-top">MEDICAL ULTRASOUND · TEXTBOOK SERIES</div>
<div class="cover-title">{BOOK}</div>
<div class="cover-hi">अल्ट्रासाउंड रोग एवं रेडियोलॉजी शब्दावली – सम्पूर्ण A से Z</div>
<div class="cover-vol">{v}</div>
<div class="cover-sub">{esc(sub)}</div>
<div class="cover-icons">{"".join('<span>' + x + '</span>' for x in ["B-mode", "Colour Doppler", "Spectral Doppler", "Elastography", "CEUS"])}</div>
<div class="cover-aud">For MBBS · BAMS · Radiology residents · Sonology trainees · Clinical practice<br/>Simple English with Hindi (हिंदी) explanations · {nd} conditions · organ-wise</div>
<div class="cover-foot">{EDITION}<br/>Series: Vol 1 Foundations · Vol 2 Abdomen · Vol 3 Pelvis, Obstetrics &amp; Small Parts · Vol 4 Glossary &amp; Revision</div>
</div>''')
    doc.add('''<div class="frontpage"><div class="fp-title">About this book</div>
<p>This series is an organ-wise encyclopedia of conditions that ultrasound can identify, suspect or help evaluate, with the vocabulary used in USG reports. It is written for students learning to interpret ultrasound reports and to correlate them clinically – it is not a substitute for supervised hands-on training, for the full textbooks cited, or for clinical judgement.</p>
<p><b>Honesty about ultrasound.</b> Each condition carries a badge stating whether ultrasound is <span class="role role-diagnostic">Diagnostic</span>, <span class="role role-suggestive">Suggestive</span>, <span class="role role-supportive">Supportive</span> or used for <span class="role role-screening">Screening</span>. Many conditions can only be suggested by ultrasound and need CT, MRI, laboratory tests or histology for confirmation.</p>
<p><b>Illustrations.</b> <span class="pill pill-schem">Schematic illustration (drawn) – not a real scan</span> panels are teaching drawings made for this book to show where to look. <span class="pill pill-real">Real ultrasound image</span> figures are authentic patient images from Wikimedia Commons with full licence attribution. No drawn or computer-generated picture is presented as a real scan.</p>
<p><b>Numbers.</b> Normal values and cut-offs are those commonly quoted in standard references (see the reference list); sources differ, machines differ and guidelines change. Verify against current local protocols before clinical use.</p>
<p><b>Law (India).</b> Under the PCPNDT Act, 1994, determination or disclosure of fetal sex is prohibited.</p>
<p class="small">Disclaimer: for education only. The authors/compilers accept no liability for clinical decisions based on this material.</p></div>''')
    doc.add('<div class="toc-page"><div class="fp-title">Contents</div>{{TOC}}</div>')


def build_vol(vol):
    doc = Doc(vol)
    front(doc)
    if vol == 1:
        part_basics(doc)
        part_terms(doc)
        part_signs(doc)
        part_measure(doc)
        part_sentences(doc)
        part_refs(doc, "Part R")
    elif vol in (2, 3):
        for ch in CHAPTERS:
            if (vol == 2 and ch["chapter_no"] <= 6) or (vol == 3 and ch["chapter_no"] >= 7):
                chapter_html(doc, ch)
        part_refs(doc, "Part R")
    else:
        part_master(doc)
        part_glossary(doc)
        part_refs(doc, "Part R", all_refs=True)
    return doc


def toc_html(doc, pages=None):
    out = []
    for i, (lvl, text, hid) in enumerate(doc.toc):
        p = pages.get(i, "") if pages else ""
        out.append(f'<div class="toc toc{lvl}"><a href="#{hid}"><span class="tt">{esc(text)}</span><span class="dots"></span><span class="pg">{p}</span></a></div>')
    return "".join(out)


def page_html(doc, toc):
    css = open(os.path.join(ROOT, "build", "style.css"), encoding="utf-8").read()
    body = "".join(doc.parts).replace("{{TOC}}", toc)
    return f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{BOOK_PLAIN} – Vol {doc.vol}</title><style>{css}</style></head><body>{body}</body></html>'


def render(html_path, pdf_path, vol):
    footer = VOLS[vol][0]
    subprocess.run(["node", os.path.join(ROOT, "build", "render.js"), html_path, pdf_path, footer], check=True)


def outline_pages(pdf_path):
    from pypdf import PdfReader
    r = PdfReader(pdf_path)
    flat = []

    def walk(items):
        for it in items:
            if isinstance(it, list):
                walk(it)
            else:
                try:
                    flat.append((re.sub(r"\s+", "", it.title), r.get_destination_page_number(it) + 1))
                except Exception:
                    pass
    walk(r.outline)
    return flat, len(r.pages)


def norm(s):
    return re.sub(r"\s+", "", html.unescape(s))


def main():
    vols = [int(a) for a in sys.argv[1:] if a.isdigit()] or [1, 2, 3, 4]
    for vol in vols:
        doc = build_vol(vol)
        hp = os.path.join(TMP, f"vol{vol}.html")
        pdf = os.path.join(OUT, f"USG_A-Z_Vol{vol}.pdf")
        open(hp, "w", encoding="utf-8").write(page_html(doc, toc_html(doc)))
        render(hp, pdf, vol)
        flat, n1 = outline_pages(pdf)
        pages, j = {}, 0
        for i, (lvl, text, hid) in enumerate(doc.toc):
            t = norm(text)
            k = j
            while k < len(flat) and not flat[k][0].startswith(t):
                k += 1
            if k < len(flat):
                pages[i] = flat[k][1]
                j = k + 1
        open(hp, "w", encoding="utf-8").write(page_html(doc, toc_html(doc, pages)))
        render(hp, pdf, vol)
        _, n2 = outline_pages(pdf)
        print(f"Vol {vol}: {n2} pages (pass1 {n1}); toc matched {len(pages)}/{len(doc.toc)}; images {len(doc.used_images)}")
    if set(vols) == {1, 2, 3, 4}:
        from pypdf import PdfWriter
        w = PdfWriter()
        for vol in (1, 2, 3, 4):
            w.append(os.path.join(OUT, f"USG_A-Z_Vol{vol}.pdf"), outline_item=f"{VOLS[vol][0]} – {VOLS[vol][1]}")
        w.add_metadata({"/Title": BOOK_PLAIN + " – Complete Edition"})
        w.write(os.path.join(OUT, "USG_A-Z_Complete_Edition.pdf"))
        print("complete edition written")


if __name__ == "__main__":
    main()
