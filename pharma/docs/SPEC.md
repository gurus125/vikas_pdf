# Pharmacology A–Z (organ-wise & disease-wise) — content spec

Audience: MBBS / BAMS / nursing / pharmacy students in India. Simple English, plus a short Hindi (Devanagari) note per section.
Model: "GI Pharmacology for MBBS – Chapter 1" — every drug gets ONE main table row + ONE "Extra safety box" row.

## Main table columns (per drug)
1. Generic name (+ class, dosage forms in brackets)   -> fields `generic`, `class_form`
2. Brand names (India)                                   -> field `brands`
3. Dose                                                  -> `dose`
4. Indications                                           -> `indications`
5. Contraindications (incl. key interactions, renal/hepatic caution) -> `contraindications`
6. Mechanism of Action                                   -> `moa`

## Extra safety box columns
Generic name | Adverse effects (`adverse`) | Pregnancy / Lactation (`pregnancy`) | Exam point (`exam`)

## JSON file format: pharma/content/NN_slug.json  (UTF-8, valid JSON, no comments)
{
  "chapter_no": 1,
  "part": "A",                       // A = organ systems, B = infections by organism type, C = disease-wise index
  "title": "Gastrointestinal System",
  "hindi_title": "पाचन तंत्र (Digestive system)",
  "classification": ["**Antacids**: Aluminium hydroxide, ...", "..."],   // quick classification list for the chapter
  "sections": [
    {
      "title": "Antacids",
      "disease": "Acid-peptic disease (GERD, peptic ulcer, dyspepsia)",  // which disease(s) the section treats
      "intro": "optional common-mechanism paragraph (may be empty string)",
      "hindi": "एक-दो लाइन हिंदी नोट (Hinglish allowed), e.g. Al = कब्ज़, Mg = दस्त, इसलिए दोनों साथ देते हैं।",
      "drugs": [
        {
          "generic": "Aluminium hydroxide",
          "class_form": "non-systemic antacid; suspension, chewable tablet",
          "brands": "Digene, Gelusil (with Mg(OH)2)",
          "dose": "...", "indications": "...", "contraindications": "...", "moa": "...",
          "adverse": "...", "pregnancy": "...", "exam": "..."
        }
      ],
      "extra_tables": [                 // optional: regimens, schedules (e.g. H. pylori, ATT, malaria by species)
        {"caption": "H. pylori regimens", "headers": ["Regimen", "Drugs and dose", "Duration", "Notes"], "rows": [["...","...","...","..."]]}
      ],
      "exam_points": "optional one paragraph of high-yield points"
    }
  ],
  "summary": ["high-yield bullet", "..."]
}

Formatting inside strings: use **double asterisks** for bold (key exam words). Use plain ASCII arrows "->" or the character "→". No HTML.

## Accuracy rules (important)
- Standard adult doses from KD Tripathi, Goodman & Gilman, Katzung, BNF, WHO, and Indian national programmes
  (NTEP for TB, NVBDCP/NCVBDC 2023 malaria guideline, NACO for HIV, NLEP for leprosy, ICMR AMR guidelines). Add paediatric dose only where commonly asked (e.g. antimalarials, paracetamol, ORS, albendazole).
- If uncertain, give the well-established textbook dose and write "per label" rather than inventing numbers.
- Brands: only widely known Indian brands (e.g. Crocin, Dolo 650, Pan 40, Augmentin, Azithral). If unsure, give 1 brand or write "many generics". Never invent brand names.
- Mention withdrawn/banned drugs as such (e.g. ranitidine NDMA, nimesulide <12 y banned in India, analgin restricted).
- Keep each cell concise (main-table cells ideally < 60 words) — this is a revision book.
