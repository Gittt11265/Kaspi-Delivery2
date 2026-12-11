# Sources

1. **Google Play — Kaspi.kz app reviews** (`kz.kaspi.mobile`), https://play.google.com/store/apps/details?id=kz.kaspi.mobile
   Downloaded 2026-12-10 with the open-source `google-play-scraper` Python package (scraper/collect_reviews.py), country = kz,
   languages ru and kk, sort = newest. 12,337 reviews (ru: newest 8,000, from 2025-08-27; kk: all 4,337, from 2018-05-01).
   Author names and avatars were not stored.
2. **kaspi.kz/robots.txt**, checked 2026-12-10: product pages allowed, Crawl-delay 10, Visit-time 04:00–08:45.
   A test of product pages (2026-12-10) showed that price, rating and review count are public, but sellers and delivery
   terms are loaded by an internal API and are not in the page. That is why reviews were used instead of product pages.
