"""Labelled line-art anatomical / concept diagrams (drawn)."""
import math
from sono import Panel
from figkit import fig

FONT = 'font-family="Noto Sans, sans-serif"'


def T(x, y, s, size=11, anchor="middle", weight="400", color="#1f2d3d", italic=False):
    st = ' font-style="italic"' if italic else ""
    return f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" fill="{color}" {FONT}{st}>{s}</text>'


def lead(x1, y1, x2, y2, s, anchor=None, size=10.5):
    anc = anchor or ("end" if x1 < x2 else "start")
    dx = -3 if anc == "end" else 3
    est = 0.6 * size * len(s)
    lx = x1
    if anc == "start" and x2 > x1:
        lx = x1 + est + 8
    elif anc == "end" and x2 < x1:
        lx = x1 - est - 8
    return (f'<line x1="{lx}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#455a64" stroke-width="1"/>'
            f'<circle cx="{x2}" cy="{y2}" r="2" fill="#455a64"/>' + T(x1 + dx, y1 + 4, s, size, anc))


def svg(w, h, body):
    return f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" class="diagram"><rect width="{w}" height="{h}" fill="#fff"/>{body}</svg>'


def planes():
    b = []
    # body outline
    b.append('<path d="M150,40 a22,24 0 1,1 0.1,0 Z" fill="#fde7d4" stroke="#8d6e63" stroke-width="1.5"/>')
    b.append('<path d="M118,70 Q150,62 182,70 L200,150 L192,250 L172,250 L165,170 L135,170 L128,250 L108,250 L100,150 Z" fill="#fde7d4" stroke="#8d6e63" stroke-width="1.5"/>')
    # sagittal plane
    b.append('<path d="M150,55 L150,260" stroke="#1e88e5" stroke-width="3" stroke-dasharray="6 4"/>')
    b.append('<path d="M85,130 L215,130" stroke="#e53935" stroke-width="3" stroke-dasharray="6 4"/>')
    b.append(T(150, 278, "Sagittal / longitudinal", 10.5, color="#1e88e5", weight="700"))
    b.append(T(232, 127, "Transverse", 10.5, "start", "700", "#e53935"))
    b.append(T(232, 141, "(axial)", 10.5, "start", "400", "#e53935"))
    b.append(T(50, 20, "Patient's RIGHT", 10, color="#555"))
    b.append(T(250, 20, "Patient's LEFT", 10, color="#555"))
    # screen conventions
    def screen(x, y, title, lt, rt, top, color):
        s = [f'<rect x="{x}" y="{y}" width="190" height="120" rx="6" fill="#111"/>',
             f'<path d="M{x + 95},{y + 10} L{x + 30},{y + 112} L{x + 160},{y + 112} Z" fill="#555"/>',
             f'<circle cx="{x + 14}" cy="{y + 14}" r="5" fill="#4fc3f7"/>',
             T(x + 95, y - 8, title, 11, weight="700", color=color),
             T(x + 8, y + 70, lt, 10, "start", "700", "#ffd54f"), T(x + 182, y + 70, rt, 10, "end", "700", "#ffd54f"),
             T(x + 95, y + 30, top, 9.5, color="#e0e0e0"), T(x + 95, y + 105, "deep (posterior)", 9.5, color="#e0e0e0")]
        return "".join(s)
    b.append(screen(310, 40, "Longitudinal image", "HEAD", "FEET", "skin / probe (anterior)", "#1e88e5"))
    b.append(screen(310, 205, "Transverse image", "RIGHT", "LEFT", "skin / probe (anterior)", "#e53935"))
    b.append(T(270, 345, "Probe marker (●) points to the patient's head (longitudinal) or right (transverse);", 9.5, color="#333"))
    b.append(T(270, 359, "the marker side appears on the LEFT of the screen (radiology convention).", 9.5, color="#333"))
    b.append(T(270, 373, "Cardiology (echocardiography) traditionally uses the opposite screen convention.", 9.5, color="#333"))
    return svg(540, 382, "".join(b))


def transducers():
    b = []
    items = [("Linear", "7–18 MHz", "Superficial: thyroid, breast, MSK, vessels, testis, appendix",
              '<rect x="-30" y="0" width="60" height="16" rx="3" fill="#607d8b"/><rect x="-30" y="22" width="60" height="70" fill="#cfd8dc" stroke="#90a4ae"/>'),
             ("Curvilinear (convex)", "2–6 MHz", "Abdomen, pelvis (TAS), obstetrics",
              '<path d="M-30,10 Q0,-2 30,10 L30,0 L-30,0 Z" fill="#607d8b"/><path d="M-30,14 Q0,2 30,14 L58,92 Q0,104 -58,92 Z" fill="#cfd8dc" stroke="#90a4ae"/>'),
             ("Phased array (sector)", "1–5 MHz", "Heart (echo), intercostal windows, FAST",
              '<rect x="-12" y="0" width="24" height="14" rx="3" fill="#607d8b"/><path d="M-6,18 L6,18 L52,92 Q0,104 -52,92 Z" fill="#cfd8dc" stroke="#90a4ae"/>'),
             ("Endocavitary", "5–9 MHz", "Transvaginal (TVS), transrectal (TRUS)",
              '<rect x="-7" y="-30" width="14" height="44" rx="7" fill="#607d8b"/><path d="M-6,18 Q0,14 6,18 L60,80 Q0,110 -60,80 Z" fill="#cfd8dc" stroke="#90a4ae"/>')]
    for i, (n, f, u, shape) in enumerate(items):
        x = 75 + i * 150
        b.append(f'<g transform="translate({x},45)">{shape}</g>')
        b.append(T(x, 175, n, 11.5, weight="700"))
        b.append(T(x, 191, f, 10.5, color="#1565c0", weight="600"))
        words = u.split(" ")
        lines, cur = [], ""
        for w in words:
            if len(cur) + len(w) > 24:
                lines.append(cur); cur = w
            else:
                cur = (cur + " " + w).strip()
        lines.append(cur)
        for k, ln in enumerate(lines):
            b.append(T(x, 207 + k * 13, ln, 9.5, color="#444"))
    b.append(T(300, 268, "Higher frequency → better resolution but less penetration; lower frequency → deeper penetration, lower resolution.", 10, color="#333", italic=True))
    return svg(600, 280, "".join(b))


def waveforms():
    b = []
    def box(x, y, title, d, note, color="#1565c0", below=False):
        s = [f'<rect x="{x}" y="{y}" width="180" height="110" fill="#0d1b2a" rx="4"/>',
             f'<line x1="{x + 6}" y1="{y + 70}" x2="{x + 174}" y2="{y + 70}" stroke="#90a4ae" stroke-width="1"/>',
             f'<path d="{d}" transform="translate({x},{y})" fill="none" stroke="#e0f7fa" stroke-width="2"/>',
             T(x + 90, y - 6, title, 11, weight="700", color=color), T(x + 90, y + 126, note, 9.5, color="#333")]
        return "".join(s)
    beat = lambda f: " ".join(f(i * 56) for i in range(3))
    tri = "M6,70 " + beat(lambda o: f"L{12 + o},70 L{18 + o},12 L{26 + o},70 L{30 + o},84 L{36 + o},66 L{44 + o},72 L{62 + o},70")
    mono = "M6,70 " + beat(lambda o: f"L{12 + o},70 Q{20 + o},14 {30 + o},40 Q{44 + o},58 {62 + o},62")
    tp = "M6,70 " + beat(lambda o: f"L{12 + o},62 Q{30 + o},42 {40 + o},50 Q{52 + o},58 {62 + o},62")
    lowr = "M6,58 " + beat(lambda o: f"L{12 + o},58 L{18 + o},14 Q{26 + o},34 {34 + o},40 Q{48 + o},50 {62 + o},56")
    ven = "M6,48 Q30,36 56,48 Q82,60 108,48 Q134,36 160,48 L174,46"
    rev = "M6,70 " + beat(lambda o: f"L{12 + o},70 L{18 + o},16 L{28 + o},70 L{34 + o},86 L{48 + o},82 L{62 + o},76")
    specs = [("Triphasic (high resistance)", tri, "Normal peripheral limb artery at rest"),
             ("Monophasic", mono, "Distal to stenosis / vasodilated bed"),
             ("Tardus–parvus", tp, "Slow rise, low peak: proximal stenosis"),
             ("Low resistance", lowr, "ICA, renal, hepatic artery – forward diastolic flow"),
             ("Phasic venous", ven, "Normal vein: varies with respiration"),
             ("Reversed diastolic flow", rev, "Umbilical artery REDF – critical in FGR")]
    for i, (t, d, n) in enumerate(specs):
        x = 20 + (i % 3) * 200
        y = 30 + (i // 3) * 160
        b.append(box(x, y, t, d, n))
    b.append(T(310, 345, "Waveforms are schematic. Above baseline = flow towards the probe (by convention); RI = (PSV − EDV)/PSV.", 10, color="#333", italic=True))
    return svg(620, 355, "".join(b))


def couinaud():
    b = ['<path d="M40,120 Q60,40 200,40 Q330,35 400,70 Q430,90 380,120 Q330,150 280,190 Q230,235 160,225 Q70,215 40,120 Z" fill="#f3d6c9" stroke="#8d4a3a" stroke-width="2"/>']
    b.append('<path d="M215,25 L215,230" stroke="#1565c0" stroke-width="2.5"/>')  # MHV
    b.append('<path d="M215,25 L90,200" stroke="#1565c0" stroke-width="2.5"/>')    # RHV
    b.append('<path d="M215,25 L345,140" stroke="#1565c0" stroke-width="2.5"/>')   # LHV
    b.append('<path d="M45,135 Q200,115 400,105" stroke="#7b1fa2" stroke-width="2.5" stroke-dasharray="7 4"/>')  # portal plane
    for (x, y, s) in [(110, 85, "VIII"), (90, 170, "VI"), (150, 85, "VII*"), (175, 165, "V"), (255, 85, "IVa"), (250, 160, "IVb"), (320, 80, "II"), (330, 125, "III"), (215, 128, "I")]:
        b.append(T(x, y, s, 15, weight="700", color="#3e2723"))
    b.append(T(20, 255, "Blue lines: right, middle and left hepatic veins.  Purple dashed: portal-vein (transverse) plane.", 10, "start", color="#1565c0"))
    b.append(T(20, 270, "* VII lies posterior and VIII superior in the right lobe (best seen on oblique views).", 10, "start", color="#555"))
    b.append(T(20, 285, "Segment I (caudate) drains directly into the IVC – it hypertrophies in cirrhosis and Budd-Chiari.", 10, "start", color="#333", italic=True))
    return svg(460, 295, "".join(b))


def kidney_anat():
    b = ['<path d="M120,30 Q40,40 40,140 Q40,250 120,255 Q175,258 185,205 Q160,185 160,140 Q160,95 185,75 Q175,25 120,30 Z" fill="#e8a98f" stroke="#8d4a3a" stroke-width="2"/>']
    b.append('<path d="M110,55 Q65,70 65,140 Q65,215 110,228 Q140,232 150,205 Q130,180 130,140 Q130,100 150,80 Q140,50 110,55 Z" fill="#c77a64"/>')
    for k in range(6):
        a = math.pi * (0.2 + 0.6 * k / 5)
        x = 120 - 52 * math.sin(a); y = 140 - 75 * math.cos(a)
        b.append(f'<path d="M{x:.0f},{y:.0f} l-16,-8 l2,20 Z" fill="#9c4f3d"/>')
    b.append('<path d="M150,110 Q190,120 200,140 Q190,160 150,170 Q170,140 150,110 Z" fill="#fff4c4" stroke="#bfa13a"/>')
    b.append('<path d="M198,145 Q230,180 225,260" stroke="#bfa13a" stroke-width="7" fill="none"/>')
    b.append(lead(300, 40, 150, 52, "Cortex (US: hypo/isoechoic to liver)", "start"))
    b.append(lead(300, 80, 88, 100, "Medullary pyramid (hypoechoic)", "start"))
    b.append(lead(300, 125, 165, 135, "Renal sinus fat (hyperechoic)", "start"))
    b.append(lead(300, 160, 185, 145, "Renal pelvis", "start"))
    b.append(lead(300, 200, 225, 210, "Ureter (normally not seen)", "start"))
    b.append(lead(300, 240, 120, 250, "Capsule", "start"))
    b.append(T(30, 285, "Normal adult kidney: 10–12 cm long; parenchymal thickness ~15–20 mm; corticomedullary differentiation visible.", 10, "start", color="#333", italic=True))
    return svg(560, 295, "".join(b))


def biliary():
    b = ['<path d="M30,60 Q80,20 220,30 Q300,35 330,70 Q280,110 200,120 Q100,130 30,60 Z" fill="#f3d6c9" stroke="#8d4a3a" stroke-width="1.5"/>']
    b.append('<path d="M120,70 Q150,100 170,110 M230,60 Q195,95 172,110 M172,110 L172,150" stroke="#2e7d32" stroke-width="5" fill="none"/>')
    b.append('<path d="M172,130 Q150,140 140,150" stroke="#2e7d32" stroke-width="4" fill="none"/>')
    b.append('<ellipse cx="118" cy="160" rx="30" ry="16" fill="#a5d6a7" stroke="#2e7d32" transform="rotate(-30 118 160)"/>')
    b.append('<path d="M172,150 Q178,210 190,250" stroke="#2e7d32" stroke-width="6" fill="none"/>')
    b.append('<path d="M180,230 Q250,215 330,190 Q400,170 440,175 Q430,200 340,215 Q260,240 200,262 Z" fill="#ffe0b2" stroke="#ef6c00" stroke-width="1.5"/>')
    b.append('<path d="M195,252 Q270,222 430,185" stroke="#ef6c00" stroke-width="2" stroke-dasharray="4 3" fill="none"/>')
    b.append('<path d="M150,230 Q140,275 200,290 Q240,295 250,270" stroke="#90a4ae" stroke-width="14" fill="none" stroke-opacity=".6"/>')
    b.append(lead(30, 30, 140, 85, "Right & left hepatic ducts", "start"))
    b.append(lead(30, 205, 105, 165, "Gallbladder", "start"))
    b.append(lead(30, 130, 172, 122, "Common hepatic duct", "start"))
    b.append(lead(30, 240, 182, 200, "CBD (≤6 mm)", "start"))
    b.append(lead(460, 120, 340, 205, "Pancreas (head–body–tail)", "end"))
    b.append(lead(460, 150, 360, 196, "Main pancreatic duct (≤3 mm)", "end"))
    b.append(lead(460, 285, 210, 290, "Duodenum (C-loop)", "end"))
    b.append(T(250, 320, "Cystic duct + common hepatic duct = CBD; CBD and pancreatic duct open at the ampulla.", 10, color="#333", italic=True))
    return svg(500, 330, "".join(b))


def scrotum():
    b = ['<ellipse cx="200" cy="170" rx="130" ry="115" fill="#e3f2fd" stroke="#64b5f6" stroke-width="2"/>']
    b.append('<ellipse cx="190" cy="175" rx="80" ry="55" fill="#ffe0e0" stroke="#c62828" stroke-width="2"/>')
    b.append('<path d="M120,165 Q190,190 260,170" stroke="#c62828" stroke-width="3" fill="none"/>')
    b.append('<path d="M255,120 Q300,110 300,150 Q295,210 255,235 Q240,230 250,215 Q275,180 270,145 Q262,128 245,130 Z" fill="#ffccbc" stroke="#bf360c"/>')
    b.append('<path d="M265,100 Q280,60 270,20 M285,100 Q300,60 290,20 M275,100 Q290,60 280,20" stroke="#1565c0" stroke-width="3" fill="none"/>')
    b.append(lead(30, 60, 120, 140, "Testis (homogeneous)", "start"))
    b.append(lead(30, 260, 150, 175, "Mediastinum testis", "start"))
    b.append(lead(380, 120, 285, 125, "Epididymis – head", "start"))
    b.append(lead(380, 230, 262, 225, "Epididymis – tail", "start"))
    b.append(lead(380, 40, 290, 50, "Pampiniform plexus / cord", "start"))
    b.append(lead(380, 290, 300, 245, "Tunica vaginalis space", "start"))
    return svg(560, 310, "".join(b))


def female_pelvis():
    b = ['<path d="M40,300 Q30,120 120,60 Q170,30 260,40" stroke="#bdbdbd" stroke-width="2" fill="none"/>']
    b.append('<path d="M60,130 Q60,70 120,70 Q170,72 175,125 Q170,175 115,178 Q60,175 60,130 Z" fill="#e3f2fd" stroke="#1976d2" stroke-width="1.5"/>')
    b.append('<path d="M185,140 Q200,80 260,75 Q330,75 330,130 Q330,175 270,190 Q230,200 210,210 L200,250 L180,248 L188,205 Q178,180 185,140 Z" fill="#f8bbd0" stroke="#ad1457" stroke-width="1.5"/>')
    b.append('<path d="M195,225 Q225,170 300,125" stroke="#880e4f" stroke-width="3" fill="none"/>')
    b.append('<path d="M175,250 L160,310" stroke="#ad1457" stroke-width="10" fill="none" stroke-opacity=".5"/>')
    b.append('<path d="M330,170 Q350,230 300,270 L260,310" stroke="#8d6e63" stroke-width="16" fill="none" stroke-opacity=".5"/>')
    b.append('<path d="M228,225 Q260,238 300,232" stroke="#ff8f00" stroke-width="2" stroke-dasharray="4 3" fill="none"/>')
    b.append(lead(40, 30, 110, 110, "Urinary bladder (acoustic window)", "start"))
    b.append(lead(460, 60, 290, 100, "Uterine body (fundus)", "end"))
    b.append(lead(460, 100, 270, 140, "Endometrium (midline echo)", "end"))
    b.append(lead(460, 150, 200, 220, "Cervix", "end"))
    b.append(lead(460, 195, 270, 232, "Pouch of Douglas (rectouterine)", "end"))
    b.append(lead(460, 240, 310, 255, "Rectum", "end"))
    b.append(lead(40, 300, 165, 295, "Vagina", "start"))
    b.append(T(250, 335, "Mid-sagittal view, anteverted–anteflexed uterus (TAS through full bladder).", 10, color="#333", italic=True))
    return svg(500, 345, "".join(b))


def fast_windows():
    o = 130
    b = [f'<path d="M{200 + o},25 a28,30 0 1,1 0.1,0 Z" fill="#fde7d4" stroke="#8d6e63" stroke-width="1.5"/>',
         f'<path d="M{150 + o},62 Q{200 + o},52 {250 + o},62 L{275 + o},190 L{265 + o},330 L{135 + o},330 L{125 + o},190 Z" fill="#fde7d4" stroke="#8d6e63" stroke-width="1.5"/>']
    probes = [(200, 150, "1 Subxiphoid (pericardium)", 330, 120, "start"), (140, 190, "2 RUQ – Morison's pouch", -125, 215, "start"),
              (260, 190, "3 LUQ – splenorenal", 330, 200, "start"), (200, 300, "4 Pelvis – rectovesical / pouch of Douglas", 300, 318, "start"),
              (165, 95, "eFAST: anterior chest (lung sliding)", -125, 70, "start")]
    for (x, y, s, lx, ly, anc) in probes:
        b.append(f'<rect x="{x + o - 10}" y="{y - 5}" width="20" height="10" rx="3" fill="#ff7043" stroke="#bf360c"/>')
        b.append(lead(lx + o, ly, x + o, y, s, anc))
    b.append(T(330, 352, "RUQ is the most sensitive single window (patient supine). A negative FAST does not exclude injury.", 10, color="#333", italic=True))
    return svg(660, 362, "".join(b))


def echo_ladder():
    items = [("Anechoic", "#0b0b0b", "Bile, urine, simple cyst"), ("Hypoechoic", "#4a4a4a", "Renal pyramids, lymph node, muscle"),
             ("Isoechoic", "#727272", "Same as reference organ"), ("Hyperechoic", "#aaaaaa", "Fat, sinus fat, haemangioma"),
             ("Strongly echogenic", "#e6e6e6", "Stone, bone, gas, calcification")]
    b = []
    for i, (n, c, e) in enumerate(items):
        x = 15 + i * 118
        b.append(f'<rect x="{x}" y="20" width="108" height="70" fill="{c}" stroke="#333"/>')
        b.append(T(x + 54, 110, n, 11, weight="700"))
        parts = e.split(", ")
        for k in range(0, len(parts), 2):
            b.append(T(x + 54, 125 + (k // 2) * 12, ", ".join(parts[k:k + 2]), 8.8, color="#555"))
    b.append('<path d="M20,160 L590,160" stroke="#333" stroke-width="1.5" marker-end="url(#arr)"/>')
    b.append('<defs><marker id="arr" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto"><path d="M0,0 L6,3 L0,6 Z" fill="#333"/></marker></defs>')
    b.append(T(305, 178, "increasing echogenicity (brightness) – always relative to a stated reference tissue", 10, color="#333", italic=True))
    return svg(610, 188, "".join(b))


def artefact_panels():
    a = Panel("curvi", plane="Acoustic shadowing", label="SHADOW"); a.bg("iso"); a.stone(160, 90, 12)
    a.arrow(270, 200, 170, 170, "Dark band behind stone")
    b = Panel("curvi", plane="Posterior acoustic enhancement", label="ENHANCEMENT"); b.bg("iso"); b.cyst(160, 95, 40, 32)
    b.arrow(270, 210, 185, 180, "Bright band behind cyst")
    c = Panel("linear", plane="Reverberation / comet-tail", label="REVERBERATION"); c.bg("iso")
    for y in (40, 80, 120, 160, 200):
        c.line([(60, y), (260, y)], "hiiso", 2.5)
    c.comet(160, 30, 60, 6)
    c.arrow(290, 230, 230, 160, "Equally spaced repeat lines", anchor="end")
    d = Panel("curvi", plane="Mirror-image artefact (diaphragm)", label="MIRROR"); d.bg("iso")
    d.line([(-20, 140), (160, 120), (340, 140)], "bright", 5)
    d.mass(150, 85, 20, 16, "hyper"); d.mass(150, 165, 20, 16, "hyper")
    d.arrow(270, 220, 168, 172, "False copy beyond reflector", anchor="end")
    return [a.svg(), b.svg(), c.svg(), d.svg()]


def build():
    F = []
    F.append(fig("dg-planes", [], "basics", "Scanning planes and image orientation", [planes()],
                 "Standard radiology display conventions for abdominal and small-parts ultrasound (labelled diagram).", cols=1))
    F.append(fig("dg-probes", [], "basics", "Types of ultrasound transducers", [transducers()],
                 "Choice of probe depends on depth of the target and the acoustic window (labelled diagram).", cols=1))
    F.append(fig("dg-ladder", [], "basics", "Echogenicity scale", [echo_ladder()],
                 "Echogenicity is described relative to a reference (e.g. liver vs renal cortex, nodule vs thyroid parenchyma).", cols=1))
    F.append(fig("dg-artefacts", [], "basics", "Four artefacts every student must know", artefact_panels(),
                 "Shadowing (stones, calcification, bone, gas), posterior enhancement (fluid-filled structures), reverberation including comet-tail/ring-down, and mirror image across strong reflectors such as the diaphragm.", cols=4))
    F.append(fig("dg-waveforms", [], "basics", "Spectral Doppler waveform patterns", [waveforms()],
                 "Waveform shape tells about downstream resistance and upstream disease (labelled diagram).", cols=1))
    F.append(fig("dg-couinaud", [], "liver", "Couinaud segments of the liver (frontal schematic)", [couinaud()],
                 "Hepatic veins divide the liver vertically into sectors; the portal plane divides it horizontally. Lesions are localised by segment in reports.", cols=1))
    F.append(fig("dg-biliary", [], "gallbladder", "Biliary tree and pancreas – labelled anatomy", [biliary()],
                 "Labelled anatomical diagram (not to scale).", cols=1))
    F.append(fig("dg-kidney", [], "kidney", "Kidney – sonographic anatomy", [kidney_anat()],
                 "Labelled anatomical diagram (coronal section) with the expected echogenicity of each part.", cols=1))
    F.append(fig("dg-scrotum", [], "male", "Scrotum – sonographic anatomy", [scrotum()],
                 "Labelled anatomical diagram (sagittal section).", cols=1))
    F.append(fig("dg-pelvis", [], "gynae", "Female pelvis – mid-sagittal anatomy", [female_pelvis()],
                 "Labelled anatomical diagram (sagittal section).", cols=1))
    F.append(fig("dg-fast", [], "chest", "FAST / eFAST probe positions", [fast_windows()],
                 "Focused Assessment with Sonography in Trauma – look for free fluid in the dependent spaces and the pericardium; eFAST adds both pleural spaces for pneumothorax/haemothorax.", cols=1))
    return F
