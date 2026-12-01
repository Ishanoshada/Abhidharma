# Model notes and doctrinal boundaries

## 1. What an event means

A `Moment` is a teaching card for a function described in the texts. Its `index` is sequence order only. It is **not** a physical duration, a neural firing, or a claim that a citta can be instrumentally observed.

The eye-door builder represents the full-strength visual-object illustration in *Abhidharma Mārga*. It displays the past bhavaṅga, vibration, arrest, five-door adverting, eye-consciousness, receiving, investigating, determining, seven javana moments, two registration moments, and return to bhavaṅga. The source discusses additional object classes and cases; the API deliberately does not generate those until their rules are implemented and tested.

## 2. Javana inputs

`kusala`, `akusala`, and `kiriya` are scenario labels. The `root` parameter in `simulate_javana` is validated against an intentionally small compatible set. This is not a complete citta matrix. In particular, don't interpret a simulation as assigning moral status to a real person's mental state.

## 3. Kamma taxonomy

The three axes are separate:
- function: generating, supporting, obstructing, destructive;
- result order: weighty, proximate, habitual, accumulated/other;
- result time: this life, next life, later lives, or ineffective for result-giving.

The model permits the user to choose one label on each axis to explore vocabulary. It does not implement a full deterministic rule engine for which kamma actually produces a particular result. A combination is a taxonomy demonstration, not a statement that all combinations necessarily operate in the same way.

## 4. Source mapping

*Abhidharma Mārga*:
- chapter 3: feeling, roots, functions, doors and objects;
- chapter 4: citta-vīthi, printed pages 89 onward;
- chapter 5: kamma fourfold classifications, printed pages 127–147, death and near-death process.
*Abhidharmaye Mūlika Karuṇu*:
- citta and citta categories, javana and bhavaṅga;
- universal, unwholesome and beautiful cetasikas;
- rūpa and conditional relations (paccaya).

The package currently implements the most concrete sequences and classification vocabulary first. It does not claim to encode all 121 cittas, all 52 cetasikas, all 28 rūpas, all 24 paccayas, all vīthi variants, or every rebirth condition. The 31-plane rebirth example lets the user choose a destination and displays a compact cuti-citta → paṭisandhi-citta → bhavaṅga sequence; it does not model the kamma or other conditions that determine an actual rebirth.
