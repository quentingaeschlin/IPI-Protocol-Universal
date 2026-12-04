<!-- Generated from g-mining.qmd by `quarto render`: edit the .qmd, not this file. -->

# The diamond case

This annex details two diamonds, one from a solar-powered mine in Botswana and one from a coal-powered operation, in a hand-written cohort of 102 with no PEFCR behind it, and their prices under the states. It supports [Three products, one rule](../whitepaper.md#three-products-one-rule). No PEFCR exists for diamonds: the six impact categories the products declare are this case's own choice, so the other ten are not covered.

## The context

Debswana, the diamond producer owned jointly by De Beers and the government of Botswana, began using solar power at its mines in 2023 and has pledged to be carbon neutral by 2030 (IDEX Online, 20 November 2023). Today a diamond from such a mine pays the same VAT rate as one extracted with coal-based energy elsewhere. The Botswana stone below is a hand-written product in the spirit of that effort; its figures are not Debswana's.

## The two diamonds

The IPI scores each producer on its own declared impacts, not on an industry or country average. Both scores are in the results ([Results for product category C32.12.11, worked precious stones](#results-for-product-category-c321211-worked-precious-stones)).

### The Botswana stone: solar power, recycled water

- **Energy mix:** 70% solar / 30% grid.
- **Water:** 90% recycling rate, primary data.
- **Logistics:** rail and sea.
- **Impact:** per carat, 0.57 of the cohort mean.

### The coal-powered stone

- **Energy mix:** 100% coal-fired grid.
- **Water:** open loop, secondary data.
- **Logistics:** air freight.
- **Impact:** per carat, 1.60 times the cohort mean, declared with industry-average data of good quality (DQR 2.6), which France prices at ×1.2. Its impact is 2.8 times the Botswana stone's; the bounded scale reads the gap as a smaller difference of score ([The formula](../annex/b-score.md#the-formula)).

## Prices under each state

### Results for product category C32.12.11, worked precious stones

The cohort mean is the mean of a cohort of 102: these two products plus the 100 synthetic stones of `data/case_study_c32-12-11_synthetic.json`. No PEFCR publishes a representative diamond, so the synthetic centre is the mean of the two hand-written products, and the scores are provisional. The whole cohort is a mock-up.

| Product Origin | IPI Score | Service Unit | Net Price (HT) | France (2.1 to 35 %) | Switzerland (2.6 to 20 %) |
| :--- | :--: | :--: | :--: | :--: | :--: |
| **Botswana (Solar)** | **72.60** | 1 carat | €5,572.44 | €5,878.92 (5.5 %) | €5,784.19 (3.8 %) |
| **Global (Coal)** | **122.95** | 1 carat | €5,572.44 | €6,965.55 (25 %) | €6,241.13 (12 %) |

Prices are in EUR in every column, Switzerland's included, so the states compare on one scale.

**For the shopper.** The two stones cost the same before VAT, €5,572.44 per carat, the median of the cohort, and sell at the same price today. Under France's IPI bins (its four rates plus two projected above the nominal), the Botswana stone would sell €1,086.63 per carat cheaper at the till, and would stay the cheaper one up to a pre-VAT price 18.5 % above the other's ([The break-even premium](../annex/d-vat.md#the-break-even-premium)). A producer's investment in cleaner energy and water would then show in its price.

**For the state.** The thresholds are solved for neutrality on this cohort ([Revenue neutrality](../annex/d-vat.md#revenue-neutrality)). With the mock-up sales volumes, France collects €4,445,030.01 by IPI bin against €4,441,198.25 at today's rates (+0.1 %); Switzerland is within -0.4 %.

![Five panels, one per state (France, Switzerland, fictive states A, B and C). In each, the state's VAT ladder rises as a step line from left to right, and every diamond of the cohort is a dot on it: the cleaner products, to the left, pay the lower rates in blue; the products around the cohort's 100 pay the nominal rate in grey; the dirtier products, to the right, pay the higher rates in orange. In fictive state C the top step becomes a rising line.](../figures/ladder_C32_12_11.svg)

*Where the 102 stones of the cohort sit on each state's VAT ladder: impact multiple (log scale) against the VAT rate paid; colour is the IPI bin, size is turnover.*

![Five panels, one per state. In each, one bar per IPI bin of the diamond cohort: the bins below the nominal rate lose receipts (blue bars below zero), the bins above it gain them (orange bars above zero), and the two sides cancel, so the gap to neutrality written on each panel is within a fraction of a percent.](../figures/receipts_C32_12_11.svg)

*Where the receipts move, by IPI bin: receipts by IPI bin minus receipts at today's rates, for the stones in each bin; the bars of a panel sum to the state's gap to neutrality.*

## Along the supply chain

VAT is charged at every sale along the chain, not only at the retail counter: when a rough stone is sold to a cutter, a cut stone to a jeweller, and a ring to a shopper. Each business pays VAT on what it buys and deducts it from the VAT it charges, so the rate on a stone it buys changes its cash flow, not its costs; what the state collects in the end is the ring's rate on the ring's price. The pull reaches the chain through the score instead. The stone's footprint is part of the ring's, so a jeweller that buys the cleaner stone lowers the ring's score and its rung, and sells it for less at the till. Every buyer along the chain has a reason to ask for the cleaner stone.

The score must also survive the chain. Stones are cut and polished in a few hubs, such as Surat and Antwerp, often traded in mixed parcels, and then set: a ring belongs to another product category than a loose stone. Keeping a stone's score through cutting and setting needs each step recorded, which is what the ledger proposed in [Passing scores down the supply chain](../annex/h-infrastructure.md#passing-scores-down-the-supply-chain) would do. Without it, a solar-mined stone could be swapped or diluted in transit.

## Producers abroad and the border

The IPI is not a border measure and does not answer the [EU Carbon Border Adjustment Mechanism (CBAM)](https://taxation-customs.ec.europa.eu/carbon-border-adjustment-mechanism_en). CBAM charges importers of certain goods for the carbon embedded in them; the IPI is an internal VAT rate that applies the same way to an imported and a domestic stone at the same score. What it offers a producer abroad is narrower:

1. **Scored on its own data.** A producer that declares verified primary data (the Protocol proposes recording it on [EBSI](https://ebsi.eu)) is scored on what it does, not on a country average.
2. **No origin penalty.** A clean producer abroad gets the same lower rate as a domestic producer at the same score; an inefficient domestic producer gets the same higher one.
3. **Demand for the cleaner product.** A lower VAT rate in export markets would raise demand for the cleaner stone. Whether that reaches the producing country's economy is an expectation, not a result of this case.

Whether a VAT rate that differs by how a product is made is compatible with WTO rules on like products is not settled; what the case law allows, and what it asks of the design, is in [Trade law](../annex/i-limitations.md#trade-law).

The commands that produce these tables and charts are in [Reproduce the figures](../annex/k-reproduce.md#reproduce-the-figures).
