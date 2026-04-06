# BINAA — بناء
## Algeria House Concept Generator

A Python application that transforms land dimensions, budget, and family
needs into a realistic house concept: floor plan, 3D massing, material
suggestions, and cost estimate — calibrated for the Algerian market.

---

## Project Structure

```
binaa/
├── app.py          ← Main Streamlit web application (full UI)
├── demo.py         ← Standalone CLI demo (no Streamlit needed)
├── data.py         ← All static data: templates, wilayas, costs, materials
├── engine.py       ← Core logic: matching, cost estimation, material selection
├── visualizer.py   ← Matplotlib rendering: floor plans, 3D, charts
├── requirements.txt
└── README.md
```

---

## Quick Start

### Option A — Standalone demo (matplotlib only)
```bash
cd binaa
python demo.py                    # Runs with default inputs, saves BINAA_demo.png
python demo.py --interactive      # Asks questions in terminal
python demo.py --output myplan.png
```
No additional installation needed if you have `matplotlib` and `numpy`.

### Option B — Full Streamlit web app
```bash
pip install streamlit pandas
streamlit run app.py
```
Opens at http://localhost:8501

---

## Features (MVP Implemented)

| Feature               | Status | Notes                                    |
|-----------------------|--------|------------------------------------------|
| 9-step questionnaire  | ✅     | Land → Budget → Family → Style → Results |
| Template matching     | ✅     | 10 templates, scoring algorithm          |
| 2D floor plan         | ✅     | Multi-floor, room labels, dimensions     |
| 3D massing view       | ✅     | matplotlib 3D, flat/pitched roof         |
| Cost estimation       | ✅     | DZD by wilaya tier, full breakdown       |
| Material suggestions  | ✅     | 3 budget tiers, availability filters     |
| Summary export (PNG)  | ✅     | Single-page summary figure               |
| Arabic/French UI      | ✅     | Language toggle in Streamlit app         |
| 58 wilayas            | ✅     | 4 cost tiers                             |
| Budget status gauge   | ✅     | Green/yellow/red traffic light           |

---

## Data Sources & Assumptions

- **Cost rates**: Based on 2024-2025 Algerian construction market estimates.
  Rates are indicative and should be updated quarterly.
- **Wilaya tiers**: Tier 1 (Algiers metro) to Tier 4 (rural/south).
- **Templates**: 10 typologies covering most common Algerian residential cases.
  Each should be validated by a licensed architect before production use.
- **Materials**: Curated list. Prices are approximate market rates.

---

## Extending the Application

### Add more templates
Edit `data.py` — add entries to `TEMPLATES` list following the same structure.
Each room uses a 0–10 normalized grid that gets scaled to actual dimensions.

### Update material prices
Edit `MATERIALS` dict in `data.py`. Each item: name, unit, price_low, price_high, avail.

### Add wilayas
Edit `WILAYAS` dict in `data.py` and assign a tier (1–4).

### Add a new cost category
Add to `COST_RATES` in `data.py` and reference it in `full_cost_estimate()` in `engine.py`.

---

## Legal Disclaimer

BINAA is a planning aid tool. All estimates are indicative only.
This application does not constitute architectural or engineering services.
Always consult a licensed architect (architecte agréé) before construction.

---

## License
Proprietary — BINAA Startup Project 2026
