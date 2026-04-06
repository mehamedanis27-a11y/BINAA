"""
BINAA — Data Module
All static data: templates, wilayas, cost rates, materials
"""

# ─────────────────────────────────────────────────────────────────────────────
# WILAYA DATABASE  (58 wilayas, grouped into 4 cost tiers)
# ─────────────────────────────────────────────────────────────────────────────
WILAYAS = {
    # Tier 1 — Algiers Metro (highest costs)
    16: {"name": "Alger",        "name_ar": "الجزائر",    "tier": 1, "region": "Nord"},
    9:  {"name": "Blida",        "name_ar": "البليدة",     "tier": 1, "region": "Nord"},
    35: {"name": "Boumerdes",    "name_ar": "بومرداس",    "tier": 1, "region": "Nord"},
    42: {"name": "Tipaza",       "name_ar": "تيبازة",     "tier": 1, "region": "Nord"},
    # Tier 2 — Large cities
    31: {"name": "Oran",         "name_ar": "وهران",      "tier": 2, "region": "Ouest"},
    25: {"name": "Constantine",  "name_ar": "قسنطينة",    "tier": 2, "region": "Est"},
    23: {"name": "Annaba",       "name_ar": "عنابة",      "tier": 2, "region": "Est"},
    19: {"name": "Setif",        "name_ar": "سطيف",       "tier": 2, "region": "Est"},
    6:  {"name": "Bejaia",       "name_ar": "بجاية",      "tier": 2, "region": "Nord-Est"},
    15: {"name": "Tizi-Ouzou",   "name_ar": "تيزي وزو",   "tier": 2, "region": "Nord"},
    # Tier 3 — Medium cities
    5:  {"name": "Batna",        "name_ar": "باتنة",      "tier": 3, "region": "Est"},
    7:  {"name": "Biskra",       "name_ar": "بسكرة",      "tier": 3, "region": "Sud-Est"},
    1:  {"name": "Adrar",        "name_ar": "أدرار",      "tier": 3, "region": "Sud"},
    45: {"name": "Naama",        "name_ar": "النعامة",    "tier": 3, "region": "Ouest"},
    20: {"name": "Saida",        "name_ar": "سعيدة",      "tier": 3, "region": "Ouest"},
    22: {"name": "Medea",        "name_ar": "المدية",     "tier": 3, "region": "Nord"},
    26: {"name": "Mostaganem",   "name_ar": "مستغانم",    "tier": 3, "region": "Ouest"},
    28: {"name": "M'Sila",       "name_ar": "المسيلة",    "tier": 3, "region": "Centre"},
    29: {"name": "Mascara",      "name_ar": "معسكر",      "tier": 3, "region": "Ouest"},
    # Tier 4 — Rural / South
    11: {"name": "Tamanrasset",  "name_ar": "تمنراست",    "tier": 4, "region": "Grand Sud"},
    33: {"name": "Illizi",       "name_ar": "إليزي",      "tier": 4, "region": "Grand Sud"},
    30: {"name": "Ouargla",      "name_ar": "ورقلة",      "tier": 4, "region": "Sud"},
    47: {"name": "Ghardaia",     "name_ar": "غرداية",     "tier": 4, "region": "Sud"},
    3:  {"name": "Laghouat",     "name_ar": "الأغواط",    "tier": 4, "region": "Sud"},
}
# Fill remaining wilayas at tier 3
for w in [2,4,8,10,12,13,14,17,18,21,24,27,32,34,36,37,38,39,40,41,43,44,46,48]:
    if w not in WILAYAS:
        WILAYAS[w] = {"name": f"Wilaya {w:02d}", "name_ar": f"ولاية {w}", "tier": 3, "region": "Centre"}

# ─────────────────────────────────────────────────────────────────────────────
# COST RATES  (DZD per m² of built area, 2025 estimates)
# ─────────────────────────────────────────────────────────────────────────────
# Structure: tier -> category -> (low, high)
COST_RATES = {
    1: {  # Algiers Metro
        "gros_oeuvre":    (60_000, 75_000),
        "toiture_plate":  (10_000, 14_000),
        "toiture_tuile":  (14_000, 20_000),
        "finitions_eco":  (18_000, 22_000),
        "finitions_std":  (28_000, 36_000),
        "finitions_prem": (50_000, 70_000),
        "plomberie_sdb":  (220_000, 300_000),   # per SDB
        "plomberie_cui":  (150_000, 200_000),   # per cuisine
        "electricite":    (1_800, 2_400),        # per m²
        "ferronnerie":    (1_200, 1_800),        # per m²
        "main_oeuvre":    0.24,                  # % of material cost
        "contingency":    0.15,
    },
    2: {  # Large cities
        "gros_oeuvre":    (50_000, 65_000),
        "toiture_plate":  (8_500,  12_000),
        "toiture_tuile":  (12_000, 17_000),
        "finitions_eco":  (15_000, 19_000),
        "finitions_std":  (24_000, 32_000),
        "finitions_prem": (42_000, 58_000),
        "plomberie_sdb":  (180_000, 250_000),
        "plomberie_cui":  (120_000, 170_000),
        "electricite":    (1_500, 2_000),
        "ferronnerie":    (1_000, 1_500),
        "main_oeuvre":    0.22,
        "contingency":    0.15,
    },
    3: {  # Medium cities
        "gros_oeuvre":    (42_000, 56_000),
        "toiture_plate":  (7_000,  10_000),
        "toiture_tuile":  (10_000, 14_000),
        "finitions_eco":  (13_000, 16_000),
        "finitions_std":  (20_000, 27_000),
        "finitions_prem": (35_000, 48_000),
        "plomberie_sdb":  (150_000, 210_000),
        "plomberie_cui":  (100_000, 140_000),
        "electricite":    (1_200, 1_700),
        "ferronnerie":    (800,   1_200),
        "main_oeuvre":    0.20,
        "contingency":    0.15,
    },
    4: {  # Rural / South
        "gros_oeuvre":    (38_000, 50_000),
        "toiture_plate":  (6_000,  9_000),
        "toiture_tuile":  (8_500,  12_000),
        "finitions_eco":  (11_000, 14_000),
        "finitions_std":  (17_000, 23_000),
        "finitions_prem": (28_000, 40_000),
        "plomberie_sdb":  (130_000, 180_000),
        "plomberie_cui":  (90_000,  120_000),
        "electricite":    (1_000, 1_400),
        "ferronnerie":    (700,   1_000),
        "main_oeuvre":    0.18,
        "contingency":    0.15,
    },
}

# ─────────────────────────────────────────────────────────────────────────────
# FLOOR PLAN TEMPLATES
# Each template defines rooms as normalized grid positions (0–10 x 0–10)
# that get scaled to actual land dimensions at runtime.
# Room fields: id, name_fr, name_ar, x, y, w, h, floor, color
# ─────────────────────────────────────────────────────────────────────────────
ROOM_COLORS = {
    "salon":     "#E3F2FD",
    "salon_g":   "#BBDEFB",
    "chambre":   "#F3E5F5",
    "cuisine":   "#FFF9C4",
    "sdb":       "#E0F2F1",
    "entree":    "#F5F5F5",
    "garage":    "#EFEBE9",
    "terrasse":  "#E8F5E9",
    "bureau":    "#FBE9E7",
    "couloir":   "#FAFAFA",
    "local":     "#FFF3E0",
    "cour":      "#E8F5E9",
    "suite":     "#EDE7F6",
    "buanderie": "#F9FBE7",
}

TEMPLATES = [
    {
        "id": "T01", "name": "Villa rurale R+0",
        "name_ar": "فيلا ريفية طابق واحد",
        "floors": 0, "base_area": 90,
        "min_area": 70, "max_area": 110,
        "style_tags": ["traditional", "rustic"],
        "programme": ["salon", "cuisine", "chambre", "chambre", "sdb"],
        "min_occupants": 2, "max_occupants": 5,
        "has_garage": False, "has_commercial": False, "has_courtyard": False,
        "roof_types": ["flat", "pitched"],
        "description": "Maison de plain-pied adaptee aux zones rurales. Conception simple et economique.",
        "rooms": [
            {"id": "sal", "name_fr": "Salon",     "name_ar": "صالة",   "x": 0.0, "y": 0.0, "w": 4.0, "h": 5.0, "floor": 0, "color": ROOM_COLORS["salon"]},
            {"id": "cui", "name_fr": "Cuisine",   "name_ar": "مطبخ",   "x": 4.0, "y": 0.0, "w": 3.0, "h": 3.5, "floor": 0, "color": ROOM_COLORS["cuisine"]},
            {"id": "ch1", "name_fr": "Ch. 1",     "name_ar": "غرفة 1", "x": 0.0, "y": 5.0, "w": 3.5, "h": 4.0, "floor": 0, "color": ROOM_COLORS["chambre"]},
            {"id": "ch2", "name_fr": "Ch. 2",     "name_ar": "غرفة 2", "x": 3.5, "y": 5.0, "w": 3.5, "h": 4.0, "floor": 0, "color": ROOM_COLORS["chambre"]},
            {"id": "sdb", "name_fr": "SDB",       "name_ar": "حمام",   "x": 7.0, "y": 0.0, "w": 3.0, "h": 3.5, "floor": 0, "color": ROOM_COLORS["sdb"]},
            {"id": "ent", "name_fr": "Entree",    "name_ar": "مدخل",   "x": 4.0, "y": 3.5, "w": 6.0, "h": 1.5, "floor": 0, "color": ROOM_COLORS["entree"]},
            {"id": "ter", "name_fr": "Terrasse",  "name_ar": "تراس",   "x": 7.0, "y": 5.0, "w": 3.0, "h": 4.0, "floor": 0, "color": ROOM_COLORS["terrasse"]},
        ],
        "footprint_w": 10.0, "footprint_d": 9.0,
    },
    {
        "id": "T02", "name": "Villa rurale R+0 3ch",
        "name_ar": "فيلا ريفية 3 غرف",
        "floors": 0, "base_area": 115,
        "min_area": 100, "max_area": 135,
        "style_tags": ["traditional", "rustic"],
        "programme": ["salon", "salon_g", "cuisine", "chambre", "chambre", "chambre", "sdb", "sdb"],
        "min_occupants": 4, "max_occupants": 8,
        "has_garage": False, "has_commercial": False, "has_courtyard": False,
        "roof_types": ["flat", "pitched"],
        "description": "Villa plain-pied avec double salon. Ideal pour famille de 4-7 personnes.",
        "rooms": [
            {"id": "slg", "name_fr": "Salon Guest", "name_ar": "صالة استقبال", "x": 0.0, "y": 0.0, "w": 4.0, "h": 4.5, "floor": 0, "color": ROOM_COLORS["salon_g"]},
            {"id": "slf", "name_fr": "Salon Fam.",  "name_ar": "صالة العائلة",  "x": 4.0, "y": 0.0, "w": 4.0, "h": 4.5, "floor": 0, "color": ROOM_COLORS["salon"]},
            {"id": "cui", "name_fr": "Cuisine",     "name_ar": "مطبخ",         "x": 8.0, "y": 0.0, "w": 3.5, "h": 4.5, "floor": 0, "color": ROOM_COLORS["cuisine"]},
            {"id": "ch1", "name_fr": "Ch. 1",       "name_ar": "غرفة 1",       "x": 0.0, "y": 4.5, "w": 3.8, "h": 4.0, "floor": 0, "color": ROOM_COLORS["chambre"]},
            {"id": "ch2", "name_fr": "Ch. 2",       "name_ar": "غرفة 2",       "x": 3.8, "y": 4.5, "w": 3.7, "h": 4.0, "floor": 0, "color": ROOM_COLORS["chambre"]},
            {"id": "ch3", "name_fr": "Ch. 3",       "name_ar": "غرفة 3",       "x": 7.5, "y": 4.5, "w": 4.0, "h": 4.0, "floor": 0, "color": ROOM_COLORS["chambre"]},
            {"id": "sb1", "name_fr": "SDB 1",       "name_ar": "حمام 1",       "x": 0.0, "y": 8.5, "w": 3.0, "h": 2.5, "floor": 0, "color": ROOM_COLORS["sdb"]},
            {"id": "sb2", "name_fr": "SDB 2",       "name_ar": "حمام 2",       "x": 3.0, "y": 8.5, "w": 3.0, "h": 2.5, "floor": 0, "color": ROOM_COLORS["sdb"]},
            {"id": "col", "name_fr": "Couloir",     "name_ar": "ممر",          "x": 6.0, "y": 4.5, "w": 1.5, "h": 6.0, "floor": 0, "color": ROOM_COLORS["couloir"]},
        ],
        "footprint_w": 11.5, "footprint_d": 11.0,
    },
    {
        "id": "T03", "name": "Maison urbaine R+1",
        "name_ar": "منزل حضري طابقين",
        "floors": 1, "base_area": 130,
        "min_area": 110, "max_area": 155,
        "style_tags": ["modern", "traditional"],
        "programme": ["salon_g", "salon", "cuisine", "chambre", "chambre", "chambre", "sdb", "sdb"],
        "min_occupants": 4, "max_occupants": 7,
        "has_garage": False, "has_commercial": False, "has_courtyard": False,
        "roof_types": ["flat"],
        "description": "Maison R+1 typique des banlieues algeriennes. Salon en RDC, chambres a l'etage.",
        "rooms": [
            # RDC
            {"id": "slg", "name_fr": "Salon Guest", "name_ar": "صالة استقبال", "x": 0.0, "y": 0.0, "w": 4.5, "h": 5.0, "floor": 0, "color": ROOM_COLORS["salon_g"]},
            {"id": "cui", "name_fr": "Cuisine",     "name_ar": "مطبخ",         "x": 4.5, "y": 0.0, "w": 4.0, "h": 4.0, "floor": 0, "color": ROOM_COLORS["cuisine"]},
            {"id": "sb0", "name_fr": "SDB RDC",     "name_ar": "حمام الأرضي",  "x": 8.5, "y": 0.0, "w": 3.0, "h": 4.0, "floor": 0, "color": ROOM_COLORS["sdb"]},
            {"id": "slf", "name_fr": "Salon Fam.",  "name_ar": "صالة العائلة",  "x": 0.0, "y": 5.0, "w": 11.5,"h": 3.5, "floor": 0, "color": ROOM_COLORS["salon"]},
            # Etage
            {"id": "ch1", "name_fr": "Ch. Parent",  "name_ar": "غرفة الوالدين","x": 0.0, "y": 0.0, "w": 4.5, "h": 5.0, "floor": 1, "color": ROOM_COLORS["chambre"]},
            {"id": "ch2", "name_fr": "Ch. 2",       "name_ar": "غرفة 2",       "x": 4.5, "y": 0.0, "w": 3.5, "h": 5.0, "floor": 1, "color": ROOM_COLORS["chambre"]},
            {"id": "ch3", "name_fr": "Ch. 3",       "name_ar": "غرفة 3",       "x": 8.0, "y": 0.0, "w": 3.5, "h": 5.0, "floor": 1, "color": ROOM_COLORS["chambre"]},
            {"id": "sb1", "name_fr": "SDB 1",       "name_ar": "حمام 1",       "x": 0.0, "y": 5.0, "w": 3.0, "h": 3.5, "floor": 1, "color": ROOM_COLORS["sdb"]},
            {"id": "sb2", "name_fr": "SDB 2",       "name_ar": "حمام 2",       "x": 3.0, "y": 5.0, "w": 3.0, "h": 3.5, "floor": 1, "color": ROOM_COLORS["sdb"]},
            {"id": "col", "name_fr": "Palier",      "name_ar": "مصطبة",        "x": 6.0, "y": 5.0, "w": 5.5, "h": 3.5, "floor": 1, "color": ROOM_COLORS["couloir"]},
        ],
        "footprint_w": 11.5, "footprint_d": 8.5,
    },
    {
        "id": "T04", "name": "Maison urbaine R+1 4ch",
        "name_ar": "منزل حضري 4 غرف",
        "floors": 1, "base_area": 160,
        "min_area": 140, "max_area": 185,
        "style_tags": ["modern", "traditional"],
        "programme": ["salon_g", "salon", "cuisine", "bureau", "chambre", "chambre", "chambre", "chambre", "sdb", "sdb", "sdb"],
        "min_occupants": 5, "max_occupants": 9,
        "has_garage": False, "has_commercial": False, "has_courtyard": False,
        "roof_types": ["flat"],
        "description": "Maison R+1 spacieuse avec bureau. Idéale pour famille nombreuse.",
        "rooms": [
            # RDC
            {"id": "slg", "name_fr": "Salon Guest", "name_ar": "صالة استقبال", "x": 0.0, "y": 0.0, "w": 4.5, "h": 5.5, "floor": 0, "color": ROOM_COLORS["salon_g"]},
            {"id": "bur", "name_fr": "Bureau",      "name_ar": "مكتب",         "x": 4.5, "y": 0.0, "w": 3.0, "h": 3.5, "floor": 0, "color": ROOM_COLORS["bureau"]},
            {"id": "sb0", "name_fr": "SDB RDC",     "name_ar": "حمام الأرضي",  "x": 7.5, "y": 0.0, "w": 2.5, "h": 3.5, "floor": 0, "color": ROOM_COLORS["sdb"]},
            {"id": "cui", "name_fr": "Cuisine",     "name_ar": "مطبخ",         "x": 4.5, "y": 3.5, "w": 5.5, "h": 4.0, "floor": 0, "color": ROOM_COLORS["cuisine"]},
            {"id": "slf", "name_fr": "Salon Fam.",  "name_ar": "صالة العائلة",  "x": 0.0, "y": 5.5, "w": 10.0,"h": 3.5, "floor": 0, "color": ROOM_COLORS["salon"]},
            # Etage
            {"id": "ch1", "name_fr": "Ch. Parent",  "name_ar": "غرفة الوالدين","x": 0.0, "y": 0.0, "w": 4.0, "h": 5.0, "floor": 1, "color": ROOM_COLORS["chambre"]},
            {"id": "ch2", "name_fr": "Ch. 2",       "name_ar": "غرفة 2",       "x": 4.0, "y": 0.0, "w": 3.0, "h": 5.0, "floor": 1, "color": ROOM_COLORS["chambre"]},
            {"id": "ch3", "name_fr": "Ch. 3",       "name_ar": "غرفة 3",       "x": 7.0, "y": 0.0, "w": 3.0, "h": 5.0, "floor": 1, "color": ROOM_COLORS["chambre"]},
            {"id": "ch4", "name_fr": "Ch. 4",       "name_ar": "غرفة 4",       "x": 0.0, "y": 5.0, "w": 4.0, "h": 4.0, "floor": 1, "color": ROOM_COLORS["chambre"]},
            {"id": "sb1", "name_fr": "SDB 1",       "name_ar": "حمام 1",       "x": 4.0, "y": 5.0, "w": 3.0, "h": 4.0, "floor": 1, "color": ROOM_COLORS["sdb"]},
            {"id": "sb2", "name_fr": "SDB 2",       "name_ar": "حمام 2",       "x": 7.0, "y": 5.0, "w": 3.0, "h": 4.0, "floor": 1, "color": ROOM_COLORS["sdb"]},
        ],
        "footprint_w": 10.0, "footprint_d": 9.0,
    },
    {
        "id": "T05", "name": "Maison familiale 3 gen.",
        "name_ar": "منزل عائلي 3 أجيال",
        "floors": 1, "base_area": 185,
        "min_area": 160, "max_area": 215,
        "style_tags": ["traditional"],
        "programme": ["salon_g", "salon", "cuisine", "suite", "chambre", "chambre", "chambre", "chambre", "sdb", "sdb", "sdb"],
        "min_occupants": 7, "max_occupants": 12,
        "has_garage": False, "has_commercial": False, "has_courtyard": False,
        "roof_types": ["flat"],
        "description": "Maison 3 generations avec suite independante au RDC pour les grands-parents.",
        "rooms": [
            # RDC
            {"id": "sui", "name_fr": "Suite G-P",   "name_ar": "جناح الجدين",  "x": 0.0, "y": 0.0, "w": 4.5, "h": 7.0, "floor": 0, "color": ROOM_COLORS["suite"]},
            {"id": "slg", "name_fr": "Salon Guest", "name_ar": "صالة استقبال", "x": 4.5, "y": 0.0, "w": 5.5, "h": 5.0, "floor": 0, "color": ROOM_COLORS["salon_g"]},
            {"id": "cui", "name_fr": "Cuisine",     "name_ar": "مطبخ",         "x": 4.5, "y": 5.0, "w": 5.5, "h": 4.5, "floor": 0, "color": ROOM_COLORS["cuisine"]},
            {"id": "sb0", "name_fr": "SDB Suite",   "name_ar": "حمام الجناح",  "x": 0.0, "y": 7.0, "w": 4.5, "h": 2.5, "floor": 0, "color": ROOM_COLORS["sdb"]},
            # Etage
            {"id": "slf", "name_fr": "Salon Fam.",  "name_ar": "صالة العائلة",  "x": 0.0, "y": 0.0, "w": 5.0, "h": 5.0, "floor": 1, "color": ROOM_COLORS["salon"]},
            {"id": "ch1", "name_fr": "Ch. Parent",  "name_ar": "غرفة الوالدين","x": 5.0, "y": 0.0, "w": 5.0, "h": 5.0, "floor": 1, "color": ROOM_COLORS["chambre"]},
            {"id": "ch2", "name_fr": "Ch. 2",       "name_ar": "غرفة 2",       "x": 0.0, "y": 5.0, "w": 3.5, "h": 4.5, "floor": 1, "color": ROOM_COLORS["chambre"]},
            {"id": "ch3", "name_fr": "Ch. 3",       "name_ar": "غرفة 3",       "x": 3.5, "y": 5.0, "w": 3.5, "h": 4.5, "floor": 1, "color": ROOM_COLORS["chambre"]},
            {"id": "ch4", "name_fr": "Ch. 4",       "name_ar": "غرفة 4",       "x": 7.0, "y": 5.0, "w": 3.0, "h": 4.5, "floor": 1, "color": ROOM_COLORS["chambre"]},
            {"id": "sb1", "name_fr": "SDB 1",       "name_ar": "حمام 1",       "x": 0.0, "y": 9.5, "w": 5.0, "h": 3.0, "floor": 1, "color": ROOM_COLORS["sdb"]},
            {"id": "sb2", "name_fr": "SDB 2",       "name_ar": "حمام 2",       "x": 5.0, "y": 9.5, "w": 5.0, "h": 3.0, "floor": 1, "color": ROOM_COLORS["sdb"]},
        ],
        "footprint_w": 10.0, "footprint_d": 9.5,
    },
    {
        "id": "T06", "name": "Villa R+2 grande famille",
        "name_ar": "فيلا 3 طوابق",
        "floors": 2, "base_area": 240,
        "min_area": 200, "max_area": 280,
        "style_tags": ["modern", "traditional"],
        "programme": ["salon_g", "salon", "cuisine", "bureau", "chambre", "chambre", "chambre", "chambre", "chambre", "sdb", "sdb", "sdb", "sdb"],
        "min_occupants": 8, "max_occupants": 15,
        "has_garage": False, "has_commercial": False, "has_courtyard": False,
        "roof_types": ["flat"],
        "description": "Villa R+2 pour grande famille. Suite parentale au 2eme etage avec terrasse.",
        "rooms": [
            # RDC
            {"id": "slg", "name_fr": "Salon Guest", "name_ar": "صالة استقبال", "x": 0.0, "y": 0.0, "w": 5.0, "h": 5.0, "floor": 0, "color": ROOM_COLORS["salon_g"]},
            {"id": "bur", "name_fr": "Bureau",      "name_ar": "مكتب",         "x": 5.0, "y": 0.0, "w": 3.0, "h": 3.5, "floor": 0, "color": ROOM_COLORS["bureau"]},
            {"id": "sb0", "name_fr": "SDB RDC",     "name_ar": "حمام الأرضي",  "x": 8.0, "y": 0.0, "w": 3.0, "h": 3.5, "floor": 0, "color": ROOM_COLORS["sdb"]},
            {"id": "cui", "name_fr": "Cuisine",     "name_ar": "مطبخ",         "x": 5.0, "y": 3.5, "w": 6.0, "h": 4.5, "floor": 0, "color": ROOM_COLORS["cuisine"]},
            {"id": "slf", "name_fr": "Salon Fam.",  "name_ar": "صالة العائلة",  "x": 0.0, "y": 5.0, "w": 5.0, "h": 4.5, "floor": 0, "color": ROOM_COLORS["salon"]},
            # 1er etage
            {"id": "ch1", "name_fr": "Ch. 1",       "name_ar": "غرفة 1",       "x": 0.0, "y": 0.0, "w": 3.7, "h": 5.0, "floor": 1, "color": ROOM_COLORS["chambre"]},
            {"id": "ch2", "name_fr": "Ch. 2",       "name_ar": "غرفة 2",       "x": 3.7, "y": 0.0, "w": 3.6, "h": 5.0, "floor": 1, "color": ROOM_COLORS["chambre"]},
            {"id": "ch3", "name_fr": "Ch. 3",       "name_ar": "غرفة 3",       "x": 7.3, "y": 0.0, "w": 3.7, "h": 5.0, "floor": 1, "color": ROOM_COLORS["chambre"]},
            {"id": "sb1", "name_fr": "SDB 1",       "name_ar": "حمام 1",       "x": 0.0, "y": 5.0, "w": 3.5, "h": 3.5, "floor": 1, "color": ROOM_COLORS["sdb"]},
            {"id": "sb2", "name_fr": "SDB 2",       "name_ar": "حمام 2",       "x": 3.5, "y": 5.0, "w": 3.5, "h": 3.5, "floor": 1, "color": ROOM_COLORS["sdb"]},
            {"id": "col", "name_fr": "Palier",      "name_ar": "مصطبة",        "x": 7.0, "y": 5.0, "w": 4.0, "h": 3.5, "floor": 1, "color": ROOM_COLORS["couloir"]},
            # 2eme etage
            {"id": "chp", "name_fr": "Suite Parent","name_ar": "جناح الوالدين","x": 0.0, "y": 0.0, "w": 6.0, "h": 6.5, "floor": 2, "color": ROOM_COLORS["suite"]},
            {"id": "ch4", "name_fr": "Ch. 4",       "name_ar": "غرفة 4",       "x": 6.0, "y": 0.0, "w": 5.0, "h": 6.5, "floor": 2, "color": ROOM_COLORS["chambre"]},
            {"id": "sb3", "name_fr": "SDB Suite",   "name_ar": "حمام الجناح",  "x": 0.0, "y": 6.5, "w": 4.0, "h": 3.0, "floor": 2, "color": ROOM_COLORS["sdb"]},
            {"id": "ter", "name_fr": "Terrasse",    "name_ar": "تراس",         "x": 4.0, "y": 6.5, "w": 7.0, "h": 3.0, "floor": 2, "color": ROOM_COLORS["terrasse"]},
        ],
        "footprint_w": 11.0, "footprint_d": 9.5,
    },
    {
        "id": "T07", "name": "Villa avec commerce R+1",
        "name_ar": "فيلا مع محل تجاري",
        "floors": 1, "base_area": 140,
        "min_area": 115, "max_area": 165,
        "style_tags": ["modern"],
        "programme": ["local", "salon", "cuisine", "chambre", "chambre", "chambre", "sdb", "sdb"],
        "min_occupants": 3, "max_occupants": 7,
        "has_garage": False, "has_commercial": True, "has_courtyard": False,
        "roof_types": ["flat"],
        "description": "RDC commercial avec logement a l'etage. Ideal pour artisan ou commercant.",
        "rooms": [
            # RDC
            {"id": "loc", "name_fr": "Local comm.", "name_ar": "محل تجاري",    "x": 0.0, "y": 0.0, "w": 6.5, "h": 5.5, "floor": 0, "color": ROOM_COLORS["local"]},
            {"id": "dep", "name_fr": "Depot",       "name_ar": "مخزن",         "x": 6.5, "y": 0.0, "w": 4.5, "h": 5.5, "floor": 0, "color": ROOM_COLORS["local"]},
            {"id": "sb0", "name_fr": "WC",          "name_ar": "مرحاض",        "x": 0.0, "y": 5.5, "w": 2.5, "h": 2.5, "floor": 0, "color": ROOM_COLORS["sdb"]},
            {"id": "ent", "name_fr": "Hall",        "name_ar": "مدخل",         "x": 2.5, "y": 5.5, "w": 8.5, "h": 2.5, "floor": 0, "color": ROOM_COLORS["entree"]},
            # Etage
            {"id": "slf", "name_fr": "Salon",       "name_ar": "صالة",         "x": 0.0, "y": 0.0, "w": 5.0, "h": 5.0, "floor": 1, "color": ROOM_COLORS["salon"]},
            {"id": "cui", "name_fr": "Cuisine",     "name_ar": "مطبخ",         "x": 5.0, "y": 0.0, "w": 6.0, "h": 4.0, "floor": 1, "color": ROOM_COLORS["cuisine"]},
            {"id": "ch1", "name_fr": "Ch. 1",       "name_ar": "غرفة 1",       "x": 0.0, "y": 5.0, "w": 3.7, "h": 4.0, "floor": 1, "color": ROOM_COLORS["chambre"]},
            {"id": "ch2", "name_fr": "Ch. 2",       "name_ar": "غرفة 2",       "x": 3.7, "y": 5.0, "w": 3.6, "h": 4.0, "floor": 1, "color": ROOM_COLORS["chambre"]},
            {"id": "ch3", "name_fr": "Ch. 3",       "name_ar": "غرفة 3",       "x": 7.3, "y": 5.0, "w": 3.7, "h": 4.0, "floor": 1, "color": ROOM_COLORS["chambre"]},
            {"id": "sb1", "name_fr": "SDB",         "name_ar": "حمام",         "x": 5.0, "y": 4.0, "w": 6.0, "h": 3.0, "floor": 1, "color": ROOM_COLORS["sdb"]},
        ],
        "footprint_w": 11.0, "footprint_d": 8.0,
    },
    {
        "id": "T08", "name": "Maison compact R+1",
        "name_ar": "منزل مدمج طابقين",
        "floors": 1, "base_area": 100,
        "min_area": 85, "max_area": 120,
        "style_tags": ["modern"],
        "programme": ["salon", "cuisine", "chambre", "chambre", "sdb"],
        "min_occupants": 2, "max_occupants": 5,
        "has_garage": False, "has_commercial": False, "has_courtyard": False,
        "roof_types": ["flat"],
        "description": "Maison R+1 compacte pour couple ou petite famille. Optimisee pour terrain etroit.",
        "rooms": [
            # RDC
            {"id": "slf", "name_fr": "Salon",       "name_ar": "صالة",         "x": 0.0, "y": 0.0, "w": 5.5, "h": 4.5, "floor": 0, "color": ROOM_COLORS["salon"]},
            {"id": "cui", "name_fr": "Cuisine",     "name_ar": "مطبخ",         "x": 5.5, "y": 0.0, "w": 4.5, "h": 4.5, "floor": 0, "color": ROOM_COLORS["cuisine"]},
            {"id": "sb0", "name_fr": "SDB RDC",     "name_ar": "حمام الأرضي",  "x": 0.0, "y": 4.5, "w": 3.5, "h": 3.0, "floor": 0, "color": ROOM_COLORS["sdb"]},
            {"id": "ent", "name_fr": "Entree",      "name_ar": "مدخل",         "x": 3.5, "y": 4.5, "w": 6.5, "h": 3.0, "floor": 0, "color": ROOM_COLORS["entree"]},
            # Etage
            {"id": "ch1", "name_fr": "Ch. Parent",  "name_ar": "غرفة الوالدين","x": 0.0, "y": 0.0, "w": 5.5, "h": 5.5, "floor": 1, "color": ROOM_COLORS["chambre"]},
            {"id": "ch2", "name_fr": "Ch. 2",       "name_ar": "غرفة 2",       "x": 5.5, "y": 0.0, "w": 4.5, "h": 5.5, "floor": 1, "color": ROOM_COLORS["chambre"]},
            {"id": "sb1", "name_fr": "SDB",         "name_ar": "حمام",         "x": 0.0, "y": 5.5, "w": 5.0, "h": 3.0, "floor": 1, "color": ROOM_COLORS["sdb"]},
            {"id": "ter", "name_fr": "Terrasse",    "name_ar": "تراس",         "x": 5.0, "y": 5.5, "w": 5.0, "h": 3.0, "floor": 1, "color": ROOM_COLORS["terrasse"]},
        ],
        "footprint_w": 10.0, "footprint_d": 7.5,
    },
    {
        "id": "T09", "name": "Villa avec garage R+1",
        "name_ar": "فيلا مع مرآب",
        "floors": 1, "base_area": 150,
        "min_area": 130, "max_area": 175,
        "style_tags": ["modern"],
        "programme": ["salon_g", "salon", "cuisine", "chambre", "chambre", "chambre", "sdb", "sdb", "garage"],
        "min_occupants": 4, "max_occupants": 8,
        "has_garage": True, "has_commercial": False, "has_courtyard": False,
        "roof_types": ["flat"],
        "description": "Villa R+1 avec garage integre. Tres demandee dans les banlieues des grandes villes.",
        "rooms": [
            # RDC
            {"id": "gar", "name_fr": "Garage",      "name_ar": "مرآب",         "x": 0.0, "y": 0.0, "w": 3.5, "h": 5.5, "floor": 0, "color": ROOM_COLORS["garage"]},
            {"id": "slg", "name_fr": "Salon Guest", "name_ar": "صالة استقبال", "x": 3.5, "y": 0.0, "w": 5.5, "h": 5.5, "floor": 0, "color": ROOM_COLORS["salon_g"]},
            {"id": "sb0", "name_fr": "WC",          "name_ar": "مرحاض",        "x": 9.0, "y": 0.0, "w": 2.5, "h": 3.5, "floor": 0, "color": ROOM_COLORS["sdb"]},
            {"id": "cui", "name_fr": "Cuisine",     "name_ar": "مطبخ",         "x": 0.0, "y": 5.5, "w": 5.5, "h": 4.0, "floor": 0, "color": ROOM_COLORS["cuisine"]},
            {"id": "slf", "name_fr": "Salon Fam.",  "name_ar": "صالة العائلة",  "x": 5.5, "y": 5.5, "w": 6.0, "h": 4.0, "floor": 0, "color": ROOM_COLORS["salon"]},
            # Etage
            {"id": "ch1", "name_fr": "Ch. Parent",  "name_ar": "غرفة الوالدين","x": 0.0, "y": 0.0, "w": 4.5, "h": 5.5, "floor": 1, "color": ROOM_COLORS["chambre"]},
            {"id": "ch2", "name_fr": "Ch. 2",       "name_ar": "غرفة 2",       "x": 4.5, "y": 0.0, "w": 3.8, "h": 5.5, "floor": 1, "color": ROOM_COLORS["chambre"]},
            {"id": "ch3", "name_fr": "Ch. 3",       "name_ar": "غرفة 3",       "x": 8.3, "y": 0.0, "w": 3.2, "h": 5.5, "floor": 1, "color": ROOM_COLORS["chambre"]},
            {"id": "sb1", "name_fr": "SDB 1",       "name_ar": "حمام 1",       "x": 0.0, "y": 5.5, "w": 5.5, "h": 3.5, "floor": 1, "color": ROOM_COLORS["sdb"]},
            {"id": "sb2", "name_fr": "SDB 2",       "name_ar": "حمام 2",       "x": 5.5, "y": 5.5, "w": 6.0, "h": 3.5, "floor": 1, "color": ROOM_COLORS["sdb"]},
        ],
        "footprint_w": 11.5, "footprint_d": 9.0,
    },
    {
        "id": "T10", "name": "Villa avec cour interieure",
        "name_ar": "فيلا مع فناء داخلي",
        "floors": 1, "base_area": 175,
        "min_area": 150, "max_area": 200,
        "style_tags": ["traditional"],
        "programme": ["salon_g", "salon", "cuisine", "chambre", "chambre", "chambre", "chambre", "sdb", "sdb", "cour"],
        "min_occupants": 5, "max_occupants": 10,
        "has_garage": False, "has_commercial": False, "has_courtyard": True,
        "roof_types": ["flat"],
        "description": "Maison traditionnelle avec cour interieure. Architecture typique du centre de l'Algerie.",
        "rooms": [
            # RDC
            {"id": "cor", "name_fr": "Cour",        "name_ar": "فناء داخلي",   "x": 3.0, "y": 3.0, "w": 5.0, "h": 4.5, "floor": 0, "color": ROOM_COLORS["cour"]},
            {"id": "slg", "name_fr": "Salon Guest", "name_ar": "صالة استقبال", "x": 0.0, "y": 0.0, "w": 8.0, "h": 3.0, "floor": 0, "color": ROOM_COLORS["salon_g"]},
            {"id": "cui", "name_fr": "Cuisine",     "name_ar": "مطبخ",         "x": 8.0, "y": 0.0, "w": 4.5, "h": 4.5, "floor": 0, "color": ROOM_COLORS["cuisine"]},
            {"id": "ch1", "name_fr": "Ch. 1",       "name_ar": "غرفة 1",       "x": 0.0, "y": 3.0, "w": 3.0, "h": 5.0, "floor": 0, "color": ROOM_COLORS["chambre"]},
            {"id": "sb0", "name_fr": "SDB",         "name_ar": "حمام",         "x": 8.0, "y": 4.5, "w": 4.5, "h": 4.0, "floor": 0, "color": ROOM_COLORS["sdb"]},
            {"id": "slf", "name_fr": "Salon Fam.",  "name_ar": "صالة العائلة",  "x": 0.0, "y": 8.0, "w": 8.0, "h": 4.0, "floor": 0, "color": ROOM_COLORS["salon"]},
            {"id": "ch2", "name_fr": "Ch. 2",       "name_ar": "غرفة 2",       "x": 8.0, "y": 8.5, "w": 4.5, "h": 3.5, "floor": 0, "color": ROOM_COLORS["chambre"]},
            # Etage
            {"id": "ch3", "name_fr": "Ch. Parent",  "name_ar": "غرفة الوالدين","x": 0.0, "y": 0.0, "w": 6.0, "h": 5.5, "floor": 1, "color": ROOM_COLORS["chambre"]},
            {"id": "ch4", "name_fr": "Ch. 4",       "name_ar": "غرفة 4",       "x": 6.0, "y": 0.0, "w": 6.5, "h": 5.5, "floor": 1, "color": ROOM_COLORS["chambre"]},
            {"id": "sb1", "name_fr": "SDB 1",       "name_ar": "حمام 1",       "x": 0.0, "y": 5.5, "w": 6.0, "h": 3.5, "floor": 1, "color": ROOM_COLORS["sdb"]},
            {"id": "ter", "name_fr": "Terrasse",    "name_ar": "تراس",         "x": 6.0, "y": 5.5, "w": 6.5, "h": 3.5, "floor": 1, "color": ROOM_COLORS["terrasse"]},
        ],
        "footprint_w": 12.5, "footprint_d": 12.0,
    },
]

# ─────────────────────────────────────────────────────────────────────────────
# MATERIALS DATABASE
# ─────────────────────────────────────────────────────────────────────────────
MATERIALS = {
    "economy": {
        "Structure": [
            {"name": "Ciment CEM II/42.5",   "name_ar": "اسمنت",        "unit": "sac 50kg", "price_low": 650,    "price_high": 750,    "avail": "Partout"},
            {"name": "Brique creuse 8 trous", "name_ar": "طوب أجوف",    "unit": "piece",    "price_low": 22,     "price_high": 28,     "avail": "Partout"},
            {"name": "Sable (camion 8T)",     "name_ar": "رمل",          "unit": "camion",   "price_low": 12_000, "price_high": 18_000, "avail": "Partout"},
            {"name": "Gravier 8/15 (camion)", "name_ar": "حصى",         "unit": "camion",   "price_low": 15_000, "price_high": 22_000, "avail": "Partout"},
            {"name": "Rond a beton HA10",     "name_ar": "حديد تسليح",  "unit": "tonne",    "price_low": 115_000,"price_high": 135_000,"avail": "Partout"},
        ],
        "Finitions": [
            {"name": "Carrelage sol 33x33",   "name_ar": "بلاط",         "unit": "m²",       "price_low": 900,    "price_high": 1_400,  "avail": "Partout"},
            {"name": "Faience mur 20x30",     "name_ar": "فاينص",        "unit": "m²",       "price_low": 800,    "price_high": 1_200,  "avail": "Partout"},
            {"name": "Peinture acrylique",    "name_ar": "دهن اكريليك", "unit": "seau 20L",  "price_low": 1_800,  "price_high": 2_400,  "avail": "Partout"},
            {"name": "Porte interieure bois", "name_ar": "باب خشب",     "unit": "piece",    "price_low": 8_000,  "price_high": 14_000, "avail": "Partout"},
        ],
        "Menuiserie": [
            {"name": "Fenetre aluminium",     "name_ar": "نافذة ألم",   "unit": "m²",       "price_low": 9_000,  "price_high": 14_000, "avail": "Partout"},
            {"name": "Porte exterieure acier","name_ar": "باب حديد",    "unit": "piece",    "price_low": 25_000, "price_high": 40_000, "avail": "Partout"},
        ],
        "Sanitaire": [
            {"name": "WC ceramique standard", "name_ar": "مرحاض خزفي", "unit": "piece",    "price_low": 4_500,  "price_high": 7_000,  "avail": "Partout"},
            {"name": "Lavabo standard",       "name_ar": "حوض",         "unit": "piece",    "price_low": 3_000,  "price_high": 5_500,  "avail": "Partout"},
            {"name": "Tuyau PVC 50mm",        "name_ar": "أنبوب",        "unit": "ml",       "price_low": 180,    "price_high": 250,    "avail": "Partout"},
        ],
    },
    "standard": {
        "Structure": [
            {"name": "Ciment CEM I/52.5",     "name_ar": "اسمنت فائق",  "unit": "sac 50kg", "price_low": 750,    "price_high": 850,    "avail": "Grandes villes"},
            {"name": "Brique creuse 12 trous","name_ar": "طوب أجوف كبير","unit": "piece",    "price_low": 35,     "price_high": 45,     "avail": "Partout"},
            {"name": "Predalle 16cm",         "name_ar": "براديل",       "unit": "ml",       "price_low": 1_200,  "price_high": 1_600,  "avail": "Grandes villes"},
            {"name": "Rond a beton HA12",     "name_ar": "حديد تسليح",  "unit": "tonne",    "price_low": 118_000,"price_high": 140_000,"avail": "Partout"},
        ],
        "Finitions": [
            {"name": "Carrelage sol 60x60",   "name_ar": "بلاط 60",     "unit": "m²",       "price_low": 1_800,  "price_high": 2_800,  "avail": "Grandes villes"},
            {"name": "Marbre local (Ain Touta)","name_ar": "رخام محلي", "unit": "m²",       "price_low": 3_500,  "price_high": 6_000,  "avail": "Nord/Est"},
            {"name": "Faience douche 25x40",  "name_ar": "فاينص حمام",  "unit": "m²",       "price_low": 1_400,  "price_high": 2_200,  "avail": "Partout"},
            {"name": "Peinture velours",      "name_ar": "دهن مخملي",   "unit": "seau 20L",  "price_low": 2_800,  "price_high": 4_000,  "avail": "Grandes villes"},
        ],
        "Menuiserie": [
            {"name": "Fenetre PVC double vitrage","name_ar": "نافذة PVC","unit": "m²",       "price_low": 14_000, "price_high": 22_000, "avail": "Grandes villes"},
            {"name": "Volet roulant alu",     "name_ar": "مصراع دوار", "unit": "m²",       "price_low": 8_000,  "price_high": 14_000, "avail": "Grandes villes"},
        ],
        "Sanitaire": [
            {"name": "WC suspendu",           "name_ar": "مرحاض معلق",  "unit": "piece",    "price_low": 18_000, "price_high": 30_000, "avail": "Grandes villes"},
            {"name": "Robinetterie mitigeur", "name_ar": "صنبور مخلط", "unit": "piece",    "price_low": 4_500,  "price_high": 8_000,  "avail": "Grandes villes"},
        ],
    },
    "premium": {
        "Structure": [
            {"name": "Beton autoplacant (BAP)","name_ar": "خرسانة ذاتية","unit": "m³",       "price_low": 18_000, "price_high": 28_000, "avail": "Alger/Oran"},
            {"name": "Isolation thermique IPN","name_ar": "عازل حراري", "unit": "m²",       "price_low": 2_200,  "price_high": 3_800,  "avail": "Alger/Oran"},
        ],
        "Finitions": [
            {"name": "Parquet flottant",      "name_ar": "باركيه",       "unit": "m²",       "price_low": 4_500,  "price_high": 9_000,  "avail": "Grandes villes"},
            {"name": "Marbre importe",        "name_ar": "رخام مستورد", "unit": "m²",       "price_low": 12_000, "price_high": 25_000, "avail": "Alger/Oran"},
            {"name": "Peinture decorative",   "name_ar": "دهن ديكوري",  "unit": "m²",       "price_low": 800,    "price_high": 1_800,  "avail": "Grandes villes"},
        ],
        "Menuiserie": [
            {"name": "Menuiserie alu thermolaque","name_ar": "ألم مطلي","unit": "m²",        "price_low": 22_000, "price_high": 38_000, "avail": "Alger/Oran"},
            {"name": "Garde-corps inox",      "name_ar": "حاجز استانلس","unit": "ml",        "price_low": 12_000, "price_high": 22_000, "avail": "Grandes villes"},
        ],
        "Sanitaire": [
            {"name": "Baignoire acrylique",   "name_ar": "حوض استحمام", "unit": "piece",    "price_low": 25_000, "price_high": 55_000, "avail": "Alger/Oran"},
            {"name": "Douche italienne",      "name_ar": "دوش إيطالي",  "unit": "forfait",  "price_low": 35_000, "price_high": 70_000, "avail": "Alger/Oran"},
        ],
    },
}
