<!-- Generated from k-reproduce.qmd by `quarto render`: edit the .qmd, not this file. -->

# Reproduce the figures

This annex gathers every command and data file used to produce the figures in the whitepaper ([What is demonstrated, and what is not](../whitepaper.md#what-is-demonstrated-and-what-is-not)) and the other annexes. Each command can be run from the repository root.

## The one command

`python3 tools/dossier.py` runs the full pipeline in order:

1. **Synthesise** the cohorts (`tools/synthesise.py`): generate the 100 synthetic products per product category.
2. **Benchmark** the thresholds (`tools/benchmark.py`): solve each state's IPI bins for revenue neutrality on every cohort.
3. **Provenance** (`tools/provenance.py`): stamp each data file with its checksum and the date of its last change.
4. **Parameters** (`tools/parameters.py`): check that the Protocol's parameters in `data/protocol_parameters.json` match the values in the code.
5. **Figures** (`tools/results.py`): compute every variable, table and chart.
6. **Render** (`quarto render`): produce the web pages and the print dossier.

It stops at the first step that fails and lists the files that changed.

## Changing a figure

Amend a record in `data/`, then run `python3 tools/dossier.py`. Every figure in the whitepaper, the annexes and the PDF follows from the data.

## The other commands

`python main.py` — score every product in `data/` against its product category (its CPA code), price one case study under each state, and print every IPI bin's range, VAT rate, products, mean pre-VAT price, units sold and receipts, then the receipts at today's rates, the receipts by IPI bin, and the gap between them.

`python main.py data/case_study_textile.json data/state_fr.json data/state_ch.json` — the T-shirt case study ([The T-shirt case](../annex/e-textile.md#the-t-shirt-case)), priced under France and Switzerland.

`python main.py data/case_study_batteries.json data/state_fr.json data/state_ch.json` — the e-bike battery case study ([The e-bike battery case](../annex/f-battery.md#the-e-bike-battery-case)), priced under France and Switzerland.

`python main.py data/case_study_botswana.json data/state_fr.json data/state_ch.json` — the diamond case study ([The diamond case](../annex/g-mining.md#the-diamond-case)), priced under France and Switzerland.

`python3 tools/synthesise.py` — write the synthetic cohorts into `data/`.

`python3 tools/sensitivity.py` — measure how receipts respond when demand shifts from the higher rungs to the lower ones, or when producers above the average cut their impact ([When the market moves](../annex/d-vat.md#when-the-market-moves)).

## The data files

Every data file says where its figures come from, what in it is a mock-up, and the date its content last changed; their provenance is in [Sources and data](../annex/j-sources.md#sources-and-data).

`case_study_textile.json` — the two T-shirt products (Circular-Local and Linear-Global).

`case_study_batteries.json` — the two e-bike battery packs (Long-Life Commuter and Budget Import).

`case_study_botswana.json` — the two diamond products (Botswana Solar-Minimizer and Global Coal-Maximized).

`case_study_c14-14-30_synthetic.json` — 100 synthetic T-shirts generated around the EU's representative product.

`case_study_c27-20-23_synthetic.json` — 100 synthetic battery packs generated around the batteries PEFCR's representative product.

`case_study_c32-12-11_synthetic.json` — 100 synthetic diamonds generated around a hand-written centre.

`pefcr_categories.json` — the product categories with their PEFCRs, their impact categories, synthetic centres and drawing parameters.

`protocol_parameters.json` — the Protocol's parameters (the scale's top, the trim, and the proposals no code implements yet); see [The Protocol's parameters](../annex/j-sources.md#the-protocols-parameters).

`schema_ipi.json` — the JSON schema for an IPI product declaration.

`state_fr.json` — France's VAT ladder (four existing rates plus two projected) and its design thresholds.

`state_ch.json` — Switzerland's VAT ladder and its design thresholds.

`state_fictive_5bins.json` — fictive state A's five-bin ladder (a capped top rung).

`state_fictive_7bins.json` — fictive state B's seven-bin ladder.

`state_fictive_open_top.json` — fictive state C's ladder with an open top rung ([The open top rung](../annex/d-vat.md#the-open-top-rung)).
