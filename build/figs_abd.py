"""Schematic normal-vs-abnormal figures: liver, biliary, pancreas, spleen, kidney, bladder, GI."""
from sono import Panel
from figkit import fig, kidney, liver_field, diaphragm, gb, bladder, ribs, E, g

LONG = "Longitudinal (sagittal)"
TRV = "Transverse (axial)"


def P(label, plane, probe="curvi", marker="Head"):
    return Panel(probe, plane=plane, marker=marker, label=label, depth_cm=14 if probe == "curvi" else 4)


def build():
    F = []

    # ---------- Fatty liver grades ----------
    pans = []
    specs = [("NORMAL", "iso", 0.0, True, True), ("GRADE I", "hiiso", 0.0, True, True),
             ("GRADE II", "hyper", 0.35, True, False), ("GRADE III", "hyper", 0.7, False, False)]
    for lab, lt, atten, dia, pv in specs:
        p = P(lab, LONG + " – liver & right kidney")
        y = liver_field(p, lt)
        kidney(p, 205, 150, 62, 28, rot=-18, cortex="lowiso")
        if pv:
            p.tube([(70, 90), (120, 100)], 7, wall="bright", wall_w=2)
        else:
            p.tube([(70, 90), (120, 100)], 6, wall=None)
        if atten:
            p.raw(f'<rect x="-20" y="130" width="360" height="140" fill="#000" fill-opacity="{atten}"/>')
        if dia:
            diaphragm(p, 238, 10)
        pans.append(p)
    pans[1].arrow(80, 60, 160, 140, "Liver brighter than kidney cortex")
    pans[2].arrow(60, 60, 90, 102, "PV walls blurred")
    pans[3].arrow(250, 70, 200, 215, "Diaphragm not seen")
    F.append(fig("fatty-grades", ["liv-fatty-liver"], "liver", "Grading of fatty liver (hepatic steatosis)", pans,
                 "Grade I: diffusely increased liver echogenicity (brighter than renal cortex) with normal visualisation of diaphragm and portal-vein walls. "
                 "Grade II: moderate increase; portal-vein walls and deep liver slightly obscured. Grade III: marked increase with poor/no visualisation "
                 "of the diaphragm and posterior right lobe because of beam attenuation. Grading is subjective (high inter-observer variability).", cols=4))

    # ---------- Cirrhosis ----------
    a = P("NORMAL", "Oblique subcostal – liver surface")
    y = liver_field(a, "iso")
    a.line([(-20, y + 1), (340, y + 1)], "bright", 2)
    b = P("ABNORMAL", "Oblique subcostal – liver surface")
    y2 = b.wall()
    b.path(f"M-20,{y2} L340,{y2} L340,270 L-20,270 Z", "anechoic")  # ascites
    pts = [(-20, y2 + 26)]
    for i in range(0, 20):
        pts.append((-20 + i * 19, y2 + 26 + (6 if i % 2 else 0)))
    pts += [(340, y2 + 26), (340, 270), (-20, 270)]
    b.path("M" + " L".join(f"{x},{yy}" for x, yy in pts) + " Z", "hiiso")
    for k in range(40):
        b.dots([((k * 37) % 320, y2 + 40 + (k * 53) % 190)], r=4, t="hyper")
    b.arrow(250, 12 + y2, 200, y2 + 30, "Nodular surface", anchor="end")
    b.arrow(60, y2 + 4, 90, y2 + 14, "Ascites", anchor="start")
    b.arrow(150, 200, 175, 160, "Coarse echotexture")
    F.append(fig("cirrhosis", ["liv-cirrhosis"], "liver", "Liver cirrhosis – surface and echotexture", [a, b],
                 "Cirrhosis: surface nodularity (best seen with a high-frequency linear probe, especially when outlined by ascites), coarse heterogeneous "
                 "echotexture, caudate-lobe hypertrophy and signs of portal hypertension. A normal liver has a smooth thin bright capsule and homogeneous echotexture."))

    # ---------- Focal liver lesions ----------
    pans = []
    for lab in ("SIMPLE CYST", "HAEMANGIOMA", "METASTASIS", "ABSCESS"):
        p = P(lab, TRV + " – right lobe", marker="Right")
        p.label = lab
        liver_field(p, "iso")
        pans.append(p)
    pans[0].cyst(165, 130, 38, 32); pans[0].arrow(270, 60, 195, 105, "Anechoic, thin wall")
    pans[0].arrow(270, 228, 185, 200, "Post. enhancement")
    pans[1].mass(165, 128, 32, 26, "hyper"); pans[1].enhance(165, 150, 40, 0.15)
    pans[1].arrow(270, 60, 192, 112, "Well-defined hyperechoic")
    pans[2].mass(165, 128, 36, 32, "hypo"); pans[2].mass(165, 128, 26, 22, "hiiso"); pans[2].mass(165, 128, 9, 8, "hypo")
    pans[2].mass(85, 200, 14, 12, "hypo"); pans[2].mass(85, 200, 8, 7, "hiiso")
    pans[2].arrow(275, 60, 198, 112, "Target / bull's-eye")
    pans[2].arrow(30, 150, 75, 190, "Multiple", anchor="start")
    pans[3].mass(165, 130, 42, 34, "hypo", irregular=True, seed=2)
    pans[3].dots([(150 + (i * 13) % 30, 120 + (i * 7) % 25) for i in range(14)], r=1.8, t="hiiso")
    pans[3].enhance(165, 160, 60, 0.18)
    pans[3].arrow(275, 60, 200, 112, "Ill-defined, debris")
    F.append(fig("focal-liver", ["liv-focal-liver-lesion", "liv-metastasis", "liv-hemangioma"], "liver",
                 "Common focal liver lesions – comparison", pans,
                 "Simple cyst: anechoic, imperceptible wall, posterior enhancement. Typical haemangioma: well-defined homogeneous hyperechoic. "
                 "Metastasis: often multiple, 'target/bull's-eye' with hypoechoic halo (appearance varies with primary). Abscess: ill-defined, "
                 "hypoechoic/complex with internal debris and mild enhancement. B-mode appearance overlaps – CEUS/CT/MRI or aspiration may be needed.", cols=4))

    # ---------- IHBR dilatation ----------
    a = P("NORMAL", "Oblique subcostal – porta hepatis", marker="Right")
    liver_field(a, "iso")
    for (x1, y1, x2, y2) in [(160, 160, 90, 90), (160, 160, 240, 95), (160, 160, 110, 210)]:
        a.tube([(x1, y1), (x2, y2)], 9, wall="bright", wall_w=2)
    a.arrow(270, 200, 175, 165, "Portal vein (no visible duct)")
    b = P("ABNORMAL", "Oblique subcostal – porta hepatis", marker="Right")
    liver_field(b, "iso")
    for (x1, y1, x2, y2) in [(160, 160, 90, 90), (160, 160, 240, 95), (160, 160, 110, 210)]:
        b.tube([(x1, y1), (x2, y2)], 9, wall="bright", wall_w=2)
        b.tube([(x1, y1 - 12), (x2 + (8 if x2 > x1 else -2), y2 - 12)], 8, wall="hyper", wall_w=1.2)
    b.tube([(150, 120), (110, 60), (70, 55)], 6, wall="hyper", wall_w=1)
    b.tube([(200, 110), (250, 50)], 6, wall="hyper", wall_w=1)
    b.arrow(280, 40, 236, 75, "Parallel channel / double-barrel")
    b.arrow(30, 60, 75, 58, "Too many tubes", anchor="start")
    F.append(fig("ihbr", ["liv-ihbr-dilatation", "bil-biliary-obstruction"], "liver", "Intrahepatic biliary radicle (IHBR) dilatation", [a, b],
                 "Normally intrahepatic ducts are barely visible beside the portal veins. Dilated ducts run parallel to portal-vein branches "
                 "('parallel channel' or 'double-barrel shotgun' sign) and produce a branching 'too many tubes' appearance. Colour Doppler "
                 "confirms that the extra tubes have no flow (bile ducts)."))

    # ---------- Portal vein thrombosis (colour) ----------
    a = P("NORMAL", "Oblique subcostal – colour Doppler of main portal vein", marker="Right")
    liver_field(a, "iso")
    a.tube([(40, 190), (170, 140), (280, 110)], 22, wall="bright", wall_w=2)
    a.color_tube([(48, 187), (170, 140), (272, 112)], 18, "red", 0.85)
    a.arrow(160, 230, 160, 160, "Hepatopetal flow fills lumen")
    b = P("ABNORMAL", "Oblique subcostal – colour Doppler of main portal vein", marker="Right")
    liver_field(b, "iso")
    b.tube([(40, 190), (170, 140), (280, 110)], 26, t="lowiso", wall="bright", wall_w=2)
    b.color_tube([(48, 196), (110, 172)], 4, "red", 0.9)
    b.arrow(250, 200, 190, 145, "Echogenic thrombus, no flow")
    b.arrow(70, 230, 80, 188, "Peripheral sliver of flow")
    F.append(fig("pvt", ["liv-portal-vein-thrombosis"], "liver", "Portal vein thrombosis – colour Doppler", [a, b],
                 "Normal: anechoic portal vein completely filled with colour, flow towards the liver (hepatopetal). Thrombosis: echogenic material "
                 "expanding the lumen with absent or partial colour flow. Arterial (pulsatile) signal within the thrombus on spectral Doppler favours tumour thrombus."))

    # ---------- Gallstones ----------
    def liver_gb(p):
        liver_field(p, "iso")
        gb(p)
    a = P("NORMAL", LONG + " – gallbladder"); liver_gb(a); a.enhance(170, 145, 110, 0.22)
    a.arrow(60, 62, 112, 104, "Thin wall ≤3 mm")
    a.arrow(270, 60, 190, 120, "Anechoic bile")
    b = P("ABNORMAL", LONG + " – gallbladder"); liver_gb(b); b.enhance(170, 145, 110, 0.22)
    b.stone(196, 135, 9); b.stone(176, 141, 7)
    b.arrow(270, 70, 202, 127, "Echogenic calculi")
    b.arrow(275, 225, 205, 200, "Clean acoustic shadow")
    b.arrow(60, 230, 165, 148, "Dependent & mobile")
    F.append(fig("gallstones", ["gb-cholelithiasis"], "gallbladder", "Cholelithiasis", [a, b],
                 "Gallstones are echogenic, mobile (move with change of patient position), gravity-dependent foci that cast a clean posterior acoustic shadow."))

    # ---------- Acute cholecystitis ----------
    a = P("NORMAL", LONG + " – gallbladder"); liver_gb(a)
    b = P("ABNORMAL", LONG + " – gallbladder")
    liver_field(b, "iso")
    gb(b, rx=74, ry=34, wall=9, wall_t="hyper")
    b.ellipse(165, 120, 78, 37, "none", stroke="#1a1a1a", sw=3, rot=-12)
    b.stone(103, 138, 8)
    b.path("M225,85 q22,10 30,40 q-14,-6 -30,-40 Z", "anechoic")
    b.arrow(60, 60, 115, 92, "Wall >3 mm, layered")
    b.arrow(40, 220, 100, 150, "Impacted neck stone", anchor="start")
    b.arrow(290, 60, 246, 100, "Pericholecystic fluid", anchor="end")
    b.text(165, 236, "+ Sonographic Murphy sign (maximal tenderness over GB)", color="#ffd400", size=9.5)
    F.append(fig("acute-chole", ["gb-acute-cholecystitis"], "gallbladder", "Acute calculous cholecystitis", [a, b],
                 "Key features: gallstones (often impacted in the neck), distended gallbladder, wall thickening >3 mm (often layered/striated), "
                 "pericholecystic fluid and a positive sonographic Murphy sign. Colour Doppler may show wall hyperaemia. Wall thickening alone is non-specific."))

    # ---------- Stone vs polyp vs sludge ----------
    pans = []
    for lab in ("STONE", "POLYP", "SLUDGE"):
        p = P(lab, LONG + " – gallbladder"); liver_gb(p); pans.append(p)
    pans[0].stone(196, 138, 9); pans[0].arrow(270, 60, 202, 130, "Shadowing, mobile")
    pans[1].mass(150, 98, 8, 7, "hyper"); pans[1].arrow(80, 40, 145, 92, "Attached to wall, no shadow", anchor="start")
    pans[1].text(165, 236, "Does not move with position", color="#ffd400", size=9.5)
    pans[2].path("M115,138 Q165,118 222,122 Q215,142 165,146 Q130,148 115,138 Z", "hiiso")
    pans[2].arrow(260, 200, 190, 138, "Layering low-level echoes")
    pans[2].text(165, 236, "Fluid–sludge level, no shadow", color="#ffd400", size=9.5)
    F.append(fig("stone-polyp-sludge", ["gb-polyp", "gb-sludge"], "gallbladder", "Gallbladder: stone vs polyp vs sludge", pans,
                 "Stone: echogenic, shadowing, mobile and dependent. Polyp: fixed to the wall, non-shadowing, non-mobile (may be non-dependent). "
                 "Sludge: layering low-level echoes without shadowing that shift slowly with position. Polyps >10 mm or with risk features need follow-up/surgical opinion (SRU 2022).", cols=3))

    # ---------- CBD ----------
    a = P("NORMAL", "Oblique – CBD over portal vein", marker="Head")
    liver_field(a, "iso")
    a.tube([(40, 175), (280, 135)], 22, wall="bright", wall_w=2)
    a.tube([(60, 150), (260, 115)], 4, wall="hyper", wall_w=1.2)
    a.caliper(160, 128, 160, 137, "CBD ≤6 mm")
    a.arrow(80, 230, 110, 180, "Portal vein")
    b = P("ABNORMAL", "Oblique – CBD over portal vein", marker="Head")
    liver_field(b, "iso")
    b.tube([(40, 180), (280, 140)], 22, wall="bright", wall_w=2)
    b.tube([(60, 145), (250, 108)], 14, wall="hyper", wall_w=1.5)
    b.stone(250, 108, 7)
    b.caliper(150, 118, 150, 134, "12 mm")
    b.arrow(290, 60, 254, 100, "Distal CBD calculus", anchor="end")
    F.append(fig("cbd", ["bil-choledocholithiasis", "bil-cbd-dilatation"], "gallbladder", "Common bile duct: normal vs choledocholithiasis", [a, b],
                 "The CBD is measured inner-wall to inner-wall where it lies anterior to the portal vein. Normal ≤6 mm in most adults (slightly larger "
                 "with age and after cholecystectomy). A dilated duct with an echogenic shadowing focus indicates choledocholithiasis; distal CBD stones "
                 "are often obscured by duodenal gas, so a normal USG does not exclude them (MRCP/EUS)."))

    # ---------- Pancreas ----------
    def pan_base(p, bulky=False, t="hiiso"):
        y = p.wall()
        p.path(f"M-20,{y} L340,{y} L340,270 L-20,270 Z", "iso")
        p.ellipse(160, 205, 16, 16, "anechoic", stroke="#cfcfcf")      # aorta
        p.ellipse(160, 172, 7, 7, "anechoic", stroke="#cfcfcf")        # SMA
        p.ellipse(160, 172, 12, 12, "hyper")
        p.ellipse(160, 172, 6, 6, "anechoic", stroke="#cfcfcf")
        p.tube([(250, 150), (180, 152), (120, 160)], 8, wall="hyper", wall_w=1)  # splenic vein / confluence
        hh = 24 if not bulky else 36
        p.path(f"M60,{150 - hh} Q110,{125 - hh} 160,{140 - hh} Q220,{118 - hh} 280,{126 - hh} L280,{140} Q220,{136} 160,{148} Q110,{150} 60,{150} Z",
               "hypo" if bulky else t)
    a = P("NORMAL", TRV + " – epigastrium", marker="Right"); pan_base(a)
    a.arrow(160, 60, 160, 112, "Pancreas (iso/hyperechoic)")
    a.arrow(300, 210, 255, 152, "Splenic vein", anchor="end")
    a.arrow(40, 225, 145, 205, "Aorta", anchor="start")
    b = P("ABNORMAL", TRV + " – epigastrium", marker="Right"); pan_base(b, bulky=True)
    b.path("M40,108 Q160,84 290,92 L290,98 Q160,92 40,116 Z", "anechoic")
    b.arrow(160, 50, 160, 96, "Bulky hypoechoic pancreas")
    b.arrow(300, 60, 280, 92, "Peripancreatic fluid", anchor="end")
    F.append(fig("pancreatitis", ["pan-acute-pancreatitis"], "pancreas", "Acute pancreatitis", [a, b],
                 "Normal pancreas lies anterior to the splenic vein/SMA–aorta and is iso- to hyperechoic to liver. In acute pancreatitis USG may be "
                 "normal; when abnormal the gland is bulky and hypoechoic with peripancreatic fluid. USG's main role is to look for gallstones; "
                 "severity and necrosis are assessed by CECT (ideally after 72 h)."))

    a = P("CHRONIC PANCREATITIS", TRV + " – epigastrium", marker="Right"); pan_base(a, t="hyper")
    a.tube([(70, 135), (120, 128), (160, 133), (220, 122), (275, 124)], 6, wall="hyper")
    for x in (95, 140, 190, 240):
        a.stone(x, 120, 4)
    a.arrow(160, 40, 160, 118, "Calcifications + dilated beaded duct")
    b = P("PSEUDOCYST", TRV + " – epigastrium", marker="Right")
    y = b.wall(); b.path(f"M-20,{y} L340,{y} L340,270 L-20,270 Z", "iso")
    b.cyst(165, 120, 70, 48, wall="hyper")
    b.dots([(150, 150), (170, 155), (185, 150), (160, 158)], 2, "hiiso")
    b.arrow(270, 40, 215, 88, "Well-defined collection")
    b.arrow(40, 225, 150, 155, "Dependent debris", anchor="start")
    F.append(fig("pan-chronic", ["pan-chronic-pancreatitis", "pan-pseudocyst"], "pancreas", "Chronic pancreatitis and pseudocyst", [a, b],
                 "Chronic pancreatitis: parenchymal/intraductal calcifications (with shadowing), irregular dilated main duct and atrophy. "
                 "Pseudocyst (≥4 weeks after acute interstitial pancreatitis): well-defined, encapsulated, usually anechoic collection, may contain debris."))

    # ---------- Spleen ----------
    def spleen(p, rx, ry, t="iso"):
        y = p.wall()
        p.path(f"M-20,{y} L340,{y} L340,270 L-20,270 Z", "hypo")
        p.path(f"M{160 - rx},{150} Q{160 - rx},{150 - ry * 1.3} {160},{150 - ry} Q{160 + rx},{150 - ry * 1.2} {160 + rx},{150} "
               f"Q{160 + rx * 0.7},{150 + ry * 0.9} {160},{150 + ry * 0.6} Q{160 - rx * 0.8},{150 + ry * 0.9} {160 - rx},{150} Z", t)
    a = P("NORMAL", "Coronal – left intercostal", marker="Head"); spleen(a, 80, 45)
    a.caliper(80, 150, 240, 150, "11 cm")
    b = P("SPLENOMEGALY", "Coronal – left intercostal", marker="Head"); spleen(b, 140, 62)
    b.caliper(22, 150, 298, 150, "16.5 cm")
    c = P("INFARCT", "Coronal – left intercostal", marker="Head"); spleen(c, 90, 50)
    c.path("M250,138 L200,150 L246,172 Z", "hypo")
    c.arrow(295, 70, 240, 148, "Wedge-shaped hypoechoic", anchor="end")
    F.append(fig("spleen", ["spl-splenomegaly", "spl-infarction"], "spleen", "Spleen: normal, splenomegaly, infarct", [a, b, c],
                 "Splenic length is measured in the long axis through the hilum (commonly quoted upper limit 12–13 cm in adults; varies with height and sex). "
                 "Infarcts are classically peripheral, wedge-shaped, hypoechoic areas with the base at the capsule and no colour flow.", cols=3))

    # ---------- Hydronephrosis grades ----------
    pans = []
    for i, lab in enumerate(("NORMAL", "MILD", "MODERATE", "SEVERE")):
        p = P(lab, LONG + " – kidney (coronal/oblique)")
        y = p.wall(); p.path(f"M-20,{y} L340,{y} L340,270 L-20,270 Z", "iso")
        kidney(p, 160, 140, 92, 46, rot=-8, hydro=[0, 1, 3, 4][i])
        pans.append(p)
    pans[1].arrow(160, 60, 160, 132, "Pelvic splitting")
    pans[2].arrow(270, 60, 205, 118, "Dilated calyces")
    pans[3].arrow(280, 60, 230, 118, "Thinned cortex", anchor="end")
    F.append(fig("hydro", ["kid-hydronephrosis"], "kidney", "Hydronephrosis – grading", pans,
                 "Mild: dilated renal pelvis ± minimal calyceal dilatation; moderate: dilated pelvis and calyces with preserved cortex; severe: "
                 "ballooned calyces with cortical thinning. Many centres now use the UTD classification (based on anteroposterior renal pelvic diameter, "
                 "calyceal dilatation, parenchymal thickness/appearance and ureter/bladder findings). A full bladder can cause mild physiological pelvic dilatation – re-scan after voiding.", cols=4))

    # ---------- Renal calculus + twinkling ----------
    a = P("B-MODE", LONG + " – kidney")
    y = a.wall(); a.path(f"M-20,{y} L340,{y} L340,270 L-20,270 Z", "iso")
    kidney(a, 160, 130, 95, 45, rot=-8)
    a.stone(175, 128, 8)
    a.arrow(270, 50, 182, 120, "Echogenic focus")
    a.arrow(280, 230, 190, 200, "Posterior shadow")
    b = P("COLOUR DOPPLER", LONG + " – kidney")
    y = b.wall(); b.path(f"M-20,{y} L340,{y} L340,270 L-20,270 Z", "iso")
    kidney(b, 160, 130, 95, 45, rot=-8)
    b.stone(175, 128, 8)
    for k in range(9):
        c = ["red", "blue", "yellow"][k % 3]
        b.color(f"M{171 + (k % 3) * 3},{136 + k * 7} h5 v6 h-5 Z", c, 0.95)
    b.arrow(280, 210, 182, 170, "Twinkling artefact")
    F.append(fig("renal-calculus", ["kid-renal-calculus"], "kidney", "Renal calculus and twinkling artefact", [a, b],
                 "A renal stone is an echogenic focus with posterior acoustic shadowing. On colour Doppler, a rough stone may show a rapidly changing mosaic "
                 "of colour behind it ('twinkling artefact'), which helps confirm small stones. Small stones (<3–5 mm) and ureteric stones may be missed; NCCT KUB is the reference standard."))

    # ---------- Renal cystic & solid ----------
    pans = []
    for lab in ("SIMPLE CYST", "ADPKD", "SOLID MASS (RCC)"):
        p = P(lab, LONG + " – kidney")
        y = p.wall(); p.path(f"M-20,{y} L340,{y} L340,270 L-20,270 Z", "iso")
        pans.append(p)
    kidney(pans[0], 150, 140, 90, 44, rot=-8); pans[0].cyst(222, 120, 26, 24)
    pans[0].arrow(290, 50, 236, 102, "Anechoic, thin wall", anchor="end")
    pans[1].ellipse(160, 140, 125, 70, "lowiso", stroke="#e0e0e0", sw=2)
    for (x, yy, r) in [(90, 120, 22), (140, 100, 18), (190, 110, 26), (240, 140, 20), (120, 165, 24), (175, 170, 18), (215, 180, 14), (70, 160, 13)]:
        pans[1].ellipse(x, yy, r, r * 0.85, "anechoic", stroke="#bdbdbd", sw=1)
    pans[1].arrow(160, 40, 160, 78, "Enlarged kidney, numerous cysts")
    kidney(pans[2], 140, 140, 90, 44, rot=-8)
    pans[2].mass(225, 135, 34, 30, "lowiso", irregular=True, seed=4)
    pans[2].color_tube([(205, 130), (228, 120), (245, 140)], 3, "red"); pans[2].color_tube([(215, 150), (235, 155)], 3, "blue")
    pans[2].arrow(300, 40, 245, 108, "Solid, vascular", anchor="end")
    F.append(fig("renal-masses", ["kid-renal-cyst", "kid-adpkd", "kid-rcc", "kid-renal-mass"], "kidney", "Renal cyst vs polycystic kidney vs solid mass", pans,
                 "Simple cyst: anechoic, imperceptible wall, posterior enhancement (benign, no follow-up). ADPKD: bilaterally enlarged kidneys replaced by numerous cysts. "
                 "Solid mass with internal vascularity: suspicious for renal cell carcinoma – characterise with CECT/MRI (Bosniak classification of cystic masses is CT/MRI-based).", cols=3))

    # ---------- Medical renal disease ----------
    a = P("NORMAL", LONG + " – right kidney with liver")
    y = a.wall(); a.path(f"M-20,{y} L340,{y} L340,270 L-20,270 Z", "iso")
    kidney(a, 190, 150, 92, 42, rot=-12, cortex="lowiso")
    a.arrow(50, 60, 120, 120, "Cortex less echogenic than liver", anchor="start")
    a.caliper(105, 168, 278, 128, "10.5 cm")
    b = P("CKD", LONG + " – right kidney with liver")
    y = b.wall(); b.path(f"M-20,{y} L340,{y} L340,270 L-20,270 Z", "iso")
    kidney(b, 190, 150, 92, 42, rot=-12, cortex="hyper", small=0.68, pyramids=False, thin=True, sinus="bright")
    b.arrow(50, 60, 150, 135, "Cortex brighter than liver", anchor="start")
    b.arrow(290, 220, 225, 165, "Small, thin cortex, CMD lost", anchor="end")
    b.caliper(130, 168, 250, 140, "7.6 cm")
    F.append(fig("ckd", ["kid-ckd", "kid-increased-cortical-echogenicity", "kid-renal-cortical-echogenicity"], "kidney", "Medical renal disease / chronic kidney disease", [a, b],
                 "Normal renal cortex is iso- or hypoechoic to liver with preserved corticomedullary differentiation (CMD). In medical renal disease the cortex "
                 "becomes brighter than liver; chronic disease adds small kidneys, cortical thinning and loss of CMD. Echogenicity does not identify the cause – biopsy may be needed."))

    # ---------- Bladder ----------
    pans = []
    for lab in ("NORMAL", "CALCULUS", "TUMOUR", "PROSTATE (IPP)"):
        p = P(lab, TRV + " – pelvis" if lab != "PROSTATE (IPP)" else LONG + " – pelvis", marker="Right" if lab != "PROSTATE (IPP)" else "Head")
        y = p.wall(); p.path(f"M-20,{y} L340,{y} L340,270 L-20,270 Z", "iso")
        bladder(p, 160, 115, 190, 120, 45)
        p.enhance(160, 170, 170, 0.22)
        pans.append(p)
    pans[0].arrow(270, 60, 230, 70, "Wall ≤3 mm (distended)", anchor="end")
    pans[1].stone(170, 168, 10); pans[1].arrow(270, 100, 180, 158, "Mobile shadowing stone", anchor="end")
    pans[2].mass(110, 160, 26, 18, "lowiso", irregular=True, seed=3)
    pans[2].color_tube([(100, 172), (110, 155), (118, 165)], 3, "red")
    pans[2].arrow(260, 110, 130, 155, "Fixed, vascular mass", anchor="end")
    pans[3].mass(170, 182, 50, 30, "lowiso"); pans[3].mass(170, 158, 26, 16, "lowiso")
    pans[3].arrow(270, 90, 190, 152, "Intravesical prostatic protrusion", anchor="end")
    F.append(fig("bladder", ["uri-bladder-calculus", "uri-bladder-tumour", "mal-bph"], "kidney", "Urinary bladder: stone vs tumour vs prostatic protrusion", pans,
                 "A bladder stone is echogenic, shadowing and moves to the dependent part with change in position. A tumour is fixed to the wall, does not shadow and may "
                 "show internal vascularity on colour Doppler (cystoscopy is the reference test). An enlarged median lobe of prostate may protrude into the bladder base (IPP).", cols=4))

    # ---------- Appendicitis ----------
    def rif(p):
        y = p.wall(y0=6, skin=4, fat=14, muscle=16)
        p.path(f"M-20,{y} L340,{y} L340,270 L-20,270 Z", "hiiso")
        p.line([(-20, 200), (340, 190)], "bright", 3)
        return y
    a = Panel("linear", plane="Transverse – right iliac fossa", marker="Right", label="NORMAL", depth_cm=5)
    rif(a); a.ellipse(160, 120, 18, 16, "hypo", stroke="#d8d8d8", sw=2); a.ellipse(160, 120, 6, 5, "hyper")
    a.caliper(142, 120, 178, 120, "5 mm, compressible")
    b = Panel("linear", plane="Transverse – right iliac fossa", marker="Right", label="APPENDICITIS", depth_cm=5)
    rif(b)
    b.ellipse(160, 120, 58, 56, "hyper")
    b.ellipse(160, 120, 34, 32, "hypo", stroke="#e6e6e6", sw=2.5); b.ellipse(160, 120, 20, 18, "anechoic"); b.ellipse(160, 120, 24, 22, "none", stroke="#9a9a9a", sw=3)
    b.stone(160, 125, 7)
    b.caliper(126, 82, 194, 82, "10 mm, non-compressible")
    b.arrow(280, 60, 210, 100, "Inflamed fat", anchor="end")
    b.arrow(40, 210, 155, 130, "Appendicolith", anchor="start")
    F.append(fig("appendix", ["gi-appendicitis"], "gi", "Acute appendicitis (graded-compression)", [a, b],
                 "With graded compression, a normal appendix is a compressible blind-ending tube ≤6 mm outer diameter. Appendicitis: non-compressible tube >6 mm, "
                 "'target' appearance in transverse section, ± shadowing appendicolith, echogenic inflamed periappendiceal fat and hyperaemia on colour Doppler. "
                 "Non-visualisation of the appendix does not exclude appendicitis."))

    # ---------- Intussusception ----------
    def bowel_bg(p):
        y = p.wall(); p.path(f"M-20,{y} L340,{y} L340,270 L-20,270 Z", "hiiso")
    a = P("TRANSVERSE", "Transverse – right abdomen (child)", probe="linear", marker="Right"); bowel_bg(a)
    for r, t in [(62, "hypo"), (46, "hyper"), (34, "hypo"), (20, "hyper"), (11, "hypo")]:
        a.ellipse(160, 125, r, r * 0.95, t)
    a.arrow(270, 40, 210, 90, "Target / doughnut sign")
    b = P("LONGITUDINAL", "Longitudinal – right abdomen (child)", probe="linear", marker="Head"); bowel_bg(b)
    b.path("M40,95 Q160,70 285,95 L285,160 Q160,185 40,160 Z", "hypo")
    b.path("M60,118 Q160,105 270,118 L270,138 Q160,150 60,138 Z", "hyper")
    b.arrow(160, 40, 160, 80, "Pseudokidney (sandwich) sign")
    F.append(fig("intuss", ["gi-intussusception"], "gi", "Intussusception", [a, b],
                 "Transverse: concentric alternating hypo- and hyperechoic rings (target/doughnut sign; 'crescent-in-doughnut' with trapped mesenteric fat). "
                 "Longitudinal: 'pseudokidney' or 'sandwich' appearance. Ileocolic type in children is usually >2.5 cm in diameter and in the right abdomen; "
                 "colour Doppler, trapped fluid and lead points are assessed before reduction."))

    # ---------- Pyloric stenosis ----------
    a = P("NORMAL", "Longitudinal – pylorus (infant)", probe="linear", marker="Head"); bowel_bg(a)
    a.path("M40,110 L280,110 L280,128 L40,128 Z", "hypo"); a.path("M40,116 L280,116 L280,122 L40,122 Z", "hyper")
    a.caliper(160, 110, 160, 116, "wall 2 mm")
    b = P("HPS", "Longitudinal – pylorus (infant)", probe="linear", marker="Head"); bowel_bg(b)
    b.path("M50,80 L270,80 L270,165 L50,165 Z", "hypo"); b.path("M50,114 L270,114 L270,131 L50,131 Z", "hyper")
    b.caliper(140, 80, 140, 112, "≥3 mm"); b.caliper(50, 175, 270, 175, "length ≥15–17 mm")
    b.arrow(290, 40, 260, 86, "Thick muscle", anchor="end")
    F.append(fig("pyloric", ["gi-pyloric-stenosis"], "gi", "Hypertrophic pyloric stenosis", [a, b],
                 "Commonly used criteria: single-wall muscle thickness ≥3 mm and pyloric channel length ≥15–17 mm, with failure of the canal to open and gastric contents not passing "
                 "during real-time observation. Measurements are taken in the longitudinal plane; the transverse view shows the 'target/doughnut' muscle ring."))

    # ---------- Bowel obstruction ----------
    a = P("NORMAL", TRV + " – mid abdomen", marker="Right"); bowel_bg(a)
    for (x, yy) in [(90, 110), (170, 100), (240, 140), (130, 170)]:
        a.ellipse(x, yy, 18, 12, "hyper", stroke="#5a5a5a", sw=3)
    a.arrow(160, 230, 135, 182, "Collapsed loops")
    b = P("OBSTRUCTION", LONG + " – mid abdomen")
    bowel_bg(b)
    b.path("M30,80 L290,80 L290,150 L30,150 Z", "anechoic", stroke="hyper", sw=3)
    for x in range(40, 290, 16):
        b.line([(x, 82), (x, 104)], "hyper", 3); b.line([(x + 6, 148), (x + 6, 126)], "hyper", 3)
    b.dots([(120, 120), (200, 118), (160, 130)], 2, "hiiso")
    b.caliper(160, 82, 160, 148, ">3 cm")
    b.arrow(160, 200, 160, 152, "Keyboard sign (valvulae)")
    F.append(fig("sbo", ["gi-intestinal-obstruction"], "gi", "Small-bowel obstruction", [a, b],
                 "Fluid-filled small-bowel loops >2.5–3 cm with prominent valvulae conniventes ('keyboard' or 'piano-key' sign) and to-and-fro or absent peristalsis "
                 "suggest obstruction. The transition point and cause are usually defined by CT. (The 'stepladder' air–fluid level pattern is an X-ray sign.)"))

    # ---------- Morison pouch / ascites ----------
    a = P("NORMAL", "Coronal – RUQ (hepatorenal space)")
    y = a.wall(); a.path(f"M-20,{y} L340,{y} L340,270 L-20,270 Z", "iso")
    kidney(a, 205, 165, 85, 38, rot=-20)
    a.line([(110, 205), (160, 150), (230, 110), (300, 92)], "bright", 2)
    a.arrow(60, 70, 170, 140, "Liver–kidney interface", anchor="start")
    b = P("FREE FLUID", "Coronal – RUQ (hepatorenal space)")
    y = b.wall(); b.path(f"M-20,{y} L340,{y} L340,270 L-20,270 Z", "iso")
    kidney(b, 210, 172, 85, 38, rot=-20)
    b.path("M100,212 L160,150 L230,108 L310,88 L314,98 L236,122 L166,164 L112,222 Z", "anechoic")
    b.arrow(60, 60, 170, 152, "Anechoic stripe in Morison's pouch", anchor="start")
    c = P("ASCITES", TRV + " – lower abdomen", marker="Right")
    y = c.wall(); c.path(f"M-20,{y} L340,{y} L340,270 L-20,270 Z", "anechoic")
    for (x, yy) in [(120, 170), (180, 185), (230, 165), (150, 210)]:
        c.ellipse(x, yy, 26, 16, "hyper", stroke="#666", sw=3)
    c.line([(150, 160), (170, 110)], "hiiso", 3)
    c.arrow(270, 60, 200, 100, "Anechoic free fluid")
    c.arrow(40, 230, 110, 180, "Floating bowel loops", anchor="start")
    F.append(fig("fluid", ["per-hemoperitoneum", "per-ascites"], "gi", "Free intraperitoneal fluid: FAST and ascites", [a, b, c],
                 "Morison's pouch (hepatorenal recess) is the most dependent part of the upper abdomen in a supine patient – free fluid first appears here as an anechoic stripe. "
                 "USG cannot reliably tell blood from ascites; clotted blood may be echogenic. Large ascites surrounds floating bowel loops.", cols=3))

    # ---------- Hernia ----------
    def wall_def(p, valsalva=False):
        p.path("M-20,-20 L340,-20 L340,270 L-20,270 Z", "hypo")
        p.line([(-20, 10), (340, 10)], "hyper", 6)
        p.path("M-20,40 L120,40 L120,62 L-20,62 Z", "lowiso"); p.path("M200,40 L340,40 L340,62 L200,62 Z", "lowiso")
        p.path("M-20,180 L340,180 L340,270 L-20,270 Z", "hiiso")
        if valsalva:
            p.path("M120,62 Q160,190 200,62 Q190,20 160,22 Q130,20 120,62 Z", "hiiso")
            p.ellipse(160, 50, 18, 14, "hyper", stroke="#555", sw=3)
        else:
            p.path("M120,62 Q160,120 200,62 Z", "hiiso")
    a = Panel("linear", plane="Transverse – umbilicus, at rest", marker="Right", label="REST"); wall_def(a)
    a.arrow(160, 230, 160, 90, "Fascial defect")
    b = Panel("linear", plane="Transverse – umbilicus, Valsalva", marker="Right", label="VALSALVA"); wall_def(b, True)
    b.arrow(260, 120, 175, 50, "Bowel/omentum herniates", anchor="end")
    F.append(fig("hernia", ["aw-umbilical-hernia", "aw-abdominal-wall-hernia", "aw-inguinal-hernia"], "gi", "Abdominal wall hernia – dynamic scanning", [a, b],
                 "Dynamic USG with Valsalva or standing shows the fascial defect, its size, the content (fat/bowel) and reducibility. Bowel content with no peristalsis, "
                 "fluid in the sac and a non-reducible sac suggest incarceration; strangulation is a clinical/surgical emergency."))
    return F
