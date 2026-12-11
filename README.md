# Kaspi.kz — is delivery the bottleneck of Kaspi Магазин?

DA Project 2, Task 2 (B2B bottleneck). Data: 12,337 public Google Play reviews of the Kaspi.kz app, collected 2026-12-10.

**Short answer** (see `memo.pdf`): reviews about delivery are negative (1–2★) more than twice as often as other reviews
(55% vs 25%, p ≈ 1e-33 → H0 rejected). The delivery share of reviews did not grow from autumn 2025 to autumn 2026,
and Kaspi answers delivery complaints as fast as others (both H0 not rejected).

| File | What it is |
|---|---|
| `data_raw.csv` | Reviews as collected (personal data inside texts masked) |
| `data_clean.csv` | Clean data, 17 columns, target `is_negative` |
| `analysis.ipynb` | Cleaning steps, topic-rule check, 3 pre-registered tests, figure, bias check |
| `data_note.pdf` | 1 page: sources, contents, what is missing, what not to use it for |
| `memo.pdf` | 1 page: Problem → Bottleneck → H1 → H0 → Result → Advice |
| `hypotheses.md` | Hypotheses fixed before the analysis |
| `data_dictionary.md` | Every column: meaning, type, unit, range, missing code |
| `sources.md` | Sources with URLs and download dates |
| `collect_reviews.py`, `mask_raw.py` | Collection script (run 2026-12-10) and masking of numbers/e-mails → `data_raw.csv` |
| `test_results.csv`, `cleaning_log.csv`, `delivery_reviews.png` | Test results, cleaning log, figure |

## Reproduce
```
pip install pandas scipy matplotlib nbformat nbconvert ipykernel reportlab
python make_notebook.py   # builds data_clean.csv, test_results.csv, cleaning_log.csv, the figure and analysis.ipynb
python make_pdfs.py       # builds data_note.pdf and memo.pdf
```
