<!-- Generated from b-score.qmd by `quarto render`: edit the .qmd, not this file. -->

# The score, from data to 0–200

This annex details the scoring method that the whitepaper describes in [The score](../whitepaper.md#the-score). It gives the formula, its parameters, how the quality of the data is recorded and priced, and the shape of the input.

## The formula

The IPI scores a product against the cohort mean of its product category, on a bounded scale from 0 to 200:

$$I = \frac{\sum_{i=1}^{16} (E_i / N_i \times W_i)}{FU}
\qquad
r = \frac{I}{\bar{I}_{cat}}
\qquad
S_{ipi} = 200 \times \frac{r}{1 + r}$$

**Impact per functional unit ($I$):** the 16 impacts, each divided by its EF 3.1 normalisation factor $N_i$ and multiplied by its EF weight $W_i$, summed, then divided by the functional unit. No data-quality factor enters it: the grade of the data travels beside the score, and each state prices it on its own penalty ladder ([Data quality and its price](#data-quality-and-its-price)).

**Functional unit ($FU$):** the service the product delivers, as the product category's PEFCR defines it. For textiles, number of wears; for mining, carats of polished diamond; for batteries, kWh delivered over the battery's life. A lower $FU$ (a disposable product) inflates the impact per unit of service.

**The bounded score ($S_{ipi}$):** with $r$ the ratio of the product's impact to the cohort mean, $S_{ipi} = 200\,r/(1+r)$. At the cohort mean the score is 100; below the mean it falls toward 0; above the mean it rises toward 200 without ever reaching it. Twice the mean scores 133, ten times 182. The order of products is never lost, and no clamp is needed. The price of boundedness is resolution at the top: the slope of the curve is 89 at half the mean and 1.65 at ten times it, so everything from three times the mean upwards scores 150 or more. A state whose top IPI bin cannot distinguish products at different multiples of the mean may open its top rung ([The open top rung](../annex/d-vat.md#the-open-top-rung)).

**Normalisation before weighting:** the 16 impacts come in 16 units (kg CO2 eq, CTUe, Pt, MJ, …), so each is first divided by its EF 3.1 normalisation factor, which makes them commensurable, and only then multiplied by its EF weight. Without this step the units decide which impact category counts, not the weights: for the EU's representative T-shirt, land use would outweigh climate change thirteen to one. The factors are the EF 3.1 reference package's, checked against Table 47 of the Apparel and Footwear PEFCR v3.1.

**What a result carries:** the score, the `cohort_size` (how many products made the mean), and the product category's `pefcr_status`. A product category with no approved PEFCR still scores, marked **provisional**: there is no official PEF rule to harness yet, and the result says so rather than hiding it. There is no minimum cohort size in the code; a cohort of one scores 100 by construction. A fiscal use would need one.

### The cohort mean and its trim

The cohort mean ($\bar{I}_{cat}$) is the mean of the impacts of the products scored in the same product category, **trimmed at the top**: the highest 20 % of them, rounded down, are left out of the mean when at least 20 products are eligible, and only a compliant declaration is eligible ([How it is calculated](#how-it-is-calculated)). A trimmed product is still scored and taxed in full; its result says `trimmed`. The trim makes the 100 resist the products a mean is most sensitive to, the extreme ones ([A trimmed mean](../annex/c-cohorts.md#a-trimmed-mean)).

Until a product category has a declared cohort, the code scores inside a synthetic one: 100 products per product category generated around the EU representative product where a PEFCR publishes one, and around a hand-written centre otherwise (`synthetic_centre` in `data/pefcr_categories.json`); they are mock-ups ([The shape: a rounded nose and a long tail](../annex/c-cohorts.md#the-shape-a-rounded-nose-and-a-long-tail)). On today's T-shirt cohort, where 45 of the 102 T-shirts are declared with data below the excellent level, the trimmed mean lands at 0.873 times the EU's representative T-shirt, which therefore scores 106.80.

The PEFCR guidance defines a product category's representative product as the average product sold on the EU market, real or virtual; the IPI computes that average from the products it has scored, and recomputes it as products enter and leave. A product category is a **CPA code** (`data/pefcr_categories.json`), the classification every PEFCR is written against; a product names its `cpa_code`, and its functional unit must be the category's.

### How much the cohort decides the score

Every score is a ratio to the cohort mean, so who is in the cohort matters as much as the product. Measured on the Circular-Local T-shirt (72.36 in its cohort of 102): 71.36 with 20 synthetic members removed, 72.12 with 50 removed, 79.71 when 10 very clean products join (each at 5 % of its impact). Removals barely move it in a cohort of this size; enough clean entrants, 23 of them, move it across a French bin.

The mean is a **moving average**: it moves as products enter, leave and improve, so a product's IPI changes from one publication to the next even if the product does not ([Reproduce the figures](../annex/k-reproduce.md#reproduce-the-figures)): when 3 T-shirts cut their impact by 40 %, the unchanged Circular-Local shirt goes from 72.36 to 73.19. A fiscal use needs rules the code does not set: who must join a cohort, its minimum size, how often the mean is republished, and how a taxpayer learns the denominator ([Open questions](../annex/i-limitations.md#open-questions)).

### What a product must declare

A PEF study under a PEFCR calculates the PEF profile with every impact category the PEFCR lists: all 16 for both the Apparel and Footwear PEFCR v3.1 (section 3.5, Table 11) and the batteries PEFCR v1.1 (Table 7). A product must declare every impact category its product category is scored on (`required_categories` in `data/pefcr_categories.json`).

An impact category a product leaves out is filled, and named in the result (`filled`), as [How it is calculated](#how-it-is-calculated) sets out. An impact category no product in the cohort declares cannot be filled, and a product missing it is refused. Without that rule, declaring less would lower a score: a product reporting one impact category of 16 would score 0.195 of the same product reporting all of them. Where the EU's own figures do not cover what the PEFCR requires, the row says so (`not_available`: for batteries, both human toxicities, freshwater ecotoxicity and particulate matter, which the PEFCR's benchmark does not report under EF 3.1 units), and the product category scores provisional. Diamonds have no PEFCR, hence no EU list; the six impact categories of the hand-written products are required, as a mock-up.

### Why not the EU's own benchmark figure

A published PEFCR carries a benchmark: the PEF study of its representative product, a virtual product modelled from default secondary datasets, with data quality as a gate (a minimum DQR) and no penalty, fixed as "Class C" when the PEFCR is published. The IPI's mean is of measured, declared products, recomputed as the cohort changes; their data quality ratings stay beside their scores, for each state to price. Two different means cannot both be 100, so the IPI keeps its own; the EU figure, when one exists, is kept in the product category table as reference data, never as the reference.

### Official impact weighting (EF 3.1)

The EF weighting set, applied after normalisation ([The formula](#the-formula)); the IPI prioritises impact categories as follows:

| Impact Category | Weight (%) | Unit |
| :---------------------------------- | :----------- | :------------------- |
| **Climate Change** | 21.06 | kg CO2 eq |
| **Fine Particulate Matter** | 8.96 | disease incidence |
| **Water Use** | 8.51 | m3 world eq |
| **Land Use** | 7.94 | pt (dimensionless) |
| **Resource Depletion (Minerals)** | 7.55 | kg Sb eq |
| **Acidification** | 6.20 | mol H+ eq |
| *Other 10 categories...* | *39.78* | \- |

## Data quality and its price

### How it is calculated

Every PEF study carries a data quality rating (DQR): the mean of four scores from 1 (best) to 5, for technological, geographical and time-related representativeness and for precision (Recommendation (EU) 2021/2279, Annex I, 4.6.5). The PEF method gives one DQR per study, the mean of its most relevant processes weighted by their share of the single score (4.6.8), and reads it in five levels (Table 22). A product carries its study's DQR (`dqr`), and its result carries the level (`band`). The common score does not change with it.

A study is a compliant declaration when its DQR is 3.0 or better and it reports every required impact category. That is the PEF's own line: for the processes that matter most, the data needs matrix requires DQR 3.0 or better even where default datasets are used (Annex I, 4.6.5.4), so a study above it has failed the method's minimum. A state prices the compliant levels on its penalty ladder ([The penalty ladder and the non-declaration rate](../annex/d-vat.md#the-penalty-ladder-and-the-non-declaration-rate)): to find a product's rung, it multiplies the product's impact multiple by the factor of its level and reads its VAT ladder at the score of that adjusted multiple. Every product that is not a compliant declaration pays the state's non-declaration rate, above every rung. The levels, and how France treats each:

| PEF data quality level | DQR | In France |
| :------------------------------------ | :----------- | :-------------------- |
| Excellent | up to 1.5 | factor 1 |
| Very good | 1.5 to 2.0 | factor 1.1 |
| Good | 2.0 to 3.0 | factor 1.2 |
| Fair | 3.0 to 4.0 | not compliant: 45 % |
| Poor | above 4.0 | not compliant: 45 % |
| A required impact category left out | any | 45 % |

An impact category a product must declare and leaves out is still filled, at the highest value its cohort declares for it, so that the product has a published score. The PEF method has no such rule, because a PEF study must apply every impact category without exclusion (Annex I, 3.2.3); the fill is the Protocol's. Products that are not compliant never enter the cohort mean. A declared zero is a claim the verifier must back, not a gap. A T-shirt that declares nothing scores 183.36 on the common scale, and pays the non-declaration rate, 45 % in France. A product that files nothing has no functional unit of its own either; it takes its product category's, and every required impact category is filled at the cohort's worst declared value per functional unit, which is that score. The fill is for the record, not for the rate: a product with any gap pays the non-declaration rate whatever its filled score, so the fill changes no tax. It keeps every product on one published scale, and it means that leaving a category out can never show a better score than declaring it.

### What it costs

Data quality moves a product up the state's scale, and a missing declaration takes it off the ladder:

- **Excellent data** (a product at its category's mean): 100. In France's bins solved for the T-shirt cohort it falls in the bin 89.0 to 106.8, at 20 % (nominal).
- **Good data** (the same product, DQR from 2.0 to 3.0): France multiplies its impact by 1.2, so its ladder reads 109.09, in the bin 106.8 to 133.6, at 25 % (projected).
- **No compliant declaration** (DQR above 3.0, a gap, or nothing): 45 %, whatever its score.

An expired **PEFCR** is a different matter: when a product category's rule has lapsed (the batteries PEFCR, on 31 December 2021), its products are not penalised; the product category scores and is marked provisional (`pefcr_status: expired`), because no approved EU rule covers it.

### Proposals beyond the code

The Protocol proposes that every IPI certification anchored on the EBSI ledger ([The ledger the Protocol proposes](../annex/h-infrastructure.md#the-ledger-the-protocol-proposes)) carry a **Validity Timestamp**. Today the code knows each product's DQR and no dates.

- **Standard cycle:** 12 months from the date of verification.
- **Warning phase:** at T-minus 30 days, the Digital Product Passport (DPP, [Data infrastructure](../annex/h-infrastructure.md#data-infrastructure)) triggers an automated alert to the manufacturer's EU Digital Identity Wallet.

To return to a better data quality level, the actor must submit a new **primary data** audit, have it verified by an authorized certification body, and record the new Verifiable Credential on the ledger.

Because declaring is the entry price to every rung below the non-declaration rate, the route to a compliant declaration must stay within reach of the smallest producers: as simple and as cheap as the self-declaration a simple product needs for its CE marking. The Protocol also proposes **safe harbors** for SMEs: simplified primary data templates for small-scale actors, and collective primary data for local clusters (e.g., an organic farming cooperative) that can certify a shared cluster IPI to reduce individual audit costs.

## The input a passport would carry

The IPI engine is meant to take its input from the [Digital Product Passport (DPP)](https://data.europa.eu/en/news-events/news/eus-digital-product-passport-advancing-transparency-and-sustainability); today no passport carries a PEF profile (the battery passport, from 18 February 2027, carries a carbon footprint declaration), so the engine reads the `data/case_study_*.json` files. Their exact shape is `data/schema_ipi.json`. Below is a simplified representation of an IPI-compliant data packet as a passport could carry it; the `@context` address points to the Protocol's public code as a placeholder, since no context document is published:

``` json
{
  "@context": "https://github.com/quentingaeschlin/IPI-Protocol-Universal",
  "product_id": "urn:gs1:21:7612345678901",
  "protocol_version": "3.0.0",
  "product": {
    "name": "Circular T-Shirt",
    "cpa_code": "C14.14.30",
    "base_price_ht": 25.0,
    "functional_unit": 90,
    "unit_type": "number_of_wears",
    "dqr": 1.3,
    "impacts": { "climate_change": 8.82, "water_use": 32.0, "...": "every category in the category's required_categories" }
  }
}
```

The revenue simulation adds `sales` (units sold) to each product; it is illustrative and not part of what a passport would carry.

Note on Interoperability: the Protocol proposes JSON-LD structures for integration with GS1 Digital Links and EBSI; none is implemented here.
