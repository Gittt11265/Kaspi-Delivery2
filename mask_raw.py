"""Mask phone numbers and e-mails inside review texts. Usage: python mask_raw.py raw_reviews_2026-12-10.csv ../data_raw.csv"""
import re, sys
import pandas as pd
PHONE = re.compile(r"(?:\+?\d[\d\s\-()]{8,}\d)")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
raw = pd.read_csv(sys.argv[1], dtype=str)
mask = lambda s: PHONE.sub("[number]", EMAIL.sub("[email]", s)) if isinstance(s, str) else s
before = raw["content"].copy()
for c in ["content", "reply_content"]:
    raw[c] = raw[c].map(mask)
raw.to_csv(sys.argv[2], index=False)
print("masked texts:", int((before != raw["content"]).sum()))
