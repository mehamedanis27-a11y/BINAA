"""
BINAA — Engine Module
Template matching algorithm, cost estimation, material selection
"""

from dataclasses import dataclass, field
from typing import Optional
from data import TEMPLATES, WILAYAS, COST_RATES, MATERIALS


# ─────────────────────────────────────────────────────────────────────────────
# PROJECT INPUT  (all user answers in one place)
# ─────────────────────────────────────────────────────────────────────────────
@dataclass
class ProjectInput:
    # Step 2 — Land
    land_width:  float = 0.0   # metres
    land_depth:  float = 0.0   # metres
    wilaya_code: int   = 16    # default: Alger
    zone_type:   str   = "urban"  # urban / peri_urban / rural

    # Step 3 — Budget
    budget_dzd:  int   = 0
    budget_tier: str   = "standard"  # economy / standard / premium

    # Step 4 — Family
    occupants:      int  = 4
    generations:    int  = 1
    has_commercial: bool = False
    has_garage:     bool = False
    has_courtyard:  bool = False

    # Step 5 — Style
    floor_count:  int = 1      # 0, 1, or 2
    roof_type:    str = "flat" # flat / pitched
    style_tag:    str = "modern"  # modern / traditional / rustic

    # Computed
    @property
    def gross_area(self) -> float:
        return self.land_width * self.land_depth

    @property
    def setback(self) -> dict:
        rules = {
            "urban":      {"front": 3.0, "sides": 1.5, "rear": 1.5},
            "peri_urban": {"front": 4.0, "sides": 2.0, "rear": 2.0},
            "rural":      {"front": 5.0, "sides": 2.5, "rear": 2.5},
        }
        return rules.get(self.zone_type, rules["urban"])

    @property
    def net_buildable_area(self) -> float:
        s = self.setback
        w = max(0, self.land_width  - s["sides"] * 2)
        d = max(0, self.land_depth  - s["front"] - s["rear"])
        return w * d

    @property
    def wilaya_tier(self) -> int:
        return WILAYAS.get(self.wilaya_code, {}).get("tier", 2)

    @property
    def wilaya_name(self) -> str:
        return WILAYAS.get(self.wilaya_code, {}).get("name", "?")


# ─────────────────────────────────────────────────────────────────────────────
# TEMPLATE MATCHING ENGINE
# ─────────────────────────────────────────────────────────────────────────────
@dataclass
class MatchScore:
    template:      dict
    total:         float
    area_fit:      float
    programme_fit: float
    budget_fit:    float
    style_fit:     float
    floor_fit:     float


def _derive_required_programme(p: ProjectInput) -> list[str]:
    """Map family inputs to a required list of room types."""
    rooms = []

    # Bedrooms
    if p.occupants <= 2:
        rooms += ["chambre"]
    elif p.occupants <= 4:
        rooms += ["chambre", "chambre"]
    elif p.occupants <= 6:
        rooms += ["chambre", "chambre", "chambre"]
    elif p.occupants <= 9:
        rooms += ["chambre", "chambre", "chambre", "chambre"]
    else:
        rooms += ["chambre"] * 5

    # Salons
    if p.generations >= 2:
        rooms += ["salon_g", "salon"]
    else:
        rooms += ["salon"]

    # Kitchen always
    rooms.append("cuisine")

    # Bathrooms: 1 per 2 bedrooms minimum
    n_beds = rooms.count("chambre")
    rooms += ["sdb"] * max(1, n_beds // 2)

    # Optional extras
    if p.has_commercial:
        rooms.append("local")
    if p.has_garage:
        rooms.append("garage")
    if p.has_courtyard:
        rooms.append("cour")
    if p.generations >= 3:
        rooms.append("suite")

    return rooms


def match_template(p: ProjectInput) -> tuple[dict, list[MatchScore]]:
    """
    Score all templates and return (best_template, all_scores_sorted).
    Scoring weights:
      area_fit      0.25  — does footprint fit the land?
      programme_fit 0.35  — does the programme match family needs?
      budget_fit    0.20  — can the budget cover this template?
      style_fit     0.10  — style match
      floor_fit     0.10  — floor count match
    """
    required = _derive_required_programme(p)
    net_area  = p.net_buildable_area
    tier      = p.wilaya_tier

    scores = []
    for t in TEMPLATES:
        # ── Area fit ──────────────────────────────────────────
        template_area = t["base_area"] * (t["floors"] + 1)
        if net_area <= 0:
            area_fit = 0.0
        else:
            ratio = min(net_area * (p.floor_count + 1), t["max_area"]) / \
                    max(template_area, 1)
            area_fit = max(0.0, min(1.0, 1.0 - abs(1.0 - ratio) * 1.5))

        # ── Programme fit ──────────────────────────────────────
        t_prog = t["programme"]
        matched = sum(1 for r in required if r in t_prog)
        programme_fit = matched / max(len(required), 1)

        # ── Budget fit ─────────────────────────────────────────
        est = _quick_cost_estimate(t, tier, p.budget_tier)
        if p.budget_dzd <= 0:
            budget_fit = 0.5
        elif p.budget_dzd >= est["total_high"]:
            budget_fit = 1.0
        elif p.budget_dzd >= est["total_low"]:
            budget_fit = 0.7
        else:
            budget_fit = max(0.0, p.budget_dzd / max(est["total_low"], 1))

        # ── Style fit ──────────────────────────────────────────
        style_fit = 1.0 if p.style_tag in t["style_tags"] else 0.3

        # ── Floor fit ──────────────────────────────────────────
        floor_fit = 1.0 if t["floors"] == p.floor_count else \
                    0.6 if abs(t["floors"] - p.floor_count) == 1 else 0.2

        # ── Commercial / garage hard filters ──────────────────
        if p.has_commercial and not t["has_commercial"]:
            programme_fit *= 0.3
        if p.has_garage and not t["has_garage"]:
            programme_fit *= 0.7
        if p.has_courtyard and not t["has_courtyard"]:
            style_fit *= 0.5

        total = (area_fit      * 0.25 +
                 programme_fit * 0.35 +
                 budget_fit    * 0.20 +
                 style_fit     * 0.10 +
                 floor_fit     * 0.10)

        scores.append(MatchScore(
            template=t, total=total,
            area_fit=area_fit, programme_fit=programme_fit,
            budget_fit=budget_fit, style_fit=style_fit,
            floor_fit=floor_fit
        ))

    scores.sort(key=lambda s: s.total, reverse=True)
    return scores[0].template, scores


# ─────────────────────────────────────────────────────────────────────────────
# COST ESTIMATION ENGINE
# ─────────────────────────────────────────────────────────────────────────────
def _quick_cost_estimate(template: dict, tier: int, budget_tier: str) -> dict:
    """Fast estimate used during matching (no full breakdown)."""
    rates = COST_RATES[tier]
    floors = template["floors"] + 1
    area   = template["base_area"] * floors

    finish_key = f"finitions_{budget_tier}"
    if finish_key not in rates:
        finish_key = "finitions_std"

    go_low  = area * rates["gros_oeuvre"][0]
    go_high = area * rates["gros_oeuvre"][1]
    fi_low  = area * rates[finish_key][0]
    fi_high = area * rates[finish_key][1]

    # Rough plumbing
    n_sdb = template["programme"].count("sdb")
    pl_low  = n_sdb * rates["plomberie_sdb"][0] + rates["plomberie_cui"][0]
    pl_high = n_sdb * rates["plomberie_sdb"][1] + rates["plomberie_cui"][1]

    subtotal_low  = go_low  + fi_low  + pl_low
    subtotal_high = go_high + fi_high + pl_high

    mo_factor = rates["main_oeuvre"]
    cont      = rates["contingency"]

    total_low  = subtotal_low  * (1 + mo_factor) * (1 + cont)
    total_high = subtotal_high * (1 + mo_factor) * (1 + cont)

    return {"total_low": total_low, "total_high": total_high}


def full_cost_estimate(template: dict, p: ProjectInput) -> dict:
    """
    Detailed cost breakdown by category.
    Returns dict with per-category (low, high) and totals.
    """
    rates  = COST_RATES[p.wilaya_tier]
    floors = template["floors"] + 1
    area   = template["base_area"] * floors
    footprint = template["base_area"]

    finish_key = f"finitions_{p.budget_tier}"
    if finish_key not in rates:
        finish_key = "finitions_std"

    roof_key = "toiture_tuile" if p.roof_type == "pitched" else "toiture_plate"

    n_sdb = template["programme"].count("sdb")
    n_cui = 1 if "cuisine" in template["programme"] else 0

    breakdown = {
        "Gros Oeuvre (structure)": (
            area * rates["gros_oeuvre"][0],
            area * rates["gros_oeuvre"][1],
        ),
        "Toiture": (
            footprint * rates[roof_key][0],
            footprint * rates[roof_key][1],
        ),
        "Finitions sols & murs": (
            area * rates[finish_key][0],
            area * rates[finish_key][1],
        ),
        "Plomberie sanitaire": (
            n_sdb * rates["plomberie_sdb"][0] + n_cui * rates["plomberie_cui"][0],
            n_sdb * rates["plomberie_sdb"][1] + n_cui * rates["plomberie_cui"][1],
        ),
        "Installation electrique": (
            area * rates["electricite"][0],
            area * rates["electricite"][1],
        ),
        "Ferronnerie & menuiserie": (
            area * rates["ferronnerie"][0],
            area * rates["ferronnerie"][1],
        ),
    }

    # Optional extras
    if template["has_garage"]:
        breakdown["Garage (infrastructure)"] = (350_000, 600_000)
    if p.has_commercial:
        breakdown["Amenagement local commercial"] = (180_000, 350_000)

    # Subtotals
    sub_low  = sum(v[0] for v in breakdown.values())
    sub_high = sum(v[1] for v in breakdown.values())

    mo_factor = rates["main_oeuvre"]
    mo_low    = sub_low  * mo_factor
    mo_high   = sub_high * mo_factor

    cont_low  = (sub_low  + mo_low)  * rates["contingency"]
    cont_high = (sub_high + mo_high) * rates["contingency"]

    breakdown["Main d'oeuvre"] = (mo_low, mo_high)
    breakdown["Imprevus (15%)"] = (cont_low, cont_high)

    total_low  = sub_low  + mo_low  + cont_low
    total_high = sub_high + mo_high + cont_high

    return {
        "breakdown":   breakdown,
        "total_low":   total_low,
        "total_high":  total_high,
        "total_mid":   (total_low + total_high) / 2,
        "built_area":  area,
        "cost_per_m2_low":  total_low  / max(area, 1),
        "cost_per_m2_high": total_high / max(area, 1),
    }


def get_budget_status(budget: int, cost: dict) -> tuple[str, str, str]:
    """
    Returns (status, color, message) based on budget vs estimate.
    status: "ok" / "tight" / "low" / "insufficient"
    """
    mid = cost["total_mid"]
    if budget >= cost["total_high"]:
        return "ok", "#16A34A", "Budget confortable — couverture complete des finitions choisies."
    elif budget >= cost["total_low"]:
        return "tight", "#D97706", "Budget juste — finitions economiques recommandees, pas de marge."
    elif budget >= cost["total_low"] * 0.8:
        return "low", "#EA580C", "Budget insuffisant — reduire la surface ou le nombre de niveaux."
    else:
        return "insufficient", "#DC2626", "Budget trop faible pour ce concept. Revoir les parametres."


# ─────────────────────────────────────────────────────────────────────────────
# MATERIAL SELECTION
# ─────────────────────────────────────────────────────────────────────────────
def get_materials(budget_tier: str, wilaya_tier: int) -> dict:
    """
    Return curated material list for the given budget tier.
    Filters availability based on wilaya tier.
    """
    base = MATERIALS.get(budget_tier, MATERIALS["standard"])
    result = {}
    for category, items in base.items():
        filtered = []
        for item in items:
            avail = item["avail"]
            # Tier 4 (rural) only gets "Partout" items for economy
            if wilaya_tier == 4 and budget_tier != "economy" and avail != "Partout":
                if "Sud" not in avail and "Ghardaia" not in avail:
                    continue
            filtered.append(item)
        if filtered:
            result[category] = filtered
    return result


# ─────────────────────────────────────────────────────────────────────────────
# BUDGET TIER CLASSIFIER
# ─────────────────────────────────────────────────────────────────────────────
def classify_budget_tier(budget_dzd: int, built_area: float) -> str:
    if built_area <= 0:
        return "standard"
    cost_per_m2 = budget_dzd / built_area
    if cost_per_m2 < 55_000:
        return "economy"
    elif cost_per_m2 < 85_000:
        return "standard"
    else:
        return "premium"


# ─────────────────────────────────────────────────────────────────────────────
# FLOOR PLAN SCALING
# ─────────────────────────────────────────────────────────────────────────────
def scale_template_to_land(template: dict, land_w: float, land_d: float) -> list[dict]:
    """
    Scale normalized template room coordinates (0–10 grid) to actual metres.
    Returns list of room dicts with real-world x, y, w, h in metres.
    """
    fp_w = template["footprint_w"]
    fp_d = template["footprint_d"]

    # How much of the land does the footprint occupy?
    scale_x = min(land_w * 0.85, fp_w) / fp_w
    scale_y = min(land_d * 0.85, fp_d) / fp_d
    scale   = min(scale_x, scale_y)

    # Offset to center on land
    offset_x = (land_w - fp_w * scale) / 2
    offset_y = (land_d - fp_d * scale) / 2

    scaled_rooms = []
    for room in template["rooms"]:
        scaled_rooms.append({
            **room,
            "real_x": offset_x + room["x"] * scale,
            "real_y": offset_y + room["y"] * scale,
            "real_w": room["w"] * scale,
            "real_h": room["h"] * scale,
            "area_m2": round(room["w"] * scale * room["h"] * scale, 1),
        })
    return scaled_rooms
