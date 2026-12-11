# Pre-registered hypotheses (fixed 2026-12-10, before any test was run)

**Company:** Kaspi.kz (Kaspi Магазин marketplace inside the Kaspi.kz super-app).
**Suspected bottleneck:** the last step of a marketplace order — delivery from the seller to the buyer
(courier, postamat, pick-up point, delivery fee, late or lost parcels).

**Data:** public Google Play reviews of `kz.kaspi.mobile` (ru + kk), collected 2026-12-10.
**Analysis window:** 2025-09-01 – 2026-12-09 (both languages are fully covered in this window;
Russian reviews before 2025-08-27 were not collected).
**Unit of analysis:** one review. **α = 0.05**, all tests two-sided.

**Topic rule (fixed before testing):** a review is `topic_delivery = 1` if its text matches
`достав|курьер|постамат|посылк|привез|не пришл|не пришел|не пришёл|не дош|самовывоз|пункт выдачи|отслеж|жеткіз|бадарка`
(case-insensitive). Words like «заказ» or «магазин» alone are NOT enough (too broad).

**Target:** `is_negative = 1` if the star rating is 1 or 2.

| # | H1 (what we expect) | H0 (what we test) | Test |
|---|---|---|---|
| H0-1 | Delivery reviews are more often negative than other reviews | Share of 1–2★ is the same in delivery and other reviews | χ² 2×2 |
| H0-2 | Delivery is a growing problem: its share of reviews is higher in autumn 2026 than in autumn 2025 | Share of delivery reviews is the same in 2025-09-01–12-09 and 2026-09-01–12-09 | χ² 2×2 |
| H0-3 | Kaspi answers delivery complaints more slowly | Distribution of reply time (hours) is the same for delivery and other reviews (replied reviews only) | Mann–Whitney U |

Wording: we report "H0 rejected / not rejected", never "proved".
No other hypotheses will be reported as confirmatory; anything else is labelled exploratory.
