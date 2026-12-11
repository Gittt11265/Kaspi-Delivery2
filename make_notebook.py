"""Builds and executes analysis.ipynb (cleaning + 3 pre-registered tests)."""
import nbformat as nbf
from nbconvert.preprocessors import ExecutePreprocessor
C = []
md = lambda s: C.append(nbf.v4.new_markdown_cell(s))
code = lambda s: C.append(nbf.v4.new_code_cell(s))
md("""# Kaspi.kz — is delivery the bottleneck of Kaspi Магазин?
DA Project 2, Task 2. Data: public Google Play reviews of `kz.kaspi.mobile` (ru + kk), collected 2026-12-10.
Hypotheses were fixed before this analysis: see `docs/hypotheses.md`.

This notebook turns `data_raw.csv` (collected reviews, personal data masked) into `data_clean.csv`, then runs the three pre-registered tests.""")
code("""import re, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats
WIN_START, WIN_END = "2025-09-01", "2026-12-09 23:59:59"
ALPHA = 0.05
DELIVERY = r"достав|курьер|постамат|посылк|привез|не пришл|не пришел|не пришёл|не дош|самовывоз|пункт выдачи|отслеж|жеткіз|бадарка"
SELLER = r"продав|сатушы|возврат"          # exploratory only
PAYMENT = r"перевод|оплат|платеж|платёж|кредит|рассрочк|карт"  # exploratory only
log = []""")
md("## 1. Raw file\nAuthor names/avatars were never collected. Phone numbers and e-mails inside texts were masked by `scraper/mask_raw.py` (6 texts), so `data_raw.csv` is safe to publish.")
code("""raw = pd.read_csv("data_raw.csv", dtype=str)
print(raw.shape)
log.append(("raw rows", len(raw), "")); log.append(("texts with masked number/e-mail", 6, "privacy, scraper/mask_raw.py"))""")
md("## 2. Cleaning")
code("""df = raw.copy()
n0 = len(df)
df = df.drop_duplicates("review_id")
log.append(("duplicate review_id removed", n0 - len(df), "same review collected twice"))
# types
df["review_datetime"] = pd.to_datetime(df["at"], errors="coerce")
df["replied_datetime"] = pd.to_datetime(df["replied_at"], errors="coerce")
df["score"] = pd.to_numeric(df["score"], errors="coerce").astype("Int64")
df["thumbs_up"] = pd.to_numeric(df["thumbs_up"], errors="coerce").astype("Int64")
bad = df["review_datetime"].isna() | df["score"].isna() | ~df["score"].between(1, 5)
log.append(("rows with bad date/score removed", int(bad.sum()), "cannot be analysed"))
df = df[~bad]
# text: empty or emoji-only reviews keep their rating but have no topic
df["content"] = df["content"].fillna("").str.strip()
df["text_len"] = df["content"].str.len()
# derived columns
df["review_date"] = df["review_datetime"].dt.date.astype(str)
df["year_month"] = df["review_datetime"].dt.strftime("%Y-%m")
df["is_negative"] = (df["score"] <= 2).astype(int)
low = df["content"].str.lower()
df["topic_delivery"] = low.str.contains(DELIVERY).astype(int)
df["topic_seller"] = low.str.contains(SELLER).astype(int)
df["topic_payment"] = low.str.contains(PAYMENT).astype(int)
df["app_version"] = df["app_version"].fillna("unknown")
df["app_major"] = df["app_version"].str.extract(r"^(\\d+)")[0].fillna("unknown")
df["has_reply"] = df["replied_datetime"].notna().astype(int)
df["reply_hours"] = (df["replied_datetime"] - df["review_datetime"]).dt.total_seconds() / 3600
neg_rt = df["reply_hours"] < 0
log.append(("reply time < 0 set to missing", int(neg_rt.sum()), "reply edited before review edit"))
df.loc[neg_rt, "reply_hours"] = np.nan
df["in_window"] = df["review_datetime"].between(WIN_START, WIN_END).astype(int)
df["period"] = np.select(
    [df["review_datetime"].between("2025-09-01", "2025-12-09 23:59:59"),
     df["review_datetime"].between("2026-09-01", "2026-12-09 23:59:59")],
    ["autumn_2025", "autumn_2026"], default="other")
print(df.shape)""")
md("### Outliers\nScore is bounded 1–5. `thumbs_up` and `reply_hours` are heavily skewed: values are kept (they are real), and H0-3 uses a rank test that is robust to them.")
code("""print(df[["thumbs_up", "reply_hours", "text_len"]].describe(percentiles=[.5, .9, .99]).round(1))
q = df["reply_hours"].quantile(.99)
log.append(("reply_hours above 99th pct (kept)", int((df["reply_hours"] > q).sum()), f"> {q:.0f} h; rank test used"))""")
md("### Clean file\nThe clean file has no free text (privacy): the review text stays only in `data_raw.csv` (masked).")
code("""COLS = ["review_id", "lang", "review_date", "year_month", "score", "is_negative", "thumbs_up",
        "app_version", "app_major", "text_len", "topic_delivery", "topic_seller", "topic_payment",
        "has_reply", "reply_hours", "in_window", "period"]
clean = df[COLS].copy()
assert not clean["review_id"].duplicated().any()
clean.to_csv("data_clean.csv", index=False)
pd.DataFrame(log, columns=["step", "rows", "reason"]).to_csv("outputs/cleaning_log.csv", index=False)
print(clean.shape); pd.DataFrame(log, columns=["step", "rows", "reason"])""")
md("## 3. Checking the topic rule\nA random sample of 30 reviews flagged as delivery, read by hand, to estimate how often the rule is right.")
code("""w = df[df["in_window"] == 1]
smp = w[w["topic_delivery"] == 1].sample(30, random_state=7)
for t in smp["content"]: print("-", t[:140].replace("\\n", " "))""")
md("## 4. Pre-registered tests (window 2025-09-01 – 2026-12-09)")
code("""res = []
print("reviews in window:", len(w), "| delivery:", int(w.topic_delivery.sum()))
# H0-1
t1 = pd.crosstab(w["topic_delivery"], w["is_negative"])
chi, p, _, _ = stats.chi2_contingency(t1)
s = w.groupby("topic_delivery")["is_negative"].mean()
res.append(["H0-1", "share 1-2 stars: delivery = other", "chi-square", round(chi, 2), p,
            f"delivery {s[1]:.1%} vs other {s[0]:.1%} negative (n={int(w.topic_delivery.sum())} vs {int((w.topic_delivery==0).sum())})"])
# H0-2
a = w[w["period"] != "other"]
t2 = pd.crosstab(a["period"], a["topic_delivery"])
chi2_, p2, _, _ = stats.chi2_contingency(t2)
s2 = a.groupby("period")["topic_delivery"].mean()
res.append(["H0-2", "share of delivery reviews: autumn 2025 = autumn 2026", "chi-square", round(chi2_, 2), p2,
            f"2025: {s2['autumn_2025']:.1%} of {int((a.period=='autumn_2025').sum())} vs 2026: {s2['autumn_2026']:.1%} of {int((a.period=='autumn_2026').sum())}"])
# H0-3
r = w[w["reply_hours"].notna()]
x, y = r.loc[r.topic_delivery == 1, "reply_hours"], r.loc[r.topic_delivery == 0, "reply_hours"]
u, p3 = stats.mannwhitneyu(x, y, alternative="two-sided")
res.append(["H0-3", "reply time: delivery = other", "Mann-Whitney U", round(u, 1), p3,
            f"median {x.median():.1f} h vs {y.median():.1f} h (n={len(x)} vs {len(y)})"])
out = pd.DataFrame(res, columns=["hypothesis", "H0", "test", "statistic", "p_value", "effect"])
out["decision"] = np.where(out["p_value"] < ALPHA, "H0 rejected", "H0 not rejected")
out.to_csv("outputs/test_results.csv", index=False)
out""")
md("## 5. Figure")
code("""m = w.groupby("year_month").agg(n=("score", "size"), deliv=("topic_delivery", "mean"))
neg = w.groupby(["year_month", "topic_delivery"])["is_negative"].mean().unstack()
fig, ax = plt.subplots(1, 2, figsize=(11, 4))
ax[0].bar(m.index, m["deliv"] * 100, color="#4a7ab0"); ax[0].set_title("Share of reviews about delivery, %")
ax[0].tick_params(axis="x", rotation=90)
ax[1].plot(neg.index, neg[1] * 100, marker="o", label="delivery reviews")
ax[1].plot(neg.index, neg[0] * 100, marker="o", label="other reviews")
ax[1].set_title("Share of 1-2 star reviews, %"); ax[1].legend(); ax[1].tick_params(axis="x", rotation=90)
plt.tight_layout(); plt.savefig("outputs/delivery_reviews.png", dpi=150)""")
md("## 6. Exploratory (not pre-registered)")
code("""ex = w.groupby(["topic_delivery", "topic_seller", "topic_payment"]).agg(n=("score", "size"), neg=("is_negative", "mean")).round(3)
print(ex)
print(w.groupby("lang")[["topic_delivery", "is_negative"]].mean().round(3))""")
md("### Robustness of the topic rule (exploratory)\nHand check of the 30 sampled reviews: 24 of 30 (80%) are really about delivery. Errors: «предоставить» contains «достав» (3 cases) and «не пришло» about money transfers (3 cases). The pre-registered results above are kept as they are; here the tests are repeated with a corrected rule.")
code("""R2 = r"(?<!пре)(?<!пред)достав|курьер|постамат|посылк|привез|не дош|самовывоз|пункт выдачи|отслеж|жеткіз|бадарка"
w2 = w.assign(t2=w["content"].str.lower().str.contains(R2).astype(int))
p1 = stats.chi2_contingency(pd.crosstab(w2["t2"], w2["is_negative"]))[1]
a2 = w2[w2["period"] != "other"]; p2b = stats.chi2_contingency(pd.crosstab(a2["period"], a2["t2"]))[1]
print("corrected rule:", int(w2.t2.sum()), "reviews; negative share", w2.groupby("t2")["is_negative"].mean().round(3).to_dict(), "p =", f"{p1:.1e}")
print("autumn share", a2.groupby("period")["t2"].mean().round(4).to_dict(), "p =", round(p2b, 3))""")
md("## 7. Bias check\n- Reviewers are self-selected: angry and very happy users write more; results describe reviewers, not all buyers.\n- One review = one opinion, but Google may hide or merge spam reviews; we see only what Google Play serves.\n- Russian reviews before 2025-08-27 were not collected, so the window starts 2025-09-01.\n- The topic rule is keyword-based: it misses complaints without the keywords and catches some suggestions; precision was checked by hand on 30 reviews.\n- The app is a bank + marketplace; most reviews are about banking, so delivery reviews are a small minority.")
nb = nbf.v4.new_notebook(); nb["cells"] = C
ExecutePreprocessor(timeout=600, kernel_name="python3").preprocess(nb, {"metadata": {"path": "."}})
nbf.write(nb, "analysis.ipynb")
print("analysis.ipynb written and executed")
