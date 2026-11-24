# Class-code check (review item #3), 24/11/2026

**Question.** Do the folder codes `fsg`, `fse`, `fss` in the DoMars16k archive mean gullies, slope streaks and mass wasting?

**Primary source.** Table 2 of Wilhelm et al. 2020 (§3.1, caption "Overview of the used landforms and classes"). The MDPI HTML page shows Table 2 only as an image, so we read the same table from the authors' repository: `github.com/thowilh/geomars`, `images/classes.png` (commit 18d8dd1f, 2020-12-08; file md5 0affc61a702b0272780d24b1d4b918ea).

Table 2, group "Slope Feature Landforms":

| Class | Abbreviation | # Samples (table) | # Files in archive |
|---|---|---|---|
| Gullies | fsg | 1,002 | 1,002 |
| Slope Streaks | fse | 1,074 | 1,073 |
| Mass Wasting | fss | 1,073 | 1,074 |

Other codes from the same table: Channel = `fsf` (Topographic Landforms), Mounds = `sfe`, Crater Field = `sfx`, Crater = `cra`. The 13 other classes match the archive counts exactly.

**Visual check.** 8 random patches per class (`class_codes_slope_samples.png`, made by `src/class_sheet.py`, seed 0, from data.zip md5 6457e1fa…): `fse` shows dark streaks on slopes (slope streaks), `fss` rugged slope debris (mass wasting), `fsg` gully channels, `fsf` channels.

**Verdict.** Mapping confirmed: `fsg` = gullies, `fse` = slope streaks, `fss` = mass wasting. Confidence: high (authors' table + visual check).

**Minor anomaly.** The table gives 1,074 / 1,073 for `fse` / `fss`; the archive holds 1,073 / 1,074. The names agree with the images, so we read this as a one-sample discrepancy in the table, not a swapped label. It does not affect the triage, since both classes are in the priority set.
