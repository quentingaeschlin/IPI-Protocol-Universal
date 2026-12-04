# Changelog

## Version policy

The version is `MAJOR.MINOR.PATCH`, in `src/__init__.py` and in the `protocol_version` of every data file.

* **MAJOR** changes what a score means: the curve, the anchor of 100, the impact categories, their normalisation or weighting, or which products enter the cohort mean. Scores are not comparable across a MAJOR change.
* **MINOR** adds without changing existing scores: a new category, a new state, a new tool, a new required field with a default.
* **PATCH** fixes texts, links or code without moving any published figure.

A republished cohort mean moves scores without changing the version: the IPI is a moving average by design. A data file states the cohort it was scored in.

## 3.0.0 (December 2026)

Every score moves: data quality leaves the score, and only compliant declarations enter the cohort mean. By the policy above this is a MAJOR change: 3.0.0. Scores are not comparable with 2.0.0.

* **One common score:** no data-quality factor enters the score. Each product carries the data quality rating of its PEF study beside its score, and each state prices the PEF's data quality levels on its own penalty ladder.
* **The non-declaration rate:** each state adds one rate above its VAT ladder for a product that is not a compliant declaration: a study above DQR 3.0, a required impact category left out, or no declaration. A gap is filled at the highest value its cohort declares, for the record only. Revenue neutrality is solved on the compliant declarations.
* **The break-even premium** is the core demonstration: (1 + r_bad) / (1 + r_good) - 1, shown on pairs of products at the same pre-VAT price, with a table for every pair of rungs on each ladder.
* **One whitepaper, lettered annexes:** the whitepaper is written as one document. The glossary becomes Annex A and ends with the notation. The former methodology, fiscal-model, case-study and technical documents become Annexes B to K, one file each, with cross-references by section and page.
* **Scope:** the IPI is set out as a concept for any general consumption tax, on goods and services alike, with the EU's instruments as the worked example. The open questions are split between those of the concept and those each jurisdiction answers.
* **Trade law:** the precedents of existing differentiated taxes, what WTO case law settles, what is arguable and what is untested, and the design rules that follow.
* **Gaming:** the texts propose a mean weighted by sales against flooding a product category with variants, and name notches at a threshold and the choice of product category as two narrower routes. The code keeps the unweighted trimmed mean.
* **Fix:** under an open top rung a declarer could be charged the non-declaration rate; it never is. The open-top passage counts compliant products only.
* **Facts checked:** of the 175 countries and territories that operate a VAT or a GST, 95 set a reduced rate above zero and 76 more zero-rate some domestic supplies (OECD, Annex Table A.1); EBSI is described as run by a consortium of Member States; the diamond case cites its source.
* **The accompanying documents:** the README, the FAQ, the contributing guide and the Code of Conduct are rewritten in the whitepaper's voice.
* **The cover** names the author, the version, the date, the licence, and the release or commit the dossier was built from: a clean build of a release tag reads "release 3.0.0", so a published build names its release.
* **Licences:** the texts and the figures are published under CC BY 4.0; the code, the tests and the data files stay under MIT.

Earlier in this cycle, with no score moving:

* **Sources and data as lists:** the data files and the Protocol's parameters print as lists, so nothing overflows the page; a parameter's value prints in its own unit (20 %, 1.0, 12 months) (#42).
* **The one command needs no local Quarto:** where Quarto is not installed, `python3 tools/dossier.py` runs itself in a local Docker image that carries Quarto, as the caller and without network; with neither, it stops before any step (#40).
* **The Protocol's parameters in one file:** `data/protocol_parameters.json` holds the scale's top, the data-quality coefficients, the gap fill, the trim, and the proposals no code implements yet (the certification cycle, the Worst-in-Class penalty, the VAT ceiling). Each names the code that implements it; the one command and the tests stop on a contradiction and list what is not implemented, and "Sources and data" prints the table (#33).
* **Every figure in the texts is computed:** the VAT ladders, nominal rates and design shapes, the penalties, the curve's points, the scenario sizes, the cohort parameters and the EF weights table come from the data files and the code; a typed figure fails the tests, except outside references (articles, tables, pages, versions, dates) and passages marked illustrative or cited (#33).
* **One scale top in the code:** `src/neutral.py` takes the score's top from `src/scoring.py` instead of repeating it (#33).
* **One command builds the dossier:** `python3 tools/dossier.py` regenerates the synthetic cohorts, solves the IPI thresholds, stamps each data file's provenance, computes every figure, table and chart, renders every `.md` and the print PDF, and lists the files that changed. CI runs it in place of a plain `quarto render`; `quarto render` alone still refuses stale figures (#32).
* **Provenance on every data file:** each `data/*.json` but the schema carries `provenance`: its title, its sources, what in it is a mock-up, the day its content last changed and the checksum of that content. A file edited without the one command fails the tests. `date` and `mockup` move there from `metadata` and from the state files' top level (#32).
* **Sources and data:** a new document lists every data file with its sources, date, mock-up status and checksum; the dossier's cover shows the commit it was built from in place of the "Captured" date (#32).
* **Charts:** for each cohort, where its products sit on each state's ladder, and where the receipts move by IPI bin, drawn as SVG by `tools/plots.py` (no plotting library, so CI checks them like every other figure) and embedded in the case studies and `fiscal-models/REVENUE_NEUTRAL.md` (#25).
* **Fix:** the case studies' product tables printed empty cells in the PDF dossier (Quarto drops a `var` inside a table cell); they are now filled by `tools/results.py` (#25).

## 2.0.0 (November 2026)

Every score moves: the 100 is now a trimmed mean, and the cohorts are redrawn. Scores are not comparable with 1.x.

* **The 100 is a trimmed mean:** the highest 20 % of a category's eligible penalised impacts are left out of the mean, when at least 20 products are eligible; trimmed products are still scored and taxed in full, and their result says `trimmed` (#26).
* **Synthetic cohorts with a floor and a long tail:** 100 products per category, drawn from a shifted log-normal multiplier (floor 0.3, sigma 1, median 1); prices fall mildly as impact rises (power -0.15). All three are assumptions, shown with their formulas in `methodology/SYNTHETIC_COHORTS.md` (#26).
* **Sensitivity:** `tools/sensitivity.py` adds the anchor case (one extreme product, trimmed against plain mean) and the flood case (dirty copies added to a cohort) (#26).
* **The dossier on Quarto:** the whitepaper, methodology, fiscal-model, technical-stack and case-study documents and LIMITATIONS are written as `.qmd`. Every figure they quote is computed by `tools/results.py` and read through `_variables.yml` and `_generated/`; claims that depend on a figure are checked before every render. `quarto render` writes each document's `.md` and the print dossier in the house style (#27).

## 1.1.0 (November 2026)

No score moves.

* **Open top tier:** a state may let its top rate rise with each doubling of a product's impact multiple, up to a ceiling it sets (`open_top`). Fictive state C (`data/state_fictive_open_top.json`) is fictive state A with 10 points per doubling and a 100 % ceiling, benchmarked with the other four (#23).
* **Impact multiple:** every score carries `impact_multiple`, its impact as a multiple of its cohort mean, and `python main.py` prints it (#23).
* **Sensitivity:** `tools/sensitivity.py` prints the rate by impact multiple under states A and C, and a tail case with one product ten times worse than today's worst (#23).
* **Texts:** the open top tier, where VAT should stop and where ecodesign rules take over (`fiscal-models/VAT_MODULATION.md`, section 5); the synthetic cohorts' missing tail and mean against median in `LIMITATIONS.md` (#23).

## 1.0.0 (November 2026)

The first public release (milestone 61).

* **Method:** the sixteen impacts are normalised with the EF 3.1 factors before the EF 3.1 weights apply, as the PEF method does; the method reproduces the single score of Table 47 of the Apparel and Footwear PEFCR v3.1 (#10).
* **The 100:** the mean of the category's cohort, data-quality penalty inside the impact, bounded curve 200 r / (1 + r) (#1).
* **Cohorts:** 25 synthetic products per category around the EU representative product where a PEFCR publishes one (#8).
* **Batteries:** a second PEFCR category, C27.20.23, whose PEFCR lapsed on 31 December 2021; scored provisional (#6).
* **Required categories:** a product must declare every impact category its category is scored on, as its PEFCR requires; a category left out is filled at 1.5 times the cohort's declared mean, so a product that declares nothing scores 120 (#20).
* **Fiscal model:** CMO (today's nominal rate) against FMO (IPI bins mapped to VAT values, with projected rates above the nominal); thresholds solved for revenue neutrality per state and cohort, four states benchmarked (#7, #16).
* **Sensitivity:** `tools/sensitivity.py` shows receipts under demand shifts and supply improvements (#20).
* **Texts:** every document describes the code as it is, names what is a proposal or a mock-up, and gathers the limitations in `LIMITATIONS.md` (#5, #18, #20).
