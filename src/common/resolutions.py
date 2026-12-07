"""Group HPD free-text ``resolution_description`` values into outcome categories.

Rules are applied in order; the first match wins. Patterns were derived by inspecting
all distinct descriptions in the 2023-25 HEAT/HOT WATER data (28 distinct strings).
"""

from __future__ import annotations

import re

import pandas as pd

RESOLUTION_RULES: list[tuple[str, str]] = [
    ("duplicate", r"duplicate of"),
    ("violation_issued", r"violations? (?:were|was) (?:previously )?issued"),
    ("no_violation", r"did not violate|no violations were issued|heat was not required"),
    ("condition_corrected", r"verified that the (?:following conditions were corrected|complaint was addressed)"
                            r"|had been restored|indicated that the condition was corrected"),
    ("no_access", r"not able to gain access|unable to complete the inspection"),
    ("still_open", r"conditions are still open"),
    ("inspection_outcome_unstated", r"conducted or attempted to conduct an inspection"),
    ("administrative", r"closed this complaint administratively"),
]

#: Categories in which no inspector confirmed the condition (complaint closed without enforcement).
NOT_INSPECTED = ("no_access", "condition_corrected")


def classify_resolution(desc: pd.Series) -> pd.Series:
    text = desc.fillna("").str.lower()
    out = pd.Series("other", index=desc.index, dtype="object")
    unassigned = pd.Series(True, index=desc.index)
    for label, pattern in RESOLUTION_RULES:
        hit = unassigned & text.str.contains(pattern, regex=True, flags=re.IGNORECASE)
        out[hit] = label
        unassigned &= ~hit
    out[desc.isna()] = "missing"
    return out.astype("category")
