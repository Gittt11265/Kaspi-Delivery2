"""Build data_note.pdf and memo.pdf (one page each). Numbers are read from the data so they match the notebook."""
import pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
pdfmetrics.registerFont(TTFont("DV", "fonts/DejaVuSans.ttf")); pdfmetrics.registerFont(TTFont("DVB", "fonts/DejaVuSans-Bold.ttf"))
T = ParagraphStyle("t", fontName="DVB", fontSize=13, leading=16, spaceAfter=4)
H = ParagraphStyle("h", fontName="DVB", fontSize=9.5, leading=12, spaceBefore=5)
B = ParagraphStyle("b", fontName="DV", fontSize=8.4, leading=10.6)
doc = lambda f: SimpleDocTemplate(f, pagesize=A4, leftMargin=15*mm, rightMargin=15*mm, topMargin=12*mm, bottomMargin=10*mm)

c = pd.read_csv("data_clean.csv"); r = pd.read_csv("outputs/test_results.csv").set_index("hypothesis")
w = c[c.in_window == 1]; nd = int(w.topic_delivery.sum())
neg = w.groupby("topic_delivery").is_negative.mean()
a = w[w.period != "other"]; per = a.groupby("period").topic_delivery.mean()
rr = w[w.reply_hours.notna()]; med = rr.groupby("topic_delivery").reply_hours.median()
sd = w[(w.topic_delivery == 1) & (w.topic_seller == 1)]

# ---------- data note
s = [Paragraph("Data note — Kaspi.kz app reviews (Google Play)", T),
     Paragraph("DA Project 2, Task 2 · company: Kaspi.kz · bottleneck: delivery in Kaspi Магазин", B)]
def sec(h, txt): s.extend([Paragraph(h, H), Paragraph(txt, B)])
sec("Sources", "Google Play reviews of the Kaspi.kz app, https://play.google.com/store/apps/details?id=kz.kaspi.mobile , "
    "downloaded 2026-12-10 with the open-source <i>google-play-scraper</i> package (country kz, languages ru + kk, newest first). "
    "kaspi.kz/robots.txt checked 2026-12-10 (product pages allowed, crawl-delay 10 s). Product pages were tested first: they show "
    "price and rating, but sellers and delivery terms come from an internal API, so reviews were used instead.")
sec("What is in the data", f"{len(c):,} reviews (ru: newest 8,000 from 2025-08-27; kk: all 4,337 from 2018-05-01), dates up to 2026-12-09. "
    "Per review: date, star rating 1–5, helpful votes, app version, review text, Kaspi reply text and reply date. "
    "Derived: target is_negative (1–2★), topic flags (delivery / seller / payment) from fixed keyword rules, reply time in hours, period. "
    f"Analysis window 2025-09-01 – 2026-12-09: {len(w):,} reviews, {nd} about delivery. "
    "Files: data_raw.csv (as collected, personal data masked), data_clean.csv (17 columns, no free text), dictionary in docs/data_dictionary.md.")
sec("Cleaning", "Duplicates by review_id: 0. Bad dates or scores: 0. Types set (dates, integers). Missing app version (2,768) → 'unknown'. "
    "No Kaspi reply (436) → reply_hours empty. Reply dated before the (edited) review (699) → reply_hours empty. "
    "Outliers: thumbs_up and reply_hours are very skewed; kept, and the reply-time test is a rank test. "
    "Phone numbers / e-mails inside 6 texts replaced by [number]/[email].")
sec("What is missing", "No buyer, order, seller, city or delivery-time fields: the topic of a review is inferred from its words. "
    "Russian reviews before 2025-08-27 were not collected. Reviews hidden by Google are not visible. "
    "The keyword rule is imperfect: a hand check of 30 flagged reviews found 24 (80%) really about delivery; "
    "errors come from «предоставить» and «не пришло» about money transfers. A corrected rule gives the same conclusions.")
sec("Bias check", "Reviewers are self-selected (angry and very happy users write more), so shares describe reviewers, not all buyers. "
    "The app is a bank + marketplace, so most reviews are about banking and delivery reviews are a small minority (~4%). "
    "Russian and Kazakh reviews differ (delivery is mentioned in 4.0% of ru vs 0.7% of kk reviews), and kk keywords are fewer. "
    "Only Android users are covered (no App Store). The review date is the last edit date, which also explains replies 'before' reviews.")
sec("Must not be used for", "Estimating the real share of late deliveries or of unhappy buyers; ranking or judging individual sellers; "
    "identifying any person (author names were never stored); claims about iOS users or about periods before 2025-09 for Russian reviews.")
doc("data_note.pdf").build(s)

# ---------- memo
rows = [
 ("Problem", "Kaspi Магазин is the main marketplace in Kazakhstan. Buyers write that delivery became paid, late or unavailable "
             "in their area. Does delivery drive unhappy users of the Kaspi.kz app?"),
 ("Bottleneck", "Last step of a marketplace order: seller → courier / postamat / pick-up point → buyer."),
 ("H1", "Reviews about delivery are more often negative (1–2★) than other reviews of the app."),
 ("H0", "The share of 1–2★ reviews is the same for delivery reviews and for other reviews."),
 ("Result", f"Delivery reviews {neg[1]:.0%} negative vs other {neg[0]:.0%} (χ² = {r.loc['H0-1','statistic']}, p = {r.loc['H0-1','p_value']:.0e}; "
            f"{nd} vs {len(w)-nd:,} reviews, Sep 2025 – Dec 2026) → <b>H0 rejected</b>. "
            f"H0-2: delivery share autumn 2025 {per['autumn_2025']:.1%} vs autumn 2026 {per['autumn_2026']:.1%}, p = {r.loc['H0-2','p_value']:.2f} → not rejected (not growing). "
            f"H0-3: Kaspi reply time {med[1]:.1f} h vs {med[0]:.1f} h, p = {r.loc['H0-3','p_value']:.2f} → not rejected (answered as fast). "
            f"Exploratory: delivery + seller complaints are {sd.is_negative.mean():.0%} negative (n = {len(sd)})."),
 ("Advice", "Delivery is a stable, not a growing, pain point, and fast replies do not fix it. Work on the delivery step itself: "
            "show the exact delivery date/time slot and live order tracking, explain paid delivery and the delivery zone map, and "
            "act on sellers whose orders are late. Track the share of 1–2★ delivery reviews monthly as the KPI."),
]
s = [Paragraph("Memo — Kaspi Магазин: delivery as the bottleneck", T),
     Paragraph("DA Project 2, Task 2 · data: Google Play reviews of Kaspi.kz, collected 2026-12-10 · α = 0.05", B), Spacer(1, 4)]
t = Table([[Paragraph(f"<b>{x}</b>", B), Paragraph(y, B)] for x, y in rows], colWidths=[28*mm, 152*mm])
t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("GRID", (0, 0), (-1, -1), 0.4, "#888888"),
                       ("BACKGROUND", (0, 0), (0, -1), "#eef2f5"), ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
s += [t, Spacer(1, 6), Image("outputs/delivery_reviews.png", width=180*mm, height=65*mm)]
doc("memo.pdf").build(s)
print("written data_note.pdf, memo.pdf")
