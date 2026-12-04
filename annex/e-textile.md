<!-- Generated from e-textile.qmd by `quarto render`: edit the .qmd, not this file. -->

# The T-shirt case

This annex details the two T-shirts of [Three products, one rule](../whitepaper.md#three-products-one-rule), in their cohort of 102, and their prices under each state. Both products are mock-ups.

## The two T-shirts

The two shirts are the EU's representative T-shirt scaled down and up ([Results for product category C14.14.30, T-shirts](#results-for-product-category-c141430-t-shirts)). The descriptions below say what such products could be; they are illustrative.

### The Linear-Global shirt

- **Material:** virgin polyester.
- **Production:** a coal-powered factory in a region under high water stress.
- **Logistics:** air freight from Asia to Europe.
- **Data:** industry averages, of good quality (DQR 2.6).
- **Score:** 138.76. Its impact per wear is 2.27 times the cohort mean. France prices data of that level at ×1.2, so its ladder reads the shirt at 146.22.

### The Circular-Local shirt

- **Material:** 50% recycled cotton / 50% organic linen.
- **Production:** a closed water loop and 100% renewable energy, in the EU.
- **Logistics:** rail and electric truck.
- **Data:** the producer's own measured data, verified, of excellent quality (DQR 1.3). Recording it on [EBSI](https://ebsi.eu) is the Protocol's proposal.
- **Score:** 72.36. Its impact per wear is 0.57 times the cohort mean. Excellent data costs nothing in every state, so its ladders read the shirt at its own score.

## Prices under each state

Each state maps IPI bins to the rungs of its VAT ladder: its existing rates below the nominal rate, two projected rates above it, and thresholds solved for revenue neutrality on this cohort ([From score to VAT, with revenue neutrality](../annex/d-vat.md#from-score-to-vat-with-revenue-neutrality); [Revenue neutrality](../annex/d-vat.md#revenue-neutrality)).

### Results for product category C14.14.30, T-shirts

**The cohort.** The cohort mean is the mean of a cohort of 102: these two products plus the 100 synthetic T-shirts of `data/case_study_c14-14-30_synthetic.json`, generated around the EU's representative T-shirt (Apparel and Footwear PEFCR v3.1, Table 47, 45 uses). The two products are that representative product scaled: the Circular-Local shirt at 0.5 times it per use in every impact category, the Linear-Global one at 2 times. Their scores follow from that drawing rule. They illustrate the method and are not a finding about real shirts.

| Product Name | IPI Score | Service Units | Net Price (excl. Tax) | France (2.1 to 35 %) | Switzerland (2.6 to 20 %) |
| :--- | :--: | :--: | :--: | :--: | :--: |
| **Circular-Local** | **72.36** | 90 wears | €18.04 | €19.84 (10 %) | €18.73 (3.8 %) |
| **Linear-Global** | **138.76** | 20 wears | €18.04 | €24.35 (35 %) | €20.20 (12 %) |

Prices are in euros in every column, Switzerland's included, so that the states compare on one currency.

**For the shopper.** France moves the two shirts 25 VAT points apart. Both cost €18.04 before VAT, the median of the cohort; today, both at 20 %, they sell at €21.65. Under France's IPI bins they sell at €19.84 and €24.35: the Circular-Local shirt is €4.51 cheaper, 18.5 % less, and the shopper sees it in the price without reading a score. It would stay the cheaper one up to a pre-VAT price 22.7 % above the other's ([The break-even premium](../annex/d-vat.md#the-break-even-premium)); above that, the IPI narrows the gap without closing it.

**For the state.** The thresholds are solved for neutrality on this cohort ([Revenue neutrality](../annex/d-vat.md#revenue-neutrality)). With the mock-up sales volumes, France collects €17,308,543.87 by IPI bin against €17,321,411.27 at today's rates (-0.1 %); Switzerland is within +0.1 %. What the instrument costs to run, in verified declarations and the data that carry them, is not estimated ([What must exist for it to work](../whitepaper.md#what-must-exist-for-it-to-work)).

**The top of the scale.** The Linear-Global shirt is 2.27 times its cohort mean. Under a ladder with a single top rate, a shirt at twenty times the mean pays the same rate as one at five times; fictive state C's open top rung charges more with each doubling of the impact ([The open top rung](../annex/d-vat.md#the-open-top-rung)).

![Five panels, one per state (France, Switzerland, fictive states A, B and C). In each, the state's VAT ladder rises as a step line from left to right, and every T-shirt of the cohort is a dot on it: the cleaner products, to the left, pay the lower rates in blue; the products around the cohort mean pay the nominal rate in grey; the dirtier products, to the right, pay the higher rates in orange. In fictive state C the top step becomes a rising line.](../figures/ladder_C14_14_30.svg)

*Where the 102 T-shirts of the cohort sit on each state's VAT ladder: impact multiple (log scale) against the VAT rate paid; colour is the IPI bin, size is turnover.*

![Five panels, one per state. In each, one bar per IPI bin of the T-shirt cohort: the bins below the nominal rate lose receipts (blue bars below zero), the bins above it gain them (orange bars above zero), and the two sides cancel, so the gap to neutrality written on each panel is within a fraction of a percent.](../figures/receipts_C14_14_30.svg)

*Where the receipts move, by IPI bin: receipts by IPI bin minus receipts at today's rates, for the T-shirts in each bin; the bars of a panel sum to the state's gap to neutrality.*

## Durability

The IPI is counted per functional unit, for a T-shirt one wear ([The formula](../annex/b-score.md#the-formula)), so a shirt that lasts longer carries less impact per wear. The Protocol proposes one further step: a product whose [Digital Product Passport (DPP)](https://data.europa.eu/en/news-events/news/eus-digital-product-passport-advancing-transparency-and-sustainability) shows a high repairability score would have its IPI lowered. The code does not implement it; it scores a product once, from its declared impacts.

The command that reproduces these results is in [Reproduce the figures](../annex/k-reproduce.md#reproduce-the-figures).
