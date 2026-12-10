"""Schematic figures: vascular, thyroid/neck, breast, MSK, chest/POCUS."""
import math
from sono import Panel
from figkit import fig, ribs


def L(label, plane, marker="Head", depth=4):
    return Panel("linear", plane=plane, marker=marker, label=label, depth_cm=depth)


def C(label, plane, marker="Head", depth=14, probe="curvi"):
    return Panel(probe, plane=plane, marker=marker, label=label, depth_cm=depth)


def soft(p, t="hypo"):
    p.path("M-20,-20 L340,-20 L340,270 L-20,270 Z", t)
    p.line([(-20, 9), (340, 9)], "hyper", 4)


def mmode(label, kind):
    """Rectangular M-mode strip for lung (seashore vs barcode)."""
    p = Panel("linear", plane="M-mode through pleural line", marker="", label=label)
    p.path("M-20,-20 L340,-20 L340,270 L-20,270 Z", "#000")
    for k in range(6):
        y = 14 + k * 9
        p.line([(-20, y), (340, y)], "hiiso", 2)
    p.line([(-20, 75), (340, 75)], "bright", 4)
    if kind == "seashore":
        p.path("M-20,80 L340,80 L340,270 L-20,270 Z", "iso")
    else:
        for k in range(20):
            y = 82 + k * 9
            p.line([(-20, y), (340, y)], "hiiso", 2)
    return p


def build():
    F = []
    # ---------- DVT compression ----------
    def vessels(p, compress, clot):
        soft(p)
        p.ellipse(200, 120, 22, 22, "anechoic", stroke="#e6e6e6", sw=3)  # artery
        if compress and not clot:
            p.line([(100, 128), (160, 128)], "hyper", 3)
        else:
            p.ellipse(130, 125, 34, 30, "lowiso" if clot else "anechoic", stroke="#cfcfcf", sw=2)
        p.text(200, 165, "A", size=11); p.text(130, 175, "V", size=11)
        if compress:
            p.raw('<path d="M160,0 L160,26 M150,16 L160,28 L170,16" stroke="#ffd400" stroke-width="3" fill="none"/>', crisp=True)
    pans = [L("NORMAL – NO COMP.", "Transverse – common femoral vessels", "Right"),
            L("NORMAL – COMPRESSED", "Transverse – common femoral vessels", "Right"),
            L("DVT – NO COMP.", "Transverse – common femoral vessels", "Right"),
            L("DVT – COMPRESSED", "Transverse – common femoral vessels", "Right")]
    vessels(pans[0], False, False); vessels(pans[1], True, False); vessels(pans[2], False, True); vessels(pans[3], True, True)
    pans[1].arrow(60, 220, 120, 132, "Vein fully collapses", anchor="start")
    pans[3].arrow(60, 225, 112, 150, "Non-compressible, echogenic clot", anchor="start")
    F.append(fig("dvt", ["vas-dvt"], "vascular", "Deep vein thrombosis – compression ultrasound", pans,
                 "Gentle transducer pressure in the transverse plane completely collapses a normal vein (artery stays round). Failure of complete compression is the primary criterion "
                 "for DVT; acute thrombus may be nearly anechoic, so compressibility – not visibility of clot – is the key test. Colour/spectral Doppler support (absent flow, loss of phasicity).", cols=4))

    # ---------- AAA ----------
    a = C("NORMAL", "Transverse – abdominal aorta", "Right"); a.wall(); a.path("M-20,40 L340,40 L340,270 L-20,270 Z", "iso")
    a.ellipse(160, 160, 22, 22, "anechoic", stroke="#e0e0e0", sw=2.5); a.caliper(138, 160, 182, 160, "1.9 cm")
    a.ellipse(160, 205, 22, 10, "bright"); a.shadow(160, 212, 40)
    b = C("AAA", "Transverse – abdominal aorta", "Right"); b.wall(); b.path("M-20,40 L340,40 L340,270 L-20,270 Z", "iso")
    b.ellipse(160, 140, 72, 66, "lowiso", stroke="#e0e0e0", sw=3); b.ellipse(150, 135, 44, 40, "anechoic")
    b.caliper(88, 140, 232, 140, "5.4 cm (outer–outer)")
    b.arrow(290, 230, 205, 175, "Mural thrombus", anchor="end")
    F.append(fig("aaa", ["vas-aaa", "vas-aneurysm"], "vascular", "Abdominal aortic aneurysm", [a, b],
                 "AAA: infrarenal aortic diameter ≥3.0 cm (outer-to-outer wall, perpendicular to the long axis). Record maximum diameter, extent and mural thrombus. "
                 "USG is the screening and surveillance test; rupture and pre-operative planning need CT angiography."))

    # ---------- Pseudoaneurysm ----------
    a = L("PSEUDOANEURYSM", "Groin – colour Doppler (post-catheterisation)", "Head"); soft(a)
    a.tube([(-20, 190), (340, 190)], 24, wall="bright", wall_w=2); a.color_tube([(-20, 190), (340, 190)], 20, "red")
    a.ellipse(160, 95, 54, 46, "anechoic", stroke="#d0d0d0", sw=2)
    a.color("M160,95 L160,49 A54,46 0 0 1 160,141 Z", "red"); a.color("M160,95 L160,141 A54,46 0 0 1 160,49 Z", "blue")
    a.tube([(160, 141), (160, 178)], 6, wall=None); a.color_tube([(160, 143), (160, 178)], 6, "yellow")
    a.arrow(290, 40, 205, 80, "Yin-yang swirling flow", anchor="end")
    a.arrow(40, 225, 155, 162, "Neck: to-and-fro waveform", anchor="start")
    F.append(fig("pseudoaneurysm", ["vas-pseudoaneurysm"], "vascular", "Femoral pseudoaneurysm", [a],
                 "A perivascular sac communicating with the artery through a neck. Colour Doppler shows swirling 'yin-yang' flow in the sac; spectral Doppler in the neck shows the "
                 "characteristic to-and-fro waveform (forward flow in systole, reverse in diastole).", cols=2))

    # ---------- Carotid ----------
    a = L("NORMAL", "Longitudinal – carotid bifurcation (colour)", "Head"); soft(a)
    a.tube([(-20, 140), (150, 140), (340, 100)], 30, wall="bright", wall_w=2); a.color_tube([(-20, 140), (150, 140), (340, 100)], 26, "red")
    b = L("STENOSIS", "Longitudinal – ICA origin (colour)", "Head"); soft(b)
    b.tube([(-20, 140), (150, 140), (340, 100)], 30, wall="bright", wall_w=2)
    b.color_tube([(-20, 140), (120, 140)], 26, "red")
    b.path("M130,124 Q175,118 215,124 L210,134 Q172,128 135,134 Z", "hyper"); b.shadow(175, 128, 30, 0.6)
    b.color_tube([(130, 146), (200, 136)], 10, "yellow"); b.color_tube([(200, 136), (340, 103)], 26, "#ff7a1a")
    b.arrow(290, 40, 180, 121, "Calcified plaque", anchor="end")
    b.arrow(60, 225, 165, 146, "Aliasing jet – high PSV", anchor="start")
    F.append(fig("carotid", ["vas-carotid-stenosis"], "vascular", "Carotid artery stenosis", [a, b],
                 "Grey-scale shows plaque; colour shows the narrowed lumen with aliasing at the jet; spectral Doppler grades severity (SRU 2003: ICA PSV <125 cm/s = <50%; "
                 "125–230 cm/s = 50–69%; >230 cm/s = ≥70%; near-occlusion may show a 'string' of flow with variable velocities)."))

    # ---------- Thyroid ----------
    def neck(p, lobe_t="hiiso", r_lobe=None):
        soft(p, "hypo")
        p.path("M-20,9 L340,9 L340,40 L-20,40 Z", "lowiso")
        p.path("M-20,40 Q160,30 340,40 L340,52 Q160,45 -20,52 Z", "hypo")
        p.ellipse(160, 135, 34, 34, "anechoic"); p.path("M126,120 A34,34 0 0 1 194,120", "none", stroke="bright", sw=4)
        p.shadow(160, 125, 60, 0.9)
        p.path("M126,90 Q160,72 194,90 L196,100 Q160,86 124,100 Z", lobe_t)
        p.path("M124,92 Q60,70 40,110 Q40,160 100,170 Q128,150 126,100 Z", lobe_t)
        p.path("M196,92 Q260,70 280,110 Q280,160 220,170 Q192,150 194,100 Z", r_lobe or lobe_t)
        p.ellipse(18, 140, 18, 18, "anechoic", stroke="#d0d0d0"); p.ellipse(302, 140, 18, 18, "anechoic", stroke="#d0d0d0")
    a = L("NORMAL", "Transverse – thyroid at isthmus", "Right"); neck(a)
    a.text(160, 140, "Trachea", size=9); a.text(18, 175, "CCA", size=9); a.text(302, 175, "CCA", size=9)
    a.arrow(160, 238, 160, 92, "Isthmus")
    a.arrow(60, 230, 80, 140, "Right lobe", anchor="start")
    b = L("BENIGN NODULE", "Transverse – left lobe", "Right"); neck(b)
    b.ellipse(240, 125, 30, 24, "anechoic", stroke="#e0e0e0")
    for k in range(8):
        b.ellipse(225 + (k * 13) % 30, 115 + (k * 7) % 20, 6, 5, "hyper")
    b.comet(250, 112, 14, 3)
    b.arrow(290, 225, 245, 145, "Spongiform / comet-tail (TR1–2)", anchor="end")
    c = L("SUSPICIOUS", "Transverse – left lobe", "Right"); neck(c)
    c.mass(240, 122, 20, 30, "hypo", irregular=True, seed=5)
    c.dots([(235, 112), (245, 125), (238, 134), (248, 108)], 1.4, "bright")
    c.arrow(300, 225, 245, 150, "Hypoechoic, taller-than-wide, microcalcifications", anchor="end")
    F.append(fig("thyroid", ["thy-nodule", "thy-papillary-ca"], "neck", "Thyroid: normal, benign-appearing and suspicious nodules", [a, b, c],
                 "ACR TI-RADS scores composition, echogenicity, shape, margin and echogenic foci. Purely cystic and spongiform nodules are benign-appearing (TR1). Solid, markedly hypoechoic, "
                 "taller-than-wide nodules with irregular margins and punctate echogenic foci (microcalcifications) are highly suspicious (TR5) – FNA by size threshold.", cols=3))

    # ---------- Lymph node ----------
    a = L("BENIGN NODE", "Longitudinal – level II neck", "Head"); soft(a)
    a.ellipse(160, 120, 80, 32, "hypo", stroke="#cfcfcf"); a.path("M110,120 Q160,105 210,120 Q160,135 110,120 Z", "hyper")
    a.color_tube([(60, 122), (110, 120), (160, 118)], 3, "red")
    a.arrow(160, 230, 160, 130, "Oval, echogenic fatty hilum, hilar vessels")
    b = L("SUSPICIOUS NODE", "Longitudinal – level II neck", "Head"); soft(b)
    b.ellipse(160, 120, 52, 46, "hypo", stroke="#cfcfcf"); b.ellipse(175, 112, 14, 12, "anechoic")
    b.dots([(140, 130), (148, 112)], 1.6, "bright")
    b.color_tube([(110, 110), (125, 90)], 3, "red"); b.color_tube([(205, 130), (190, 158)], 3, "red")
    b.arrow(290, 225, 190, 140, "Round, lost hilum, necrosis, peripheral flow", anchor="end")
    F.append(fig("node", ["neck-lymphadenopathy"], "neck", "Cervical lymph node: benign vs suspicious features", [a, b],
                 "Benign/reactive: oval (long-to-short axis ratio >2), echogenic fatty hilum, hilar vascularity. Suspicious: round shape, loss of hilum, cystic necrosis, microcalcification "
                 "(papillary carcinoma), peripheral/chaotic vascularity, matting (tuberculosis). FNAC/biopsy is required for a tissue diagnosis."))

    # ---------- Breast ----------
    def breast(p):
        soft(p, "hypo")
        p.path("M-20,50 Q80,40 160,58 Q240,40 340,52 L340,180 Q160,170 -20,182 Z", "hiiso")
        p.path("M-20,195 L340,195 L340,270 L-20,270 Z", "lowiso")
        for x in (40, 120, 220, 290):
            p.line([(x, 12), (x + 16, 50)], "hyper", 1.2)
    pans = [L(lab, "Radial / antiradial – breast", "Head") for lab in ("CYST", "FIBROADENOMA", "CARCINOMA")]
    for p in pans:
        breast(p)
    pans[0].cyst(160, 115, 42, 30); pans[0].arrow(280, 30, 195, 98, "Anechoic, enhancement", anchor="end")
    pans[1].mass(160, 115, 56, 28, "hypo"); pans[1].mass(160, 115, 52, 25, "lowiso")
    pans[1].arrow(280, 30, 200, 100, "Oval, parallel, circumscribed", anchor="end")
    pans[2].mass(160, 112, 26, 42, "hypo", irregular=True, seed=7)
    for a in range(0, 360, 40):
        r = math.radians(a)
        pans[2].line([(160 + 26 * math.cos(r), 112 + 40 * math.sin(r)), (160 + 44 * math.cos(r), 112 + 62 * math.sin(r))], "hypo", 2)
    pans[2].shadow(160, 150, 46, 0.75)
    pans[2].arrow(290, 30, 186, 96, "Taller-than-wide, spiculated", anchor="end")
    pans[2].arrow(60, 230, 150, 200, "Posterior shadowing", anchor="start")
    F.append(fig("breast", ["br-carcinoma", "br-fibroadenoma", "br-cyst"], "breast", "Breast: cyst vs fibroadenoma vs carcinoma (BI-RADS descriptors)", pans,
                 "Simple cyst: anechoic, circumscribed, posterior enhancement (BI-RADS 2). Fibroadenoma: oval, parallel ('wider-than-tall'), circumscribed, homogeneous (often BI-RADS 3 in young women). "
                 "Carcinoma: irregular, not-parallel ('taller-than-wide'), spiculated/angular margins, echogenic halo, posterior shadowing (BI-RADS 4–5 → core biopsy).", cols=3))

    # ---------- Baker cyst ----------
    a = L("BAKER CYST", "Transverse – posteromedial popliteal fossa", "Medial", depth=5); soft(a, "lowiso")
    a.path("M10,60 Q60,40 120,70 L120,200 Q60,210 10,190 Z", "iso")
    a.path("M300,80 Q250,60 200,90 L200,200 Q250,215 300,200 Z", "iso")
    a.path("M120,90 Q160,40 260,60 Q300,120 250,190 Q160,215 120,170 Q140,140 120,120 Z", "anechoic", stroke="hyper", sw=1.5)
    a.tube([(118, 120), (132, 140)], 8, wall=None)
    a.text(60, 135, "Semimembranosus", size=9); a.text(255, 140, "Med. gastrocnemius", size=9)
    a.arrow(160, 236, 127, 132, "Neck between tendon & muscle")
    F.append(fig("baker", ["msk-bakers-cyst"], "msk", "Baker's (popliteal) cyst", [a],
                 "Diagnostic feature: a fluid collection whose neck communicates with the knee joint between the medial head of gastrocnemius and the semimembranosus tendon. "
                 "A ruptured cyst (fluid tracking into the calf) can mimic DVT clinically – always check the veins.", cols=2))

    # ---------- Rotator cuff ----------
    def shoulder(p, tear):
        soft(p, "lowiso")
        p.path("M-20,30 L340,30 L340,52 L-20,52 Z", "hypo")
        p.line([(-20, 56), (340, 56)], "bright", 2)
        if not tear:
            p.path("M-20,58 Q160,50 300,120 L300,150 Q160,110 -20,110 Z", "hiiso")
        else:
            p.path("M-20,58 Q60,56 110,70 L110,110 L-20,110 Z", "hiiso")
            p.path("M110,70 L190,80 L190,118 L110,110 Z", "anechoic")
            p.path("M190,80 Q250,95 300,120 L300,150 Q250,120 190,118 Z", "hiiso")
        p.path("M-20,112 Q160,120 340,160 L340,270 L-20,270 Z", "#000")
        p.line([(-20, 112), (160, 122), (340, 162)], "bright", 4)
    a = L("NORMAL", "Long axis – supraspinatus", "Prox.", depth=4); shoulder(a, False)
    a.arrow(160, 30 + 200, 160, 120, "Humeral head cortex")
    a.arrow(270, 40, 220, 100, "Convex echogenic tendon", anchor="end")
    b = L("FULL-THICKNESS TEAR", "Long axis – supraspinatus", "Prox.", depth=4); shoulder(b, True)
    b.arrow(270, 40, 175, 92, "Fluid-filled gap, bursa to cartilage", anchor="end")
    F.append(fig("cuff", ["msk-rotator-cuff-tear"], "msk", "Supraspinatus tendon tear", [a, b],
                 "Full-thickness tear: hypo-/anechoic defect extending from the bursal to the articular surface, loss of the normal superior convexity, 'cartilage interface sign'. "
                 "Partial tears involve only one surface. Anisotropy (an artefactually hypoechoic tendon when the beam is not perpendicular) must not be mistaken for a tear."))

    # ---------- Lung A/B lines ----------
    def lung(p):
        soft(p, "hypo")
        ribs(p, [70, 250], 40, 16)
        p.line([(86, 62), (234, 62)], "bright", 3)
    a = L("A-LINES (NORMAL)", "Longitudinal – anterior chest, intercostal", "Head", depth=8); lung(a)
    for y in (122, 182, 242):
        a.line([(86, y), (234, y)], "hiiso", 2.5)
    a.arrow(300, 225, 210, 182, "Repeated horizontal A-lines", anchor="end")
    a.arrow(160, 20, 160, 58, "Pleural line (sliding)")
    b = L("B-LINES", "Longitudinal – anterior chest, intercostal", "Head", depth=8); lung(b)
    for x in (110, 150, 185, 215):
        b.bline(x, 62)
    b.arrow(300, 225, 220, 190, "≥3 vertical B-lines / space", anchor="end")
    F.append(fig("lung-ab", ["ch-pulmonary-oedema", "ch-pneumothorax"], "chest", "Lung ultrasound: A-lines vs B-lines", [a, b],
                 "A-lines: horizontal reverberations of the pleural line – seen in normal aerated lung (and in pneumothorax). B-lines: laser-like vertical hyperechoic artefacts from the pleural "
                 "line to the bottom of the screen, moving with sliding, erasing A-lines. ≥3 per intercostal space = interstitial syndrome; bilateral diffuse B-lines suggest cardiogenic pulmonary oedema."))

    a = mmode("SEASHORE (NORMAL)", "seashore"); a.arrow(160, 230, 160, 150, "Granular 'sand' = lung sliding")
    b = mmode("BARCODE (PNEUMOTHORAX)", "barcode"); b.arrow(160, 236, 160, 160, "Horizontal lines throughout")
    F.append(fig("mmode", ["ch-pneumothorax"], "chest", "M-mode: seashore sign vs barcode (stratosphere) sign", [a, b],
                 "With normal lung sliding, M-mode shows horizontal 'waves' above the pleural line and granular 'sand' below (seashore sign). In pneumothorax, sliding is absent and the pattern "
                 "below the pleural line is also horizontal lines (barcode/stratosphere sign). The 'lung point' (where sliding and no-sliding alternate) is specific for pneumothorax."))

    # ---------- Pleural effusion ----------
    a = C("NORMAL", "Coronal – right flank (costophrenic)", "Head"); a.wall()
    a.path("M-20,40 L340,40 L340,270 L-20,270 Z", "iso")
    a.line([(-20, 130), (160, 100), (340, 120)], "bright", 4)
    a.path("M-20,40 L340,40 L340,120 L160,100 L-20,130 Z", "hiiso")
    a.ellipse(30, 200, 14, 40, "bright"); a.shadow(30, 200, 26)
    a.arrow(270, 60, 200, 80, "Mirror image (no effusion)", anchor="end")
    b = C("PLEURAL EFFUSION", "Coronal – right flank (costophrenic)", "Head"); b.wall()
    b.path("M-20,40 L340,40 L340,270 L-20,270 Z", "iso")
    b.path("M-20,40 L340,40 L340,120 L160,100 L-20,130 Z", "anechoic")
    b.line([(-20, 130), (160, 100), (340, 120)], "bright", 4)
    b.path("M180,40 Q230,60 250,95 L235,98 Q210,70 175,52 Z", "hiiso")
    b.ellipse(30, 200, 14, 40, "bright"); b.ellipse(30, 80, 12, 28, "bright")
    b.arrow(120, 60, 100, 90, "Anechoic effusion", anchor="start")
    b.arrow(80, 230, 36, 90, "Spine sign", anchor="start")
    b.arrow(300, 40, 230, 72, "Compressed lung", anchor="end")
    F.append(fig("effusion", ["ch-pleural-effusion"], "chest", "Pleural effusion", [a, b],
                 "Anechoic (or complex) fluid above the diaphragm. 'Spine sign': the thoracic spine becomes visible above the diaphragm because fluid transmits sound (normally the air-filled lung hides it "
                 "and a mirror image of the liver is seen). Septations, echoes or pleural thickening suggest an exudate/empyema; an anechoic effusion may be either transudate or exudate."))

    # ---------- Pericardial effusion ----------
    a = C("PERICARDIAL EFFUSION", "Subcostal 4-chamber", "Left", probe="phased", depth=16)
    a.bg("hypo")
    a.path("M-20,-20 L340,-20 L340,60 L-20,95 Z", "iso")
    a.ellipse(170, 160, 118, 72, "anechoic", stroke="bright", sw=3)
    a.ellipse(170, 160, 98, 56, "lowiso")
    a.path("M170,104 L170,216 M80,160 L260,160", "none", stroke="hiiso", sw=5)
    for (x, y) in [(125, 135), (215, 135), (125, 188), (215, 188)]:
        a.ellipse(x, y, 32, 20, "anechoic")
    a.text(125, 139, "RV", size=9); a.text(215, 139, "LV", size=9); a.text(125, 192, "RA", size=9); a.text(215, 192, "LA", size=9)
    a.arrow(40, 40, 80, 120, "Liver", anchor="start")
    a.arrow(295, 236, 260, 205, "Anechoic pericardial fluid", anchor="end")
    F.append(fig("pericardial", ["ch-pericardial-effusion", "ch-tamponade"], "chest", "Pericardial effusion (subcostal view)", [a],
                 "Anechoic space between the parietal pericardium and the heart. Commonly graded by end-diastolic width: small <10 mm, moderate 10–20 mm, large >20 mm. Tamponade is a clinical "
                 "diagnosis supported by echo signs: right atrial systolic collapse, right ventricular diastolic collapse, plethoric IVC and exaggerated respiratory variation of mitral/tricuspid inflow.", cols=2))
    return F
