# The IPI Protocol

**A universal measuring rod for environmental fiscality.** Version 3.0.0. First published 1 March 2026.

A tax that charges the same rate on a clean product and on a dirty one tells the market that the difference does not matter. Value-added tax (VAT) does exactly that today.

The Induced Pollution Index (IPI) changes one thing. It scores each product against the other products of its own kind, on a scale from 0 to 200 where 100 is their average and lower is cleaner. A state then ties its VAT rates to ranges of that score instead of to kinds of goods: products well below the average pay a reduced rate, products around it pay today's rate, and products well above it pay more. The thresholds between the ranges are set so that the state collects what it collects today. Because the average is recomputed from the products on the market, a product that stands still drifts towards the higher rates.

This repository holds the whitepaper, its annexes, and the code that computes every figure they quote.

## What is here, and what is not

- **Demonstrated, in code.** A scoring engine and a fiscal simulator. The engine follows the EU's Product Environmental Footprint (PEF) method and reproduces the EU's published figure for its model T-shirt. The simulator solves a state's thresholds so that its receipts do not change: `python main.py` prints the receipts at today's rates and by IPI bin for 5 benchmarked states, within 0.8 %.
- **Mock-up.** The products scored are synthetic, their prices and sales volumes are invented for the simulation, the VAT rates above today's rates are projections, and three of the five states are fictive. Every data file says what in it is a mock-up. The VAT rates used here are for illustration purposes only.
- **Proposal.** Everything that would carry the score in practice: verified declarations, the Digital Product Passport, a registry, a published table of thresholds. None of it is built here.
- **Scope.** The IPI is a concept for any general consumption tax that sets a rate per product: a VAT, a GST or a sales tax. The texts use the EU's instruments because the EU built them first; a jurisdiction with its own indicator applies the same rule with its own.

What the IPI cannot do yet, and the questions it leaves open, are listed in [Annex I](annex/i-limitations.md).

## The rule on one shelf

Take two T-shirts in the same French shop. The first is made from recycled and organic fibres on renewable power; the second is virgin polyester from a coal-powered region, sent by air. Today both pay France's standard rate of 20 %. With rates by IPI bin, the two shirts sit at 10 % and 35 % in the same French shop ([Annex D](annex/d-vat.md)).

At the same pre-VAT price, €18.04, they sell today at €21.65 each and under the IPI at €19.84 and €24.35: the cleaner shirt is €4.51 cheaper. It stays the cheaper one up to a pre-VAT cost 22.7 % above the other's. That figure is set by the two VAT rates alone, so by the state's own ladder: no price enters it, and neither does the score ([The break-even premium](annex/d-vat.md#the-break-even-premium)).

The whitepaper works the same rule on e-bike battery packs and on diamonds, three product categories that have nothing in common.

## How it works

- **The score.** The IPI is a number from 0 to 200 where 100 is the mean of the product's own product category, keyed by its CPA code, the classification every EU PEFCR uses. The mean is trimmed of its dirtiest 20 %, so that no extreme product moves everyone else's score. A product's impacts are the sixteen impact categories of the PEF method, normalised and weighted with the EF 3.1 factors, exactly as the PEF method does ([Annex B](annex/b-score.md)).
- **The moving mean.** The mean moves as the product category improves. The IPI rewards beating one's own product category, not reaching a fixed line, so no score is good enough for good.
- **The VAT ladder.** Each state maps IPI bins to the rungs of its own VAT ladder: its existing reduced rates for the cleanest products, today's rate in the middle, and one or two projected rates above it for the dirtiest. The ladder, the bins and the thresholds are the state's; the IPI is only the measuring rod ([Annex D](annex/d-vat.md)).
- **Revenue neutrality.** The thresholds are solved so that the higher rates pay for the reduced ones. When consumers switch to cleaner products, receipts fall until the thresholds are solved again; `python tools/sensitivity.py` shows by how much ([Annex D](annex/d-vat.md#revenue-neutrality)).
- **Data quality.** Each product carries the data quality rating of its PEF study beside its score, and each state prices it on its own penalty ladder. A product that is not declared, or not declared well enough, pays the state's non-declaration rate, above every rate a declarer pays.
- **The cohorts.** No product category has a declared cohort yet. Until one does, each cohort here is the case study's products plus 100 synthetic products, generated around the EU's representative product where a PEFCR publishes one, with a floor and a long tail (`tools/synthesise.py`, [Annex C](annex/c-cohorts.md)).

## What it builds on

The IPI adds one rule on top of instruments that exist or are planned. The EU serves as the worked example of each.

- **The method:** the EU's [Product Environmental Footprint (PEF)](https://green-forum.ec.europa.eu/green-business/environmental-footprint-methods/pef-method_en) method, with the EF 3.1 reference package. A product declares every impact category its product category's PEFCR requires.
- **The carrier:** the [Digital Product Passport (DPP)](https://data.europa.eu/en/news-events/news/eus-digital-product-passport-advancing-transparency-and-sustainability), created by the [Ecodesign for Sustainable Products Regulation (ESPR)](http://data.europa.eu/eli/reg/2024/1781/oj). The first passport in force is the battery passport, from 18 February 2027 (Regulation (EU) 2023/1542, Art. 77(1)), which covers e-bike packs such as those of [Annex F](annex/f-battery.md). It carries a carbon footprint declaration, not yet the PEF profile the IPI needs.
- **The record (proposed):** [EBSI](https://ebsi.eu), a blockchain infrastructure for public services run by a consortium of EU Member States, to record certified scores and pass verified figures down the supply chain. Nothing of it is built ([Annex H](annex/h-infrastructure.md)).

## Read

- [`whitepaper.md`](whitepaper.md): the concept, the three cases, the objections, and what is demonstrated.
- [`FAQ.md`](FAQ.md): a few first questions answered.
- [`GLOSSARY.md`](GLOSSARY.md), Annex A: the terms and the symbols the whitepaper and the annexes use.
- [`/annex`](annex/): the annexes of the dossier, one file each:
  - [B](annex/b-score.md): the score, from data to 0–200;
  - [C](annex/c-cohorts.md): the synthetic cohorts;
  - [D](annex/d-vat.md): from score to VAT, with revenue neutrality solved and benchmarked on five states;
  - [E](annex/e-textile.md), [F](annex/f-battery.md), [G](annex/g-mining.md): the T-shirt, e-bike battery and diamond cases, all mock-ups scored in synthetic cohorts;
  - [H](annex/h-infrastructure.md): the data infrastructure the Protocol proposes;
  - [I](annex/i-limitations.md): what the IPI cannot do yet, and the open questions;
  - [J](annex/j-sources.md): every data file, where its figures come from, what in it is a mock-up, and when it last changed;
  - [K](annex/k-reproduce.md): every command and data file that reproduces the figures.
- [`/figures`](figures/): the charts, drawn by `tools/plots.py`: products on each state's ladder, and where the receipts move.
- [`CHANGELOG.md`](CHANGELOG.md): the versions, and what changes a score.

The whitepaper, the glossary and the annexes are written as `.qmd`; their `.md` files are generated from them, and [`dossier.qmd`](dossier.qmd) assembles them into the print dossier, where the annexes are lettered from A to K.

## Run

1. `python -m pip install -r requirements.txt`
2. `python main.py` scores the T-shirt case under France and Switzerland. `python main.py data/case_study_batteries.json` and `python main.py data/case_study_botswana.json data/state_fr.json data/state_fictive_7bins.json` run the other cases and states. The output labels today's rates CMO and rates by IPI bin FMO.
3. `python tools/sensitivity.py` shows how receipts respond when demand or supply moves.
4. `python -m pytest -q` runs the test suite. It also confirms that the synthetic cohorts, the solved thresholds and each data file's provenance match what the code writes.
5. `python3 tools/dossier.py` builds the dossier in one command. It regenerates the synthetic cohorts, solves the thresholds, stamps each data file's provenance, computes every figure, table and chart the texts quote, renders every document's `.md` from its `.qmd` and the print PDF `IPI-dossier.pdf`, and lists the files that changed. Run it after any change to the code or the data.

The one command needs [Quarto](https://quarto.org) 1.10.18 or later, with Typst (bundled) and the Libertinus fonts. `quarto render` on its own refuses figures that differ from what the code computes.

## Contribute

The open questions in [Annex I](annex/i-limitations.md#open-questions) are where the work is: life-cycle assessment, tax and trade law, public finance, and the data infrastructure. [CONTRIBUTING.md](CONTRIBUTING.md) says how to propose a change, and the [Code of Conduct](CODE_OF_CONDUCT.md) applies to every exchange.

## Credits

The AI systems, data and open-source projects behind the paper are credited in [CREDITS.md](CREDITS.md).

## Licence

- **The code, the tests and the data files:** the [MIT License](LICENSE).
- **The texts and the figures:** [CC BY 4.0](LICENSE-TEXTS.md). Anyone may share, translate and adapt them, with credit to the author.
