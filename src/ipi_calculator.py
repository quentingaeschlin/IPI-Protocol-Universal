from typing import ClassVar, Dict


class IPICalculator:
    """
    The IPI's constants: the 16 Environmental Footprint (EF 3.1) impact categories with the
    official JRC weighting factors. The scoring itself is
    in src/scoring.py: a product is scored against the mean of its CPA category.
    """

    # EF 3.1 weighting factors, in percent (European Commission, JRC); they sum to 100 and apply to
    # normalised values (#10).
    WEIGHTING_FACTORS: ClassVar[Dict[str, float]] = {
        "climate_change": 21.06,
        "ozone_depletion": 6.31,
        "ionising_radiation": 5.01,
        "photochemical_ozone_formation": 4.78,
        "particulate_matter": 8.96,
        "human_toxicity_cancer": 2.13,
        "human_toxicity_non_cancer": 1.84,
        "acidification": 6.20,
        "eutrophication_freshwater": 2.80,
        "eutrophication_marine": 2.96,
        "eutrophication_terrestrial": 3.71,
        "ecotoxicity_freshwater": 1.92,
        "land_use": 7.94,
        "water_use": 8.51,
        "resource_use_minerals_metals": 7.55,
        "resource_use_fossils": 8.32
    }

    # EF 3.1 normalisation factors (European Commission, JRC, EF 3.1 reference package), one per weighted
    # category. Each impact is divided by its factor before the weight applies, as in the PEF method, so
    # the sixteen are commensurable; checked against the characterised and normalised columns of the
    # Apparel and Footwear PEFCR v3.1, Table 47 (#10).
    NORMALISATION_FACTORS: ClassVar[Dict[str, float]] = {
        "climate_change": 7.55e3,
        "ozone_depletion": 5.23e-2,
        "ionising_radiation": 4.22e3,
        "photochemical_ozone_formation": 4.06e1,
        "particulate_matter": 5.95e-4,
        "human_toxicity_cancer": 1.73e-5,
        "human_toxicity_non_cancer": 1.29e-4,
        "acidification": 5.56e1,
        "eutrophication_freshwater": 1.61,
        "eutrophication_marine": 1.95e1,
        "eutrophication_terrestrial": 1.77e2,
        "ecotoxicity_freshwater": 5.67e4,
        "land_use": 8.19e5,
        "water_use": 1.15e4,
        "resource_use_minerals_metals": 6.36e-2,
        "resource_use_fossils": 6.50e4
    }

