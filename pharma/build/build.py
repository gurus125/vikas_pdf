#!/usr/bin/env python3
"""Build the Pharmacology A-Z PDF (organ-wise + disease-wise drug tables).

usage: python3 pharma/build/build.py
Needs: Python 3 + pypdf, Node + Playwright/Chromium, poppler (pdftotext), Noto fonts.
"""
import glob
import html
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
C = os.path.join(ROOT, "content")
OUT = os.path.join(ROOT, "output")
TMP = os.path.join(HERE, "_tmp")
os.makedirs(OUT, exist_ok=True)
os.makedirs(TMP, exist_ok=True)

TITLE = "Pharmacology A to Z for MBBS"
SUB = "Organ-wise &amp; Disease-wise Drug Tables with Generic Names and Indian Brands"
PDF_NAME = "Pharmacology_A-Z_Organ_and_Disease_wise.pdf"

PARTS = {
    "A": ("Part A", "Organ systems", "अंग-तंत्र के अनुसार दवाएँ"),
    "B": ("Part B", "Infections by organism: bacterial, viral, fungal, parasitic", "जीवाणु, वायरस, फंगस और परजीवी रोग"),
    "C": ("Part C", "Disease-wise quick index", "रोग के अनुसार त्वरित सूची"),
}


def esc(s):
    s = html.escape(str(s or ""), quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = s.replace("-&gt;", "→")
    return s


def load_chapters():
    chs = []
    for fp in sorted(glob.glob(os.path.join(C, "*.json"))):
        with open(fp, encoding="utf-8") as f:
            try:
                chs.append(json.load(f))
            except json.JSONDecodeError as e:
                sys.exit(f"Invalid JSON in {fp}: {e}")
    chs.sort(key=lambda c: c["chapter_no"])
    return chs


MAIN_COLS = [("Generic name", "c-gen"), ("Brand names (India)", "c-brand"), ("Dose", "c-dose"),
             ("Indications", "c-ind"), ("Contraindications", "c-ci"), ("Mechanism of Action", "c-moa")]
SAFE_COLS = [("Generic name", "s-gen"), ("Adverse effects", "s-ae"),
             ("Pregnancy / Lactation", "s-preg"), ("Exam point", "s-exam")]


def drug_table(drugs, start_no):
    h = ['<table class="main"><colgroup>' + "".join(f'<col class="{c}">' for _, c in MAIN_COLS) + "</colgroup>"]
    h.append("<thead><tr>" + "".join(f"<th>{t}</th>" for t, _ in MAIN_COLS) + "</tr></thead><tbody>")
    n = start_no
    for d in drugs:
        cf = f' <span class="cf">({esc(d.get("class_form"))})</span>' if d.get("class_form") else ""
        h.append(
            "<tr>"
            f'<td><b>{n}. {esc(d.get("generic"))}</b>{cf}</td>'
            f'<td class="brand">{esc(d.get("brands"))}</td>'
            f'<td>{esc(d.get("dose"))}</td><td>{esc(d.get("indications"))}</td>'
            f'<td>{esc(d.get("contraindications"))}</td><td>{esc(d.get("moa"))}</td></tr>'
        )
        n += 1
    h.append("</tbody></table>")
    # safety box
    h.append('<div class="sbox-title">Extra safety box</div><table class="safe"><colgroup>'
             + "".join(f'<col class="{c}">' for _, c in SAFE_COLS) + "</colgroup>")
    h.append("<thead><tr>" + "".join(f"<th>{t}</th>" for t, _ in SAFE_COLS) + "</tr></thead><tbody>")
    for d in drugs:
        h.append(f'<tr><td>{esc(d.get("generic"))}</td><td>{esc(d.get("adverse"))}</td>'
                 f'<td>{esc(d.get("pregnancy"))}</td><td>{esc(d.get("exam"))}</td></tr>')
    h.append("</tbody></table>")
    return "\n".join(h), n


def extra_table(t):
    hd = t.get("headers") or []
    h = []
    if t.get("caption"):
        h.append(f'<div class="xcap">{esc(t["caption"])}</div>')
    h.append('<table class="extra"><thead><tr>' + "".join(f"<th>{esc(x)}</th>" for x in hd) + "</tr></thead><tbody>")
    for r in t.get("rows") or []:
        h.append("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in r) + "</tr>")
    h.append("</tbody></table>")
    return "\n".join(h)


def build_html(chs, toc_pages=None):
    toc_pages = toc_pages or {}
    total_drugs = sum(len(s.get("drugs") or []) for c in chs for s in c["sections"])
    body = []
    # cover
    body.append(f"""<section class="cover">
<div class="cv-top">MBBS · BAMS · BDS · NURSING · PHARMACY</div>
<div class="cv-title">{TITLE}</div>
<div class="cv-sub">{SUB}</div>
<div class="cv-hi">अंग और रोग के अनुसार दवाओं की तालिकाएँ — जेनेरिक नाम और भारतीय ब्रांड सहित</div>
<div class="cv-chips"><span>Gastrointestinal</span><span>Respiratory</span><span>Cardiovascular</span><span>Blood</span><span>Kidney &amp; Urinary</span><span>Endocrine</span><span>CNS</span><span>Pain &amp; Fever</span><span>Skin · Eye · ENT</span><span>Bacterial</span><span>Viral</span><span>Fungal</span><span>Parasitic &amp; Malaria</span><span>Disease A–Z index</span></div>
<div class="cv-stat">{len(chs)} chapters · {total_drugs} drug tables</div>
<div class="cv-foot">First edition · December 2026<br>For study and revision. Always verify doses against the current label, formulary and national programme guideline before clinical use.</div>
</section>""")
    # how to use
    body.append("""<section class="front">
<h1 class="fp">How this book is organised</h1>
<p><b>Level:</b> MBBS Pharmacology. <b>Sources:</b> KD Tripathi, Goodman &amp; Gilman, Katzung, BNF, WHO Model Formulary and Indian national programme guidelines (NTEP – TB, NCVBDC – malaria, NACO – HIV, NLEP – leprosy, ICMR antimicrobial guidance), product labels. Doses are standard adult doses unless a child dose is written; always verify against the current label/formulary before clinical use. Hindi notes are in the orange boxes.</p>
<div class="howbox"><b>Every drug has ONE main table with 6 headings:</b>
<ol><li><b>Generic name</b> (salt name, with class and dosage forms in brackets) — write this name in prescriptions and exams</li>
<li><b>Brand names (India)</b> — common trade names, so you can match a strip/bottle to its generic</li>
<li><b>Dose</b></li><li><b>Indications</b></li><li><b>Contraindications</b> (with key interactions, renal/hepatic cautions)</li><li><b>Mechanism of Action</b></li></ol>
followed by an <b>Extra safety box</b>: adverse effects, pregnancy/lactation and the exam point.</div>
<p><b>Part A – Organ systems:</b> gastrointestinal, respiratory, cardiovascular, blood, kidney &amp; urinary tract, endocrine &amp; reproductive, nervous system, fever/pain/joints, skin/eye/ENT.<br>
<b>Part B – Infections by organism:</b> bacterial, viral (chickenpox, smallpox/mpox, influenza, HIV, hepatitis, dengue, rabies…), fungal, parasitic (malaria, amoebiasis, kala-azar, worms).<br>
<b>Part C – Disease-wise quick index:</b> disease → drug of choice → alternatives → supportive care, with the chapter number for the detailed table.</p>
<div class="hindi">यह किताब कैसे पढ़ें: पहले अंग (organ) या रोग (disease) का अध्याय खोलें, फिर हर दवा की तालिका में जेनेरिक नाम, ब्रांड नाम, डोज़, उपयोग, कब न दें और कैसे काम करती है — यह सब एक साथ मिलेगा। जल्दी revision के लिए Part C की रोग-सूची देखें।</div>
</section>""")
    # TOC
    toc = ['<section class="toc"><h1 class="fp">Contents</h1>']
    last_part = None
    for ch in chs:
        if ch.get("part") != last_part:
            last_part = ch.get("part")
            p = PARTS.get(last_part, ("Part " + str(last_part), "", ""))
            toc.append(f'<div class="t0">{p[0]} – {esc(p[1])}</div>')
        key = f"ch{ch['chapter_no']}"
        toc.append(f'<a class="t1" href="#{key}"><span class="tt">Chapter {ch["chapter_no"]}. {esc(ch["title"])}</span>'
                   f'<span class="dots"></span><span class="pg">{toc_pages.get(key, "")}</span></a>')
        for i, s in enumerate(ch["sections"], 1):
            sk = f"s{ch['chapter_no']}_{i}"
            toc.append(f'<a class="t2" href="#{sk}"><span class="tt">{ch["chapter_no"]}.{i} {esc(s["title"])}</span>'
                       f'<span class="dots"></span><span class="pg">{toc_pages.get(sk, "")}</span></a>')
    toc.append("</section>")
    body.append("\n".join(toc))

    # chapters
    last_part = None
    for ch in chs:
        cn = ch["chapter_no"]
        if ch.get("part") != last_part:
            last_part = ch.get("part")
            p = PARTS.get(last_part, ("Part " + str(last_part), "", ""))
            body.append(f'<section class="partpage"><div class="pp-k">{p[0]}</div><div class="pp-t">{esc(p[1])}</div>'
                        f'<div class="pp-hi">{p[2]}</div></section>')
        h = [f'<section class="chapter" id="ch{cn}">']
        h.append(f'<h1 class="chap">Chapter {cn}: {esc(ch["title"])}</h1>')
        if ch.get("hindi_title"):
            h.append(f'<div class="chap-hi">{esc(ch["hindi_title"])}</div>')
        if ch.get("classification"):
            h.append(f'<h2 class="sec">{cn}.0 Quick classification</h2><ol class="cls">')
            h += [f"<li>{esc(x)}</li>" for x in ch["classification"]]
            h.append("</ol>")
        no = 1
        for i, s in enumerate(ch["sections"], 1):
            h.append(f'<h2 class="sec" id="s{cn}_{i}">{cn}.{i} {esc(s["title"]).upper()}</h2>')
            if s.get("disease"):
                h.append(f'<div class="dis"><b>Disease / use:</b> {esc(s["disease"])}</div>')
            if s.get("intro"):
                h.append(f'<p class="intro">{esc(s["intro"])}</p>')
            if s.get("drugs"):
                t, no = drug_table(s["drugs"], no)
                h.append(t)
            for xt in s.get("extra_tables") or []:
                h.append(extra_table(xt))
            if s.get("exam_points"):
                h.append(f'<p class="exam"><b>Exam points:</b> {esc(s["exam_points"])}</p>')
            if s.get("hindi"):
                h.append(f'<div class="hindi">{esc(s["hindi"])}</div>')
        if ch.get("summary"):
            h.append(f'<h2 class="sec">{cn}.{len(ch["sections"]) + 1} Chapter {cn} high-yield summary</h2><ul class="sum">')
            h += [f"<li>{esc(x)}</li>" for x in ch["summary"]]
            h.append("</ul>")
        h.append("</section>")
        body.append("\n".join(h))

    # generic-brand index
    rows = []
    for ch in chs:
        for s in ch["sections"]:
            for d in s.get("drugs") or []:
                rows.append((d.get("generic", ""), d.get("brands", ""), ch["chapter_no"], s["title"]))
    rows.sort(key=lambda r: r[0].lower())
    idx = ['<section class="chapter" id="gindex"><h1 class="chap">Index: Generic name → Brand names</h1>'
           '<div class="chap-hi">जेनेरिक नाम से ब्रांड नाम ढूँढें (A to Z)</div>'
           '<table class="extra gidx"><thead><tr><th>Generic name</th><th>Brand names (India)</th><th>Ch.</th><th>Section</th></tr></thead><tbody>']
    idx += [f"<tr><td><b>{esc(g)}</b></td><td>{esc(b)}</td><td>{c}</td><td>{esc(t)}</td></tr>" for g, b, c, t in rows]
    idx.append("</tbody></table></section>")
    body.append("\n".join(idx))

    css = open(os.path.join(HERE, "style.css"), encoding="utf-8").read()
    return f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{TITLE}</title><style>{css}</style></head><body>' + "\n".join(body) + "</body></html>"


def render(html_str, out):
    hp = os.path.join(TMP, "book.html")
    with open(hp, "w", encoding="utf-8") as f:
        f.write(html_str)
    subprocess.run(["node", os.path.join(HERE, "render.js"), hp, out], check=True)


def find_pages(pdf, chs):
    """Locate the page of each chapter/section heading in a rendered PDF."""
    txt = subprocess.run(["pdftotext", "-layout", pdf, "-"], capture_output=True, text=True, check=True).stdout
    pages = txt.split("\f")
    res = {}
    norm = lambda s: re.sub(r"\s+", " ", s).strip().upper()
    np_ = [norm(p) for p in pages]
    for ch in chs:
        cn = ch["chapter_no"]
        heads = [(f"ch{cn}", f"CHAPTER {cn}: {ch['title']}")]
        heads += [(f"s{cn}_{i}", f"{cn}.{i} {s['title']}") for i, s in enumerate(ch["sections"], 1)]
        for key, head in heads:
            target = norm(html.unescape(head))[:40]
            # the TOC also lists these titles, so take the LAST page that has the heading
            for pi in range(len(np_) - 1, 3, -1):
                if target in np_[pi]:
                    res[key] = pi + 1
                    break
    return res


def main():
    chs = load_chapters()
    out = os.path.join(OUT, PDF_NAME)
    render(build_html(chs), out)
    pages = find_pages(out, chs)
    render(build_html(chs, pages), out)  # TOC length unchanged, so page numbers stay valid
    n = subprocess.run(["pdfinfo", out], capture_output=True, text=True).stdout
    print(out, re.search(r"Pages:\s+(\d+)", n).group(1), "pages;", len(pages), "headings located")


if __name__ == "__main__":
    main()
