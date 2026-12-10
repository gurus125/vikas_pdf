"""Schematic figures: scrotum/prostate, gynaecology, obstetrics."""
import math
from sono import Panel
from figkit import fig, testis, uterus_sag, ovary, bladder

LONG = "Longitudinal (sagittal)"
TRV = "Transverse (axial)"


def L(label, plane, marker="Head", depth=5):
    return Panel("linear", plane=plane, marker=marker, label=label, depth_cm=depth)


def C(label, plane, marker="Head", depth=14):
    return Panel("curvi", plane=plane, marker=marker, label=label, depth_cm=depth)


def soft(p, t="hypo"):
    p.path("M-20,-20 L340,-20 L340,270 L-20,270 Z", t)
    p.line([(-20, 9), (340, 9)], "hyper", 4)


def pelvis_bg(p):
    y = p.wall()
    p.path(f"M-20,{y} L340,{y} L340,270 L-20,270 Z", "iso")
    return y


def build():
    F = []
    # ---------- Hydrocele ----------
    a = L("NORMAL", LONG + " – testis"); soft(a); testis(a)
    a.ellipse(262, 96, 24, 18, "iso")
    a.arrow(275, 220, 200, 150, "Homogeneous testis")
    a.arrow(300, 40, 268, 82, "Epididymal head", anchor="end")
    b = L("HYDROCELE", LONG + " – testis"); soft(b)
    b.ellipse(160, 125, 145, 100, "anechoic", stroke="#d0d0d0", sw=2)
    testis(b, 170, 160, 75, 45)
    b.arrow(60, 40, 110, 70, "Anechoic fluid around testis", anchor="start")
    F.append(fig("hydrocele", ["mal-hydrocele"], "male", "Hydrocele", [a, b],
                 "Hydrocele: anechoic fluid in the tunica vaginalis surrounding the anterolateral testis. Internal echoes/septa suggest haematocele or pyocele. "
                 "Always examine the testis for an underlying tumour or inflammation (secondary hydrocele)."))

    # ---------- Varicocele ----------
    a = L("REST", LONG + " – spermatic cord, above testis"); soft(a)
    for k in range(5):
        a.tube([(30, 70 + k * 30), (100, 60 + k * 30 + (8 if k % 2 else -6)), (180, 75 + k * 28), (290, 66 + k * 30)], 9, wall="hyper", wall_w=1)
    a.caliper(180, 70, 180, 80, "3.5 mm")
    a.arrow(60, 230, 100, 190, "Dilated serpiginous veins", anchor="start")
    b = L("VALSALVA", LONG + " – colour Doppler"); soft(b)
    for k in range(5):
        pts = [(30, 70 + k * 30), (100, 60 + k * 30 + (8 if k % 2 else -6)), (180, 75 + k * 28), (290, 66 + k * 30)]
        b.tube(pts, 11, wall="hyper", wall_w=1)
        b.color_tube(pts, 9, "red" if k % 2 else "blue", 0.9)
    b.arrow(160, 238, 160, 210, "Reflux fills veins on Valsalva")
    F.append(fig("varicocele", ["mal-varicocele"], "male", "Varicocele", [a, b],
                 "Varicocele: dilated pampiniform plexus veins (commonly >3 mm, measured during Valsalva or standing) with venous reflux on colour/spectral Doppler during Valsalva. "
                 "'Bag of worms' is the clinical (palpation) description. A new, right-sided or non-decompressing varicocele warrants a search for a retroperitoneal cause."))

    # ---------- Torsion ----------
    def pair(p, left_flow=True, right_flow=True, right_t="hiiso"):
        soft(p)
        for cx, fl, t in ((88, left_flow, "hiiso"), (232, right_flow, right_t)):
            p.ellipse(cx, 125, 64, 52, "bright"); p.ellipse(cx, 125, 62, 50, t)
            if fl:
                for k in range(5):
                    p.color_tube([(cx - 40 + k * 18, 95 + (k % 2) * 12), (cx - 34 + k * 18, 140 - (k % 3) * 10)], 3, "red" if k % 2 else "blue")
    a = L("NORMAL", "Transverse – both testes (side-by-side)", marker="Right"); pair(a)
    a.text(88, 205, "Right", size=10); a.text(232, 205, "Left", size=10)
    b = L("TORSION", "Transverse – both testes (side-by-side)", marker="Right"); pair(b, right_flow=False, right_t="iso")
    b.text(88, 205, "Right", size=10); b.text(232, 205, "Left", size=10)
    b.arrow(300, 230, 245, 160, "No colour flow, swollen", anchor="end")
    F.append(fig("torsion", ["mal-testicular-torsion", "vas-testicular-torsion-doppler"], "male", "Testicular torsion – comparative colour Doppler", [a, b],
                 "Compare both testes with identical Doppler settings. Torsion: absent or reduced intratesticular flow compared with the normal side, enlarged/heterogeneous testis "
                 "and a twisted spermatic cord ('whirlpool sign'). Flow may be present in partial/intermittent torsion. Torsion is a clinical emergency – imaging must not delay surgical exploration."))

    # ---------- Testicular tumour + microlithiasis + epididymitis ----------
    a = L("TUMOUR", LONG + " – testis"); soft(a); testis(a)
    a.mass(140, 118, 32, 28, "hypo")
    a.color_tube([(125, 110), (140, 100), (150, 125)], 3, "red"); a.color_tube([(130, 130), (152, 112)], 3, "blue")
    a.arrow(260, 40, 165, 100, "Hypoechoic intratesticular mass")
    b = L("MICROLITHIASIS", LONG + " – testis"); soft(b); testis(b)
    b.dots([(100 + (i * 37) % 120, 95 + (i * 23) % 60) for i in range(26)], 1.6, "bright")
    b.arrow(260, 40, 190, 100, "≥5 tiny non-shadowing foci/field")
    c = L("EPIDIDYMITIS", LONG + " – epididymal head"); soft(c); testis(c, 140, 150, 80, 45)
    c.ellipse(250, 80, 46, 34, "hypo")
    for k in range(6):
        c.color_tube([(220 + k * 10, 62), (225 + k * 10, 100)], 3, "red" if k % 2 else "blue")
    c.arrow(130, 40, 210, 72, "Enlarged hyperaemic epididymis", anchor="start")
    F.append(fig("testis-lesions", ["mal-testicular-tumour", "mal-microlithiasis", "mal-epididymitis"], "male", "Testicular tumour, microlithiasis and epididymitis", [a, b, c],
                 "Any solid intratesticular mass is malignant until proven otherwise (seminoma: typically homogeneous hypoechoic; non-seminomatous tumours: heterogeneous, cystic areas, calcification). "
                 "Microlithiasis: multiple tiny non-shadowing echogenic foci (commonly ≥5 per image). Epididymitis: enlarged, hypoechoic, hyperaemic epididymis ± reactive hydrocele.", cols=3))

    # ---------- Fibroids ----------
    a = C("NORMAL", LONG + " – uterus (TAS)"); pelvis_bg(a)
    bladder(a, 95, 60, 150, 70, 30)
    uterus_sag(a, 185, 140)
    a.arrow(300, 230, 230, 145, "Endometrial echo", anchor="end")
    b = C("FIBROIDS", LONG + " – uterus (TAS)"); pelvis_bg(b)
    bladder(b, 95, 60, 150, 70, 30)
    uterus_sag(b, 185, 140, scale=1.12)
    b.mass(205, 120, 26, 24, "hypo"); b.raw('<path d="M190,100 L190,140 M205,98 L205,143 M220,101 L220,140" stroke="#000" stroke-opacity=".35" stroke-width="4"/>')
    b.mass(250, 88, 22, 20, "hypo"); b.mass(150, 140, 14, 11, "hypo")
    b.arrow(300, 40, 262, 72, "Subserosal", anchor="end")
    b.arrow(120, 230, 150, 150, "Submucosal (distorts cavity)", anchor="start")
    b.arrow(290, 230, 215, 140, "Intramural – whorled, edge shadows", anchor="end")
    F.append(fig("fibroid", ["gyn-fibroid"], "gynae", "Uterine fibroids (leiomyomas) – locations", [a, b],
                 "Fibroids are well-defined, usually hypoechoic, solid masses with a whorled pattern, edge (refractive) and fan-shaped shadows and circumferential vascularity. "
                 "Describe number, size and location using the FIGO system (0–2 submucosal, 3–4 intramural, 5–7 subserosal, 8 other e.g. cervical)."))

    # ---------- PCOM ----------
    a = L("NORMAL OVARY", "Transvaginal – ovary", depth=4); soft(a, "iso")
    ovary(a, 160, 125, 80, 58, [(-30, -10, 10), (20, 15, 8), (35, -20, 22)])
    a.arrow(290, 40, 210, 92, "Dominant follicle", anchor="end")
    b = L("PCOM", "Transvaginal – ovary", depth=4); soft(b, "iso")
    ovary(b, 160, 125, 115, 72, [], t="hiiso")
    for i in range(24):
        ang = 2 * math.pi * i / 24
        b.ellipse(160 + 96 * math.cos(ang), 125 + 56 * math.sin(ang), 8, 7, "anechoic")
    b.arrow(160, 236, 160, 135, "Echogenic central stroma")
    b.arrow(300, 30, 255, 82, "Many small peripheral follicles", anchor="end")
    F.append(fig("pcom", ["gyn-pcom"], "gynae", "Polycystic ovarian morphology (PCOM)", [a, b],
                 "PCOM (international PCOS guideline 2023): follicle number per ovary ≥20 (2–9 mm) on TVS with ≥8 MHz probe, or ovarian volume ≥10 mL; Rotterdam 2003 used ≥12 follicles. "
                 "Follicles are often peripheral ('string of pearls') with increased stroma. PCOM alone is NOT PCOS – diagnosis needs clinical/biochemical criteria."))

    # ---------- Adnexal cysts ----------
    pans = []
    for lab in ("SIMPLE", "HAEMORRHAGIC", "ENDOMETRIOMA", "DERMOID"):
        p = L(lab, "Transvaginal – adnexa", depth=5); soft(p, "iso"); pans.append(p)
    pans[0].cyst(160, 120, 70, 58); pans[0].arrow(285, 30, 210, 75, "Anechoic, thin wall", anchor="end")
    pans[1].cyst(160, 120, 70, 58)
    for k in range(14):
        x = 110 + (k * 29) % 100; y = 85 + (k * 17) % 70
        pans[1].line([(x, y), (x + 14, y + 8), (x + 4, y + 18)], "hiiso", 1.2)
    pans[1].arrow(285, 30, 205, 80, "Lace-like / reticular", anchor="end")
    pans[2].cyst(160, 120, 70, 58, inner="lowiso")
    pans[2].arrow(285, 30, 205, 80, "Ground-glass echoes", anchor="end")
    pans[3].ellipse(160, 120, 75, 62, "hiiso", stroke="#e0e0e0")
    pans[3].mass(130, 140, 24, 18, "bright"); pans[3].shadow(130, 150, 40)
    for k in range(6):
        pans[3].line([(150, 85 + k * 9), (225, 82 + k * 10)], "bright", 1.2)
    pans[3].arrow(40, 30, 125, 125, "Rokitansky nodule + shadow", anchor="start")
    pans[3].arrow(290, 220, 205, 120, "Dermoid mesh", anchor="end")
    F.append(fig("adnexal-cysts", ["gyn-hemorrhagic-cyst", "gyn-simple-cyst", "gyn-endometrioma", "gyn-dermoid"], "gynae", "Classic benign adnexal cysts (IOTA/O-RADS 'classic' lesions)", pans,
                 "Simple cyst: anechoic, thin smooth wall. Haemorrhagic cyst: reticular/lace-like echoes or retracting clot without internal flow (resolves on follow-up). "
                 "Endometrioma: homogeneous low-level 'ground-glass' echoes. Mature cystic teratoma (dermoid): hyperechoic Rokitansky nodule with shadowing, echogenic lines and dots ('dermoid mesh').", cols=4))

    # ---------- Hydrosalpinx ----------
    a = L("HYDROSALPINX", "Transvaginal – adnexa", depth=5); soft(a, "iso")
    pts = [(40, 160), (90, 120), (150, 140), (200, 95), (265, 110)]
    a.tube(pts, 34, wall="hyper", wall_w=2)
    for (x, y) in [(90, 120), (200, 95)]:
        a.line([(x - 6, y - 17), (x + 2, y - 2)], "hyper", 3)
    a.arrow(160, 230, 150, 158, "Tubular, folded cystic structure")
    a.arrow(300, 30, 205, 80, "Incomplete septa", anchor="end")
    b = L("TRANSVERSE", "Transvaginal – tube in cross-section", depth=5); soft(b, "iso")
    b.ellipse(160, 120, 48, 44, "anechoic", stroke="#d0d0d0", sw=3)
    for k in range(10):
        ang = 2 * math.pi * k / 10
        b.dots([(160 + 46 * math.cos(ang), 120 + 42 * math.sin(ang))], 4, "hyper")
    b.arrow(285, 40, 200, 100, "Cogwheel / beads-on-string", anchor="end")
    F.append(fig("hydrosalpinx", ["gyn-hydrosalpinx"], "gynae", "Hydrosalpinx", [a, b],
                 "A fluid-filled tubular adnexal structure separate from the ovary with incomplete septa (folds). Thickened endosalpingeal folds in cross-section give a "
                 "'cogwheel' appearance (acute salpingitis); short hyperechoic mural nodules give 'beads-on-a-string' (chronic)."))

    # ---------- Adenomyosis ----------
    a = C("NORMAL", LONG + " – uterus (TVS)", depth=8); a.bg("iso"); uterus_sag(a, 160, 120, scale=1.1)
    b = C("ADENOMYOSIS", LONG + " – uterus (TVS)", depth=8); b.bg("iso"); uterus_sag(b, 160, 120, scale=1.3, t="hiiso")
    b.path("M120,70 Q170,55 230,72 L232,110 Q170,100 120,108 Z", "lowiso")
    for x in range(110, 250, 14):
        b.shadow(x, 85, 4, 0.55)
    b.dots([(150, 85), (180, 80), (205, 88)], 4, "anechoic")
    b.arrow(290, 30, 230, 82, "Asymmetric thick wall", anchor="end")
    b.arrow(40, 30, 150, 82, "Myometrial cysts", anchor="start")
    b.arrow(60, 230, 120, 170, "Fan-shaped (venetian-blind) shadows", anchor="start")
    F.append(fig("adenomyosis", ["gyn-adenomyosis"], "gynae", "Adenomyosis (MUSA features)", [a, b],
                 "Globular uterus, asymmetric myometrial thickening, myometrial cysts, hyperechoic islands, fan-shaped 'venetian-blind' shadowing, translesional vascularity and an "
                 "irregular/interrupted junctional zone (best on TVS/3D). Unlike a fibroid it has ill-defined margins and no pseudocapsule."))

    # ---------- Endometrium ----------
    a = C("NORMAL ET", LONG + " – uterus (TVS)", depth=8); a.bg("iso"); uterus_sag(a, 160, 120, scale=1.1, endo=7)
    a.caliper(170, 112, 170, 122, "Thin ET")
    b = C("POLYP", LONG + " – uterus (TVS)", depth=8); b.bg("iso"); uterus_sag(b, 160, 120, scale=1.1, endo=16)
    b.mass(175, 118, 18, 10, "bright")
    b.color_tube([(175, 150), (178, 130), (176, 118)], 3, "red")
    b.arrow(290, 40, 192, 112, "Echogenic polyp", anchor="end")
    b.arrow(290, 220, 180, 140, "Single feeding vessel", anchor="end")
    F.append(fig("endometrium", ["gyn-endometrial-polyp", "gyn-endometrial-hyperplasia", "gyn-endometrial-carcinoma"], "gynae", "Endometrium: normal vs polyp", [a, b],
                 "Endometrial thickness (ET) is measured as the double-layer thickness in the mid-sagittal plane at the thickest part. An endometrial polyp is a focal echogenic lesion, "
                 "often with a single feeding vessel on colour Doppler; saline infusion sonography or hysteroscopy confirms it. Thick or heterogeneous postmenopausal endometrium needs sampling."))

    # ---------- Early pregnancy vs ectopic ----------
    a = C("INTRAUTERINE", LONG + " – uterus (TVS)", depth=8); a.bg("iso"); uterus_sag(a, 160, 125, scale=1.2, endo=0)
    a.ellipse(175, 112, 30, 24, "hyper"); a.ellipse(175, 112, 26, 20, "hiiso"); a.ellipse(175, 112, 21, 16, "anechoic")
    a.ellipse(167, 108, 5, 5, "anechoic", stroke="#f0f0f0", sw=1.4); a.mass(184, 116, 7, 3.5, "iso")
    a.arrow(290, 40, 198, 100, "Double decidual sac", anchor="end")
    a.arrow(40, 40, 163, 104, "Yolk sac", anchor="start")
    a.arrow(290, 225, 186, 120, "Embryo (CRL)", anchor="end")
    b = C("ECTOPIC", "Transverse – uterus & left adnexa (TVS)", marker="Right", depth=8); b.bg("iso"); uterus_sag(b, 110, 120, scale=0.85, endo=8)
    b.ellipse(250, 120, 26, 22, "bright"); b.ellipse(250, 120, 16, 13, "anechoic")
    b.color_tube([(225, 102), (250, 96), (275, 110)], 3, "red"); b.color_tube([(228, 140), (260, 145)], 3, "red")
    b.path("M150,200 Q200,180 270,205 L270,230 L150,230 Z", "anechoic")
    b.arrow(40, 30, 100, 112, "Empty uterus", anchor="start")
    b.arrow(300, 40, 262, 102, "Tubal ring", anchor="end")
    b.arrow(60, 232, 160, 210, "Free fluid", anchor="start")
    F.append(fig("early-preg", ["ob-early-iup", "ob-ectopic"], "obstetrics", "Intrauterine pregnancy vs tubal ectopic pregnancy", [a, b],
                 "An intrauterine gestational sac is eccentric within the decidua; a yolk sac (or embryo) inside it confirms an intrauterine pregnancy. Tubal ectopic: positive β-hCG with an empty "
                 "uterus and an extra-ovarian adnexal mass – 'tubal ring' (bagel sign) with a hyperechoic rim and peripheral vascularity – ± free fluid. A pseudogestational sac lies centrally in the cavity and has no yolk sac."))

    # ---------- Twins chorionicity ----------
    def twin(p, lam):
        p.bg("iso")
        p.ellipse(160, 140, 140, 95, "anechoic", stroke="#bdbdbd", sw=2)
        p.path("M35,95 Q160,30 290,100 L290,112 Q160,48 35,108 Z", "hyper")
        if lam:
            p.path("M148,60 L172,60 L162,92 Z", "hyper")
            p.line([(162, 92), (160, 225)], "hyper", 4)
        else:
            p.line([(160, 62), (160, 225)], "hyper", 1.4)
        p.ellipse(100, 160, 30, 20, "iso"); p.ellipse(225, 160, 30, 20, "iso")
    a = C("DCDA", "Placental–membrane junction (first trimester)", depth=8); twin(a, True)
    a.arrow(260, 40, 168, 70, "Lambda (twin-peak) sign", anchor="end")
    b = C("MCDA", "Placental–membrane junction (first trimester)", depth=8); twin(b, False)
    b.arrow(260, 40, 162, 70, "T-sign (thin membrane)", anchor="end")
    F.append(fig("twins", ["ob-twins"], "obstetrics", "Twin chorionicity", [a, b],
                 "Chorionicity is best determined before 14 weeks. Lambda (twin-peak) sign: a triangular projection of chorion between the membrane layers → dichorionic. "
                 "T-sign: thin inter-twin membrane meeting the placenta at right angles → monochorionic diamniotic. Monochorionic twins need fortnightly surveillance (TTTS)."))

    # ---------- Placenta previa ----------
    def cervix(p):
        p.bg("iso")
        p.path("M120,95 Q230,70 320,90 L340,270 L60,270 Q70,150 120,95 Z", "anechoic")   # amniotic fluid
        p.ellipse(215, 215, 70, 55, "lowiso", stroke="bright", sw=3)                    # fetal head
        p.path("M10,20 L60,10 L135,100 L105,118 Z", "lowiso")                            # cervix
        p.line([(30, 20), (120, 108)], "bright", 2)                                      # canal
        p.ellipse(121, 108, 4, 4, "bright")
    a = C("NORMAL", "Transvaginal – sagittal cervix & lower segment", depth=10); cervix(a)
    a.path("M200,80 Q270,62 330,78 L330,100 Q270,88 205,100 Z", "hiiso")
    a.arrow(40, 200, 118, 112, "Internal os – clear", anchor="start")
    a.arrow(300, 40, 270, 80, "Placenta away from os", anchor="end")
    b = C("PREVIA", "Transvaginal – sagittal cervix & lower segment", depth=10); cervix(b)
    b.path("M95,125 Q120,85 200,78 Q270,68 330,80 L330,104 Q260,96 205,104 Q150,112 132,135 Z", "hiiso")
    b.arrow(40, 200, 118, 118, "Placenta covers internal os", anchor="start")
    F.append(fig("previa", ["ob-placenta-previa"], "obstetrics", "Placenta previa (transvaginal)", [a, b],
                 "TVS is safe and more accurate than TAS. Placenta previa: placenta covers the internal os; low-lying placenta: edge <20 mm from the os (after 16 weeks). "
                 "Most low placentas found at the anomaly scan 'migrate' – re-scan at about 32 weeks. Look for accreta spectrum if there is a previous caesarean scar."))

    # ---------- Spina bifida cranial signs ----------
    def head(p, lemon, banana):
        p.bg("iso")
        if lemon:
            d = ("M160,24 C196,24 214,42 222,66 C232,84 280,104 282,140 C284,200 232,236 160,236 "
                 "C88,236 36,200 38,140 C40,104 88,84 98,66 C106,42 124,24 160,24 Z")
            p.path(d, "hypo", stroke="bright", sw=4)
        else:
            p.ellipse(160, 132, 120, 102, "hypo", stroke="bright", sw=4)
        p.line([(160, 40), (160, 120)], "hyper", 2)
        if banana:
            p.path("M110,185 Q160,145 210,185 Q160,165 110,185 Z", "hyper")
        else:
            p.ellipse(130, 185, 26, 20, "hiiso"); p.ellipse(190, 185, 26, 20, "hiiso"); p.mass(160, 210, 30, 10, "anechoic")
    a = C("NORMAL", "Transcerebellar plane", depth=10); head(a, False, False)
    a.arrow(300, 230, 205, 198, "Cerebellum + cisterna magna", anchor="end")
    b = C("SPINA BIFIDA", "Transcerebellar plane", depth=10); head(b, True, True)
    b.arrow(30, 40, 96, 72, "Lemon sign (frontal scalloping)", anchor="start")
    b.arrow(290, 230, 200, 178, "Banana sign", anchor="end")
    F.append(fig("spina-bifida", ["ob-spina-bifida"], "obstetrics", "Cranial signs of open spina bifida", [a, b],
                 "Lemon sign: scalloping/inward bowing of the frontal bones (second trimester; may disappear later). Banana sign: cerebellum pulled into a curved shape with "
                 "obliterated cisterna magna (Chiari II). These indirect signs prompt a careful look at the spine for the defect; ventriculomegaly is often associated."))

    # ---------- Double bubble ----------
    a = C("DOUBLE BUBBLE", "Transverse – fetal abdomen", depth=10, marker="Right"); a.bg("iso")
    a.ellipse(160, 130, 115, 100, "iso", stroke="#d0d0d0")
    a.ellipse(125, 118, 42, 34, "anechoic"); a.ellipse(195, 140, 26, 22, "anechoic")
    a.path("M160,125 L172,130 L170,140 L158,135 Z", "anechoic")
    a.ellipse(160, 215, 16, 12, "bright"); a.shadow(160, 222, 26)
    a.arrow(40, 40, 110, 100, "Stomach", anchor="start")
    a.arrow(290, 40, 205, 125, "Dilated duodenum", anchor="end")
    a.arrow(290, 230, 170, 215, "Spine", anchor="end")
    F.append(fig("double-bubble", ["ob-duodenal-atresia"], "obstetrics", "Duodenal atresia – double bubble", [a],
                 "Two fluid-filled structures (stomach and dilated proximal duodenum) that connect through the pylorus, usually with polyhydramnios after ~24 weeks. "
                 "About 30% are associated with trisomy 21 – offer karyotyping. The neonatal 'double bubble' on X-ray is the gas equivalent.", cols=2))

    # ---------- Amniotic fluid ----------
    pans = []
    for lab, h in (("OLIGOHYDRAMNIOS", 18), ("NORMAL", 52), ("POLYHYDRAMNIOS", 118)):
        p = C(lab, "Deepest vertical pocket", depth=14); p.bg("iso")
        p.path(f"M60,40 L260,40 L260,{40 + h} L60,{40 + h} Z", "anechoic")
        p.ellipse(160, 40 + h + 60, 110, 50, "hiiso")
        p.caliper(160, 40, 160, 40 + h, {18: "<2 cm", 52: "2–8 cm", 118: "≥8 cm"}[h])
        pans.append(p)
    F.append(fig("liquor", ["ob-oligohydramnios", "ob-polyhydramnios"], "obstetrics", "Amniotic fluid assessment", pans,
                 "Single deepest vertical pocket (SDP/DVP, free of cord and fetal parts): <2 cm oligohydramnios, ≥8 cm polyhydramnios. "
                 "Amniotic fluid index (sum of four quadrants): ≤5 cm oligohydramnios, ≥24–25 cm polyhydramnios. SDP is preferred in many guidelines because it leads to fewer unnecessary interventions.", cols=3))
    return F
