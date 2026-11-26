# Literature numbers used in the report (checked 2026-11-24)

Each number quoted in `docs/REPORT.md` that is not our own measurement. Checked against the primary text online on 24/11/2026 (Claude, web). Short quotes only.

| Number in report | Source | Where | Status |
|---|---|---|---|
| HiRISE: up to 28 Gb per image in as little as 6 s | McEwen et al. 2007, JGR 112, E05S02, doi:10.1029/2005JE002605 | abstract | checked |
| MRO passed 100 Tb returned, at the end of its 4th year at Mars (2010) | NASA JPL news, "NASA Mars Orbiter Speeds Past Data Milestone", March 2010, jpl.nasa.gov/news/nasa-mars-orbiter-speeds-past-data-milestone | text | checked |
| SOHO solid-state recorder: 2 Gbit | Curdt & Fleck 2015, "Solar and Galactic Cosmic Rays observed by SOHO", arXiv:1505.07952 (preprint, not peer-reviewed) | §2 | checked |
| SOHO SSR: 0.5 to 1.3 upsets per minute in normal conditions; rises from about 0.5 to over 1.3 per minute into the recent solar minimum (factor 2.5) | same | §2, §2.1 | checked. Assigning 0.5/min to solar maximum is our reading of "rises into solar minimum" (inferred) |
| 14 Jul 2000 (strongest event recorded by SOHO): peak 80 upsets/min, daily mean 33/min | same | §2.1 | checked. "Strongest recorded by SOHO", not the strongest storm ever |
| MEX/Rosetta EDAC count rate rises 4.7 ± 0.8 % per AU (GCR radial gradient) | Knutsen, Witasse, Sanchez-Cano, Lester, Wimmer-Schweingruber, Denis, Godfrey, Johnstone 2021, "Galactic cosmic ray modulation at Mars and beyond measured with EDACs on Mars Express and Rosetta", A&A 650, A165, doi:10.1051/0004-6361/202140767 | §3.3, §5 (Fig. 5 shows a 5.3 %/AU single fit; 4.7 ± 0.8 % is the final estimate) | checked. DOI corrected (v0.1 had 202040767) |
| MEX EDAC at Mars: 1.9 counts/day at solar minimum, 0.8 at solar maximum | same | §3.2, Fig. 4 | checked |
| DoMars16k: 16,150 patches, 163 CTX images, 15 classes, CC BY 4.0; DenseNet-161 micro-F1 93.62 | Wilhelm et al. 2020, Remote Sensing 12(23) 3981, doi:10.3390/rs12233981; Zenodo 4291940 | Table 4 | sourced in `docs/00_CADRAGE.md` (20/11) |
| Mars-Bench (`mb-domars16k`) keeps the original partition 11,305 / 3,231 / 1,614 | Purohit et al. 2025, "Mars-Bench", NeurIPS 2025 Datasets & Benchmarks, arXiv:2510.24010 | Table 1 (11,305 / 3,231 / 1,614); text: original splits preserved when available | checked 24/11 (review v0.2) |
| Codes `fsg`, `fse`, `fss` = gullies, slope streaks, mass wasting | Wilhelm et al. 2020, Table 2 (§3.1), read from the authors' repo `thowilh/geomars` `images/classes.png` | Table 2 | **checked 24/11** (`class_codes_check.md`) |
| Gullies show present-day activity (channel incision, mass movements) | Dundas, Diniega & McEwen 2015, "Long-term monitoring of martian gully formation and evolution with MRO/HiRISE", Icarus 251, 244–263, doi:10.1016/j.icarus.2014.05.013 | abstract | checked |
| Present-day slope activity on Mars (gullies, slope streaks, mass wasting) reviewed | Dundas et al. 2021, "Active Mars: A dynamic world", JGR Planets 126, e2021JE006876, doi:10.1029/2021JE006876 | review | checked (existence and scope; not each landform's section) |
| One-way Earth–Mars radio delay about 3 to 22 minutes (54.6 to 400.2 million km) | NASA, Mars Relay Network page, science.nasa.gov | text | checked 24/11 |
| Device sensitivity spread ("10 to 100×" in v0.2) | none found | — | **removed** from the report in v0.3 (not quantified) |
| DoMars16k authors at the Image Analysis Group, TU Dortmund University | Crossref record of doi:10.3390/rs12233981 | author affiliations | checked 26/11 (script fact-check) |
| SOHO launched 2 Dec 1995, located at L1 (~1.5 million km from Earth toward the Sun) | The Register, 3 Dec 2024 (news, secondary) | text | checked 26/11; confidence medium (secondary source); mission status in Nov 2026 not confirmed |
