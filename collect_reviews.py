"""Collect public Google Play reviews of the Kaspi.kz app (kz.kaspi.mobile).
Run on 2026-12-10 in Termux (Android):  pip install google-play-scraper && python collect_reviews.py
Author names and avatars are dropped on purpose (no personal data).
Russian: newest 8,000 reviews (cap of 40 pages x 200); Kazakh: all reviews available."""
import csv, time, datetime as dt
from google_play_scraper import reviews, Sort
APP = "kz.kaspi.mobile"
OUT = f"raw_reviews_{dt.date.today()}.csv"
COLS = ["review_id","lang","at","score","thumbs_up","app_version","content","reply_content","replied_at"]
rows, seen = [], set()
for lang in ["ru", "kk"]:
    token = None
    for _ in range(40):
        res, token = reviews(APP, lang=lang, country="kz", sort=Sort.NEWEST, count=200, continuation_token=token)
        for r in res:
            if r["reviewId"] in seen:
                continue
            seen.add(r["reviewId"])
            rows.append({"review_id": r["reviewId"], "lang": lang, "at": r["at"], "score": r["score"],
                         "thumbs_up": r["thumbsUpCount"], "app_version": r.get("reviewCreatedVersion"),
                         "content": r["content"], "reply_content": r.get("replyContent"),
                         "replied_at": r.get("repliedAt")})
        print(lang, len(rows), res[-1]["at"] if res else "-", flush=True)
        if not res or token is None:
            break
        time.sleep(2)
with open(OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=COLS); w.writeheader(); w.writerows(rows)
print("saved:", OUT, "rows:", len(rows))
