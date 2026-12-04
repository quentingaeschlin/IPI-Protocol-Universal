<!-- Generated from f-battery.qmd by `quarto render`: edit the .qmd, not this file. -->

# The e-bike battery case

This annex details two e-bike battery packs, a long-life commuter pack and a budget import pack, in their cohort of 102, a product category whose PEFCR has lapsed, and their prices under the states. It supports [Three products, one rule](../whitepaper.md#three-products-one-rule).

## The context

From 18 February 2027 every battery for light means of transport, such as an e-bike pack, carries a battery passport (Regulation (EU) 2023/1542, Art. 77(1)), as do electric-vehicle batteries and industrial batteries above 2 kWh. It is the first Digital Product Passport in force. It carries a carbon footprint declaration, not the PEF profile the IPI needs, so the IPI cannot yet be read from it ([Data infrastructure](../annex/h-infrastructure.md#data-infrastructure)). The declaration itself is phased in by battery category under Article 7, each date tied to the Commission's act on how to calculate it, and for light-means-of-transport batteries it comes after electric-vehicle batteries: a passport in February 2027 does not mean a verified footprint for every e-bike pack on that day.

The product category's PEFCR, "High Specific Energy Rechargeable Batteries for Mobile Applications" (v1.1, February 2020), was valid until 31 December 2021 and has not been renewed. The product category still scores, marked provisional.

## The two packs

Both packs are drawn around the PEFCR's e-mobility representative product (Table 28, page 80), per kWh delivered over the pack's life. Their scores are in the results ([Prices under each state](#prices-under-each-state)).

- **Long-Life Commuter Pack:** 0.6 times the representative product per kWh, 700 kWh delivered, verified primary data.
- **Budget Import Pack:** 1.8 times the representative product per kWh, 400 kWh delivered, industry-average data of good quality (DQR 2.6), which France prices at ×1.2.

**What the scores cover.** The PEFCR requires all sixteen impact categories in a PEF profile (Table 7), but its own benchmark reports thirteen under EF 2.0, and twelve of them carry over to EF 3.1. Both human toxicities, freshwater ecotoxicity and particulate matter are missing from the EU's figures, so the product category is scored on the twelve (`data/pefcr_categories.json`). The functional unit of 600 kWh used for the synthetic cohort is a mock-up of an e-bike pack; the PEFCR's e-mobility product delivers 8,000 kWh. A small pack carries more casing, battery management electronics and connectors per kWh than a vehicle battery, so its footprint per kWh would not scale from the vehicle's. The cohort is centred on the e-mobility product only for illustration: what the case shows is the ratios within the cohort, not its absolute values.

## Prices under each state

Product category C27.20.23, cohort of 102: these two packs and the 100 synthetic ones of `data/case_study_c27-20-23_synthetic.json`.

| Product | IPI | kWh delivered | Net (HT) | France (2.1 to 35 %) | Switzerland (2.6 to 20 %) |
| :--- | :--: | :--: | :--: | :--: | :--: |
| **Long-Life Commuter Pack** | **84.49** | 700 | €451.22 | €496.34 (10 %) | €468.37 (3.8 %) |
| **Budget Import Pack** | **137.38** | 400 | €451.22 | €609.15 (35 %) | €505.37 (12 %) |

Prices are in EUR in every column, Switzerland's included, so the states compare on one scale.

**For the shopper.** Both packs cost €451.22 before VAT, the median of the cohort; today, both at France's 20 %, they sell at €541.46. Under France's IPI bins they sell at €496.34 and €609.15: the long-life pack is €112.81 cheaper, and would stay so up to a pre-VAT price 22.7 % above the other's ([The break-even premium](../annex/d-vat.md#the-break-even-premium)). Per kWh delivered, the long-life pack is already the cheaper one before VAT (€0.64 against €1.13) and becomes clearly so after it (€0.71 against €1.52): the functional unit is where durability shows.

**For the state.** France collects €26,357,163.33 by IPI bin against €26,408,107.45 at today's rates on the cohort (-0.2 %); Switzerland is within +0.7 %. When consumers move a tenth of the malus units to the bonus packs, France's receipts fall 5.4 % until the thresholds are solved again ([When the market moves](../annex/d-vat.md#when-the-market-moves)).

![Five panels, one per state (France, Switzerland, fictive states A, B and C). In each, the state's VAT ladder rises as a step line from left to right, and every battery pack of the cohort is a dot on it: the cleaner products, to the left, pay the lower rates in blue; the products around the cohort's 100 pay the nominal rate in grey; the dirtier products, to the right, pay the higher rates in orange. In fictive state C the top step becomes a rising line.](../figures/ladder_C27_20_23.svg)

*Where the 102 packs of the cohort sit on each state's VAT ladder: impact multiple (log scale) against the VAT rate paid; colour is the IPI bin, size is turnover.*

![Five panels, one per state. In each, one bar per IPI bin of the battery pack cohort: the bins below the nominal rate lose receipts (blue bars below zero), the bins above it gain them (orange bars above zero), and the two sides cancel, so the gap to neutrality written on each panel is within a fraction of a percent.](../figures/receipts_C27_20_23.svg)

*Where the receipts move, by IPI bin: receipts by IPI bin minus receipts at today's rates, for the packs in each bin; the bars of a panel sum to the state's gap to neutrality.*

The commands that produce these tables and charts are in [Reproduce the figures](../annex/k-reproduce.md#reproduce-the-figures).
