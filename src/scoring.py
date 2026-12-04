"""IPI scoring against the mean of a product's CPA category (#1, #2 decisions).

The score is common to every state and carries no data-quality factor (#87): each product carries its study's
data quality rating (DQR) and the split of its impact multiple into what it declares and what was filled, and
each state prices those on its own penalty ladder (src/penalty.py)."""
import math
from typing import Dict, List, Optional

from src.ipi_calculator import IPICalculator


def weighted_impact(impacts: Dict[str, float], functional_unit: float) -> float:
    """The weighted impact per functional unit: each impact divided by its EF 3.1 normalisation factor before its
    EF weight applies, as in the PEF method (#10). No data-quality factor: that is each state's (#87)."""
    if functional_unit <= 0:
        raise ValueError("Functional unit must be above 0")

    valid_categories = set(IPICalculator.WEIGHTING_FACTORS.keys())
    for key in impacts.keys():
        if key not in valid_categories:
            raise ValueError(f"Unknown impact category {key}")

    weighted_sum = 0.0
    for cat, value in impacts.items():
        normalized_value = value / IPICalculator.NORMALISATION_FACTORS[cat]
        weight = IPICalculator.WEIGHTING_FACTORS[cat]
        weighted_sum += normalized_value * (weight / 100)

    return weighted_sum / functional_unit


# The PEF method's data quality levels (Recommendation (EU) 2021/2279, Annex I, Table 22): the upper bound of each.
DQR_BANDS = (("excellent", 1.5), ("very_good", 2.0), ("good", 3.0), ("fair", 4.0), ("poor", 5.0))
DQR_LOW, DQR_HIGH = 1.0, 5.0
# The PEF's own line (Annex I, 4.6.5.4): every most relevant process reaches DQR 3.0 or better, even on default
# datasets, so a study whose DQR is above it is not a compliant PEF (#87).
COMPLIANT_DQR = 3.0


def dqr_band(dqr: float) -> str:
    """The PEF data quality level of a DQR: excellent up to 1.5, very good to 2.0, good to 3.0, fair to 4.0, poor above."""
    if isinstance(dqr, bool) or not isinstance(dqr, (int, float)) or not DQR_LOW <= dqr <= DQR_HIGH:
        raise ValueError(f"dqr {dqr!r} is not a number from {DQR_LOW:g} to {DQR_HIGH:g}")
    return next(band for band, high in DQR_BANDS if dqr <= high)


def category_mean(values: List[float]) -> float:
    """Calculate the arithmetic mean of a list of values."""
    if not values:
        raise ValueError("Cannot calculate mean of empty list")

    return math.fsum(values) / len(values)


def bounded_score(impact: float, mean: float) -> float:
    """IPI = SCALE_TOP r / (1 + r) with r = impact / mean: half the top at the mean, 0 at no impact, never the top."""
    if mean <= 0:
        raise ValueError("Mean must be above 0")

    if impact < 0:
        raise ValueError("Impact cannot be below 0")

    r = impact / mean
    score = SCALE_TOP * r / (1 + r)

    return round(score, 2)


def product_problem(product: Dict, categories: Dict) -> Optional[str]:
    """Check if a product can be scored and return the reason if not."""
    required_fields = ["cpa_code", "unit_type", "functional_unit", "dqr", "impacts"]
    for field in required_fields:
        if field not in product or product[field] is None or product[field] == "":
            return f"no {field}"

    cpa_code = product["cpa_code"]
    if cpa_code not in categories:
        return f"unknown cpa_code {cpa_code}"

    category_info = categories[cpa_code]
    if product["unit_type"] != category_info["unit_type"]:
        return f"unit_type {product['unit_type']} is not the category's {category_info['unit_type']}"

    if product["functional_unit"] <= 0:
        return "functional_unit must be above 0"

    try:
        dqr_band(product["dqr"])
    except ValueError as error:
        return str(error)

    if not product["impacts"] and not category_info.get("required_categories"):
        return "no impacts"

    valid_categories = set(IPICalculator.WEIGHTING_FACTORS.keys())
    for impact_name, impact_value in product["impacts"].items():
        if impact_name not in valid_categories:
            return f"unknown impact category {impact_name}"
        if impact_value < 0:
            return f"impact {impact_name} is below 0"

    return None


SCALE_TOP = 200.0
TRIM_SHARE = 0.20
TRIM_MIN = 20


def missing_categories(product: Dict, categories: Dict) -> List[str]:
    """The required categories a product leaves out; a declared zero is a claim, not a gap."""
    required = categories[product["cpa_code"]].get("required_categories") or []
    return sorted(set(required) - set(product["impacts"]))


def declared_means(products: List[Dict]) -> Dict[str, float]:
    """Per category, the mean of the values declared per functional unit; filled values never enter it."""
    values: Dict[str, List[float]] = {}
    for product in products:
        for cat, value in product["impacts"].items():
            values.setdefault(cat, []).append(value / product["functional_unit"])
    return {cat: category_mean(v) for cat, v in values.items()}


def declared_worst(products: List[Dict]) -> Dict[str, float]:
    """Per category, the highest value declared per functional unit: what a gap is filled with (#87)."""
    worst: Dict[str, float] = {}
    for product in products:
        for cat, value in product["impacts"].items():
            worst[cat] = max(worst.get(cat, 0.0), value / product["functional_unit"])
    return worst


def score_cohorts(products: List[Dict], categories: Dict) -> List[Dict]:
    """Each product's IPI against its category's mean, in the order given; a refused product carries its reason.

    A required category a product leaves out is filled at the highest value its cohort declares for it, per
    functional unit, so that leaving it out never costs less than declaring it (#87). A product is `compliant` when it
    fills nothing and its DQR is COMPLIANT_DQR or better; a product that is not stays out of the mean it is scored
    against, and every state charges it its non-declaration rate (src/neutral.py). Each result carries its DQR and band, and its impact multiple split
    into the declared part and the filled part, which a state prices on its penalty ladder (src/penalty.py).

    The 100 is a trimmed mean (#26): of the products eligible for the mean (those without a fill), the highest
    TRIM_SHARE of impacts, rounded down, are left out of it, when at least TRIM_MIN are eligible. A
    trimmed product is still scored and taxed in full; its result says `trimmed`.
    """
    problems = [product_problem(p, categories) for p in products]
    valid = [i for i, problem in enumerate(problems) if problem is None]
    by_code: Dict[str, List[int]] = {}
    for i in valid:
        by_code.setdefault(products[i]["cpa_code"], []).append(i)
    impacts: Dict[int, float] = {}
    filled: Dict[int, List[str]] = {}
    declared: Dict[int, float] = {}
    filled_impact: Dict[int, float] = {}
    for members in by_code.values():
        worst_declared = declared_worst([products[i] for i in members])
        for i in members:
            product = products[i]
            gaps = missing_categories(product, categories)
            undeclared = [cat for cat in gaps if cat not in worst_declared]
            if undeclared:
                problems[i] = f"no product in its cohort declares {', '.join(undeclared)}, so it cannot be filled"
                continue
            fill = {cat: worst_declared[cat] * product["functional_unit"] for cat in gaps}
            declared[i] = weighted_impact(product["impacts"], product["functional_unit"])
            filled_impact[i] = weighted_impact(fill, product["functional_unit"])
            impacts[i] = declared[i] + filled_impact[i]
            filled[i] = gaps
    cohorts: Dict[str, List[int]] = {}
    for i in impacts:
        cohorts.setdefault(products[i]["cpa_code"], []).append(i)
    means, trimmed = {}, set()
    for code, members in cohorts.items():
        complete = [i for i in members if not filled[i] and products[i]["dqr"] <= COMPLIANT_DQR] or members
        anchored = sorted(complete, key=lambda i: (impacts[i], i))
        cut = int(TRIM_SHARE * len(anchored)) if len(anchored) >= TRIM_MIN else 0
        trimmed.update(anchored[len(anchored) - cut:] if cut else [])
        means[code] = category_mean([impacts[i] for i in anchored[:len(anchored) - cut]])
    scored = []
    for i, (product, problem) in enumerate(zip(products, problems)):
        if problem is not None:
            scored.append({"name": product.get("name"), "ipi": None, "refused": problem})
            continue
        code = product["cpa_code"]
        scored.append({"name": product.get("name"), "cpa_code": code, "ipi": bounded_score(impacts[i], means[code]),
                       "cohort_size": len(cohorts[code]), "pefcr_status": categories[code]["pefcr_status"],
                       "filled": filled[i], "trimmed": i in trimmed, "impact_multiple": round(impacts[i] / means[code], 6),
                       "dqr": product["dqr"], "band": dqr_band(product["dqr"]),
                       "compliant": not filled[i] and product["dqr"] <= COMPLIANT_DQR,
                       "declared_multiple": declared[i] / means[code], "filled_multiple": filled_impact[i] / means[code]})
    return scored
