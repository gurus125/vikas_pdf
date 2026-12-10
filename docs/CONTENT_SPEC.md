# Content specification — "COMPLETE ULTRASOUND DISEASES & RADIOLOGY TERMINOLOGY – A TO Z"

Audience: MBBS / BAMS / radiology students and junior clinicians in India. Simple, exact English,
with a short simple-Hindi explanation (Devanagari) for every item. English medical terms may stay in
Latin script inside Hindi sentences (e.g. "पित्ताशय (gallbladder) में पथरी").

## Absolute accuracy rules
1. Use only established, textbook-level facts. Never invent numbers, signs, eponyms or citations.
   When cut-offs vary between sources, give the commonly quoted value and say "commonly quoted" or give the range.
2. Never claim ultrasound *definitively* diagnoses something it can only suggest. Use the `usg_role` field honestly:
   - "Diagnostic"  – USG alone is accepted as sufficient in typical cases (e.g. simple renal cyst, cholelithiasis, hydrocele).
   - "Suggestive"  – USG strongly suggests it, but confirmation/characterisation needs another test, histology or clinical correlation.
   - "Supportive"  – USG only supports a clinical/lab diagnosis or shows non-specific / indirect findings (e.g. pyelonephritis, cystitis, PID).
   - "Screening"   – USG is used to screen/triage/stratify (e.g. thyroid nodule TI-RADS, AAA screening, anomaly scan).
3. Distinguish modes explicitly: **B-mode (grey-scale)**, **colour Doppler**, **power Doppler**, **spectral (pulsed-wave) Doppler**,
   **elastography** (strain / shear-wave), **CEUS** (contrast-enhanced US). Put Doppler findings in `doppler`, elastography/CEUS in `advanced`.
4. Distinguish ultrasound signs from CT/MRI/X-ray/barium/nuclear-medicine signs. If a sign is NOT an ultrasound sign, say so
   (e.g. "string sign of Crohn's is a barium/fluoroscopy sign; the US correlate is bowel-wall thickening").
5. The textbook must not give treatment advice beyond "next investigation / referral" level.

## JSON format for a disease chapter file (`content/diseases/NN_name.json`)
```json
{
  "chapter_id": "liver",
  "chapter_no": 1,
  "chapter_title": "Liver and Hepatic Vessels",
  "chapter_hindi": "यकृत (लिवर) और उसकी रक्त-वाहिकाएँ",
  "volume": 2,
  "intro": "150–250 words: relevant sonographic anatomy, patient preparation (fasting etc.), probe (curvilinear 2–5 MHz / linear 7–15 MHz…), standard planes and windows, what the normal organ looks like.",
  "intro_hindi": "2–4 simple Hindi sentences summarising the intro.",
  "technique_points": ["5–8 short bullet points on how this organ is scanned / reported"],
  "sections": [
    {
      "title": "Diffuse liver disease",
      "diseases": [ { ...disease object... } ]
    }
  ]
}
```

## Disease object (every field required; use "" or [] only where truly not applicable)
```json
{
  "id": "liv-fatty-liver",
  "name": "Fatty liver",
  "alt_names": "Hepatic steatosis; MASLD (metabolic dysfunction-associated steatotic liver disease, formerly NAFLD); fatty infiltration",
  "hindi_name": "फैटी लिवर – यकृत में चर्बी जमा होना",
  "organ": "Liver",
  "tags": ["Diffuse", "Benign", "Chronic", "Metabolic"],
  "normal": "Normal appearance of this organ/region on USG (1–2 sentences, specific to what changes in this disease).",
  "abnormal": "Abnormal B-mode appearance (2–4 sentences: size, contour, echogenicity, echotexture, specific features).",
  "doppler": "Colour / spectral Doppler findings, or \"Not routinely required\" / \"\" if irrelevant.",
  "advanced": "Elastography / CEUS / other advanced US role if any, else \"\".",
  "grading": "Grading / classification used on USG (with criteria) if one exists, else \"\".",
  "signs": ["Characteristic sonographic sign or feature", "..."],
  "report": "Typical report wording exactly as a radiologist would write it (1–3 sentences).",
  "impression": "Typical one-line impression for the report.",
  "ddx": ["Differential 1", "Differential 2", "..."],
  "usg_role": "Suggestive",
  "usg_role_note": "One sentence: why diagnostic / suggestive / supportive / screening.",
  "limitations": "Limitations of USG for this condition (1–3 sentences).",
  "next_investigations": "Which additional investigation(s) and why (1–2 sentences).",
  "hindi_explanation": "1–3 simple Hindi sentences: what it is and what USG shows.",
  "pearl": "One high-yield exam / clinical pearl.",
  "refs": ["RUMACK", "MIDDLETON"]
}
```
Length target: 250–400 words per disease. Be concise but complete; avoid padding.
`tags` vocabulary (pick 2–5): Congenital, Acquired, Acute, Chronic, Benign, Malignant, Premalignant, Infective, Inflammatory,
Vascular, Traumatic, Neoplastic, Obstructive, Degenerative, Metabolic, Functional, Iatrogenic, Diffuse, Focal, Paediatric,
Obstetric, Emergency, Rare, Normal-variant.

## Reference keys (use ONLY these keys in `refs`)
RUMACK, MIDDLETON, HAGEN, CALLEN, SUTTON, GRAINGER, DAHNERT, WHO_MANUAL, RADIOPAEDIA, AIUM,
ACR_TIRADS, ATA_THYROID, ACR_BIRADS, ORADS, IOTA, MUSA, IETA, PCOS_GUIDE, SRU_CAROTID, SRU_GBPOLYP, SRU_EARLYPREG,
SRU_DVT, SRU_ELASTO, WFUMB_ELASTO, EFSUMB_CEUS, LIRADS_US, BOSNIAK, UTD, ISUOG_MIDTRI, ISUOG_FGR, ISUOG_TWINS, HADLOCK,
BLUE, LUS_INTL, ASE_PERICARD, GRAF, FAST_ACEP
(Full citations are in the builder; do not write full citations in content.)
Meanings: RUMACK = Rumack, Diagnostic Ultrasound 5e; MIDDLETON = Ultrasound: The Requisites 3e; HAGEN = Hagen-Ansert Textbook of
Diagnostic Sonography 8e; CALLEN = Callen's Ultrasonography in Obstetrics & Gynecology 6e; SUTTON = Textbook of Radiology & Imaging 7e;
GRAINGER = Grainger & Allison's Diagnostic Radiology 7e; DAHNERT = Radiology Review Manual 8e; WHO_MANUAL = WHO Manual of Diagnostic
Ultrasound 2e; RADIOPAEDIA = radiopaedia.org; AIUM = AIUM practice parameters; ACR_TIRADS = ACR TI-RADS 2017; ATA_THYROID = ATA 2015
thyroid nodule guideline; ACR_BIRADS = BI-RADS 5e 2013; ORADS = O-RADS US (2020, v2022); IOTA = IOTA simple rules/ADNEX; MUSA = MUSA
consensus (myometrium) 2015; IETA = IETA consensus (endometrium) 2010; PCOS_GUIDE = Rotterdam 2003 + International PCOS guideline 2023;
SRU_CAROTID = SRU carotid consensus 2003; SRU_GBPOLYP = SRU gallbladder polyp consensus 2022; SRU_EARLYPREG = Doubilet NEJM 2013
nonviable pregnancy criteria; SRU_DVT = SRU lower-extremity DVT consensus 2018; SRU_ELASTO = SRU liver elastography consensus 2015/2020;
WFUMB_ELASTO = WFUMB elastography guidelines; EFSUMB_CEUS = WFUMB/EFSUMB liver CEUS guideline 2020; LIRADS_US = ACR LI-RADS US
surveillance; BOSNIAK = Bosniak 2019; UTD = urinary tract dilation consensus 2014; ISUOG_MIDTRI = ISUOG mid-trimester scan guideline 2022;
ISUOG_FGR = ISUOG FGR guideline 2020; ISUOG_TWINS = ISUOG twin pregnancy guideline 2016 (updated 2025); HADLOCK = Hadlock fetal weight formula 1985;
BLUE = Lichtenstein BLUE protocol 2008; LUS_INTL = international POCUS lung recommendations 2012; ASE_PERICARD = ASE pericardial disease
2013; GRAF = Graf hip sonography; FAST_ACEP = ACEP emergency ultrasound guidelines (FAST/eFAST).

## Canonical ids (if your chapter contains one of these conditions, use EXACTLY this id — image files are linked by it)
Liver: liv-fatty-liver, liv-cirrhosis, liv-hepatomegaly, liv-hemangioma, liv-cyst, liv-abscess, liv-hcc, liv-metastasis, liv-hydatid-cyst,
liv-portal-hypertension, liv-portal-vein-thrombosis, liv-budd-chiari, liv-ihbr-dilatation
Gallbladder/biliary: gb-cholelithiasis, gb-acute-cholecystitis, gb-chronic-cholecystitis, gb-polyp, gb-sludge, gb-adenomyomatosis,
gb-carcinoma, gb-empyema, gb-mucocele, bil-choledocholithiasis, bil-cbd-dilatation, bil-cholangiocarcinoma, bil-choledochal-cyst
Pancreas: pan-acute-pancreatitis, pan-chronic-pancreatitis, pan-pseudocyst, pan-carcinoma
Spleen: spl-splenomegaly, spl-infarction, spl-cyst, spl-abscess
Kidney/urinary: kid-hydronephrosis, kid-renal-calculus, kid-renal-cyst, kid-adpkd, kid-rcc, kid-angiomyolipoma, kid-ckd,
kid-pyelonephritis, kid-renal-abscess, kid-horseshoe-kidney, uri-bladder-calculus, uri-bladder-tumour, uri-ureterocele, uri-cystitis,
uri-urinary-retention
GI/peritoneum: gi-appendicitis, gi-intussusception, gi-pyloric-stenosis, gi-intestinal-obstruction, per-ascites, per-hemoperitoneum,
aw-inguinal-hernia, aw-umbilical-hernia
Male: mal-hydrocele, mal-varicocele, mal-testicular-torsion, mal-testicular-tumour, mal-epididymitis, mal-orchitis, mal-microlithiasis,
mal-bph, mal-undescended-testis, mal-spermatocele
Gynaecology: gyn-fibroid, gyn-adenomyosis, gyn-pcom, gyn-hemorrhagic-cyst, gyn-endometrioma, gyn-dermoid, gyn-hydrosalpinx,
gyn-ovarian-torsion, gyn-simple-cyst, gyn-endometrial-polyp, gyn-endometrial-hyperplasia, gyn-ovarian-malignancy, gyn-iucd
Obstetrics: ob-early-iup, ob-ectopic, ob-twins, ob-placenta-previa, ob-abruption, ob-anencephaly, ob-ventriculomegaly, ob-molar,
ob-cleft-lip, ob-spina-bifida, ob-polyhydramnios, ob-oligohydramnios, ob-fgr, ob-iufd, ob-missed-abortion, ob-hydrops,
ob-duodenal-atresia, ob-omphalocele, ob-gastroschisis
Vascular: vas-dvt, vas-aaa, vas-carotid-stenosis, vas-pseudoaneurysm, vas-varicose-veins, vas-pad, vas-renal-artery-stenosis
Thyroid/neck: thy-nodule, thy-mng, thy-hashimoto, thy-graves, thy-papillary-ca, thy-cyst, neck-lymphadenopathy, neck-parathyroid-adenoma,
neck-sialolithiasis, neck-thyroglossal-cyst
Breast: br-fibroadenoma, br-cyst, br-carcinoma, br-abscess, br-duct-ectasia
MSK: msk-joint-effusion, msk-bakers-cyst, msk-rotator-cuff-tear, msk-lipoma, msk-ganglion, msk-achilles-tear, msk-plantar-fasciitis,
msk-tenosynovitis, msk-soft-tissue-abscess, msk-ddh
Chest/POCUS: ch-pleural-effusion, ch-pneumothorax, ch-pulmonary-oedema, ch-consolidation, ch-pericardial-effusion, ch-tamponade
Other ids: use the chapter prefix + kebab-case name (e.g. "liv-focal-nodular-hyperplasia").

## Style
- Report wording must sound like a real Indian/international USG report ("Liver is enlarged in size (16.8 cm) with diffusely increased echogenicity…").
- Hindi: simple, conversational, correct Devanagari. No transliterated Hindi in Latin script.
- Mention paediatric / pregnancy / elderly specifics where they matter.
- Do not use markdown inside JSON strings except: you may use **bold** sparingly. No HTML.
- JSON must be valid UTF-8 (validate with `python3 -c "import json,sys; json.load(open(sys.argv[1]))" FILE`).
