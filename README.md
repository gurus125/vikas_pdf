# Complete Ultrasound Diseases & Radiology Terminology – A to Z

An organ-wise ultrasound (USG) textbook for MBBS / BAMS / radiology learners. It is written in simple English with Hindi (हिंदी) explanations.

## Output (in `output/`)

| File | Pages | Contents |
|---|---|---|
| `USG_A-Z_Vol1.pdf` | 113 | Ultrasound fundamentals (physics, modes: B-mode, colour, power and spectral Doppler, elastography, CEUS), terminology dictionary, radiological signs, normal measurements, report sentences with Hindi |
| `USG_A-Z_Vol2.pdf` | 248 | Abdomen: liver, gallbladder & biliary, pancreas, spleen/adrenal/retroperitoneum, kidneys & urinary tract, GI tract/peritoneum/abdominal wall |
| `USG_A-Z_Vol3.pdf` | 356 | Male reproductive, gynaecology, obstetrics, vascular Doppler, thyroid & neck, breast, chest/POCUS, musculoskeletal |
| `USG_A-Z_Vol4.pdf` | 123 | Rapid-revision master table, A–Z glossary, abbreviations, references, image credits |
| `USG_A-Z_Complete_Edition.pdf` | 840 | All four volumes merged, with bookmarks |

## Disease table format

Every condition is laid out in the same 11-point table:

1. name
2. alternative names
3. organ
4. normal appearance
5. abnormal appearance, with Doppler and elastography/CEUS rows
6. signs
7. report wording
8. differential diagnosis
9. role of USG: diagnostic, suggestive, supportive or screening
10. limitations
11. next investigations

Each table then adds a Hindi explanation, an exam pearl and reference keys.

## Illustrations

- **Schematic (drawn) panels** are produced by `build/sono.py` and the `build/figs_*.py` files. Every one is captioned *"Schematic illustration (drawn) – not a real scan"*.
- **Labelled anatomy and concept diagrams** are in `build/diagrams.py`.
- **Real ultrasound images** are freely licensed images from Wikimedia Commons, listed in `content/images/commons_*.json`. Each is attributed with its author and licence.

## Rebuilding

Rebuilding needs:

- Python 3 with `pypdf`
- Node with Playwright/Chromium
- the Noto Sans and Noto Sans Devanagari fonts

```bash
python3 build/build.py          # all volumes + complete edition
```

```bash
python3 build/build.py 2        # one volume
```

All content lives in `content/` as JSON. `docs/CONTENT_SPEC.md` describes the schema and the accuracy rules.

*For education only. Ultrasound findings must always be interpreted with the clinical picture and current guidelines.*

---

# Pharmacology A to Z for MBBS – organ-wise & disease-wise (`pharma/`)

Output: `pharma/output/Pharmacology_A-Z_Organ_and_Disease_wise.pdf` (199 pages, 441 drug tables).

- **Part A – Organ systems:** GI, respiratory & allergy, cardiovascular, blood, kidney & urinary, endocrine & reproductive, CNS & psychiatry, fever/pain/joints, skin/eye/ENT
- **Part B – Infections:** bacterial (incl. TB, leprosy), viral (chickenpox, smallpox/mpox, influenza, COVID, HIV, hepatitis, dengue, rabies…), fungal, parasitic (malaria, amoebiasis, kala-azar, worms)
- **Part C – Disease-wise quick index** (112 conditions), then a Generic → Brand index

Every drug: main table (Generic name | Brand names (India) | Dose | Indications | Contraindications | Mechanism of Action) + Extra safety box (Adverse effects | Pregnancy/Lactation | Exam point), with a Hindi note per section.

Content is JSON in `pharma/content/` (schema in `pharma/docs/SPEC.md`). Rebuild: `python3 pharma/build/build.py`
