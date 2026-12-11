# Data dictionary — data_clean.csv (12,337 rows, 17 columns)

| Column | Meaning | Type | Unit | Allowed range | Missing code |
|---|---|---|---|---|---|
| review_id | Google Play review id | text (id) | – | unique | none |
| lang | Language the review was requested in | categorical | – | ru, kk | none |
| review_date | Date of the review (last edit) | date | YYYY-MM-DD | 2018-05-01 – 2026-12-09 | none |
| year_month | Month of the review | categorical | YYYY-MM | – | none |
| score | Star rating | integer | stars | 1–5 | none |
| is_negative | **Target**: 1 if score ≤ 2 | binary | – | 0/1 | none |
| thumbs_up | Users who marked the review helpful | integer | count | ≥ 0 | none |
| app_version | App version at review time | categorical | – | text | `unknown` |
| app_major | Major version (first number) | categorical | – | text | `unknown` |
| text_len | Length of review text | integer | characters | ≥ 0 | none |
| topic_delivery | Text matches the pre-registered delivery rule | binary | – | 0/1 | none |
| topic_seller | Text mentions seller / return (exploratory) | binary | – | 0/1 | none |
| topic_payment | Text mentions transfer / payment / credit / card (exploratory) | binary | – | 0/1 | none |
| has_reply | Kaspi replied to the review | binary | – | 0/1 | none |
| reply_hours | Hours from review to Kaspi reply | float | hours | ≥ 0 | empty (no reply, or reply dated before the review edit) |
| in_window | Review inside 2025-09-01 – 2026-12-09 | binary | – | 0/1 | none |
| period | autumn_2025 (09-01–12-09) / autumn_2026 / other | categorical | – | 3 values | none |

`data_raw.csv` = the file as collected (9 columns: review_id, lang, at, score, thumbs_up, app_version, content,
reply_content, replied_at), with phone numbers and e-mails inside texts replaced by `[number]` / `[email]`.
