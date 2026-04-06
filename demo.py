"""
BINAA — Standalone Demo
Runs with matplotlib + numpy only (no Streamlit needed).
Generates a full project summary as a PNG file.

Usage:  python demo.py
        python demo.py --interactive   (asks questions in terminal)
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

import argparse
from engine import (
    ProjectInput, match_template, full_cost_estimate,
    get_materials, get_budget_status, scale_template_to_land,
)
from visualizer import render_summary_figure


def dzd(v): return f"{v:,.0f} DZD"


def print_header():
    print()
    print("=" * 60)
    print("   BINAA — بناء   |   Générateur de Concept de Maison")
    print("   Algeria House Concept Generator")
    print("=" * 60)
    print()


def get_input_interactive() -> ProjectInput:
    from data import WILAYAS
    p = ProjectInput()

    print("── TERRAIN ─────────────────────────────────────────────")
    p.land_width = float(input("  Largeur du terrain (m) [défaut 12]: ") or 12)
    p.land_depth = float(input("  Profondeur du terrain (m) [défaut 15]: ") or 15)

    print("\n  Wilayas disponibles (quelques exemples):")
    sample = [(16,"Alger"),(31,"Oran"),(25,"Constantine"),(19,"Setif"),
              (15,"Tizi-Ouzou"),(6,"Bejaia"),(5,"Batna"),(7,"Biskra")]
    for code, name in sample:
        print(f"    {code:3d}  {name}")
    p.wilaya_code = int(input("  Code wilaya [défaut 19=Setif]: ") or 19)
    if p.wilaya_code not in WILAYAS:
        p.wilaya_code = 16

    zone_q = input("  Zone (1=Urbain, 2=Peri-urbain, 3=Rural) [défaut 2]: ") or "2"
    p.zone_type = {"1": "urban", "2": "peri_urban", "3": "rural"}.get(zone_q, "peri_urban")

    print("\n── BUDGET ──────────────────────────────────────────────")
    p.budget_dzd = int(input("  Budget total (DZD) [défaut 10000000]: ") or 10_000_000)

    print("\n── FAMILLE ─────────────────────────────────────────────")
    p.occupants   = int(input("  Nombre de personnes [défaut 5]: ") or 5)
    p.generations = int(input("  Générations (1/2/3) [défaut 2]: ") or 2)
    p.has_garage  = (input("  Garage? (o/n) [n]: ") or "n").lower() == "o"
    p.has_commercial = (input("  Local commercial? (o/n) [n]: ") or "n").lower() == "o"

    print("\n── STYLE ───────────────────────────────────────────────")
    fl_q = input("  Niveaux (0=RDC, 1=R+1, 2=R+2) [défaut 1]: ") or "1"
    p.floor_count = int(fl_q)
    roof_q = input("  Toiture (1=Plate, 2=Pente) [défaut 1]: ") or "1"
    p.roof_type = "flat" if roof_q == "1" else "pitched"
    style_q = input("  Style (1=Moderne, 2=Traditionnel, 3=Rustique) [défaut 1]: ") or "1"
    p.style_tag = {"1": "modern", "2": "traditional", "3": "rustic"}.get(style_q, "modern")

    return p


def get_input_default() -> ProjectInput:
    """Default demo project — Setif, middle-class family, R+1."""
    p = ProjectInput(
        land_width    = 12.0,
        land_depth    = 15.0,
        wilaya_code   = 19,        # Setif
        zone_type     = "peri_urban",
        budget_dzd    = 9_500_000,
        budget_tier   = "standard",
        occupants     = 5,
        generations   = 2,
        has_garage    = False,
        has_commercial= False,
        has_courtyard = False,
        floor_count   = 1,
        roof_type     = "flat",
        style_tag     = "modern",
    )
    return p


def run_demo(p: ProjectInput, output_path: str = "BINAA_demo.png"):
    print_header()
    from data import WILAYAS
    wilaya_info = WILAYAS.get(p.wilaya_code, {})
    print(f"  Wilaya:           {wilaya_info.get('name', '?')} (Tier {p.wilaya_tier})")
    print(f"  Terrain:          {p.land_width}m × {p.land_depth}m = {p.gross_area:.0f}m²")
    print(f"  Surface nette:    {p.net_buildable_area:.0f}m²")
    print(f"  Budget:           {dzd(p.budget_dzd)}")
    print(f"  Famille:          {p.occupants} pers., {p.generations} gén.")
    print(f"  Style:            R+{p.floor_count}, {p.roof_type}, {p.style_tag}")
    print()

    # ── Step 1: Template matching ──────────────────────────────
    print("  [1/5] Sélection du template...", end="", flush=True)
    tmpl, scores = match_template(p)
    print(f" → {tmpl['id']} — {tmpl['name']} (score: {scores[0].total:.2f})")

    print()
    print("  Top 3 templates:")
    for s in scores[:3]:
        print(f"    {s.template['id']:4s}  {s.template['name']:<35s}  "
              f"score={s.total:.2f}  "
              f"[area={s.area_fit:.2f} prog={s.programme_fit:.2f} "
              f"budget={s.budget_fit:.2f} style={s.style_fit:.2f}]")
    print()

    # ── Step 2: Scale rooms ────────────────────────────────────
    print("  [2/5] Mise à l'échelle du plan...", end="", flush=True)
    scaled = scale_template_to_land(tmpl, p.land_width, p.land_depth)
    print(f" → {len(scaled)} pièces positionnées")

    # ── Step 3: Cost estimate ──────────────────────────────────
    print("  [3/5] Estimation du coût...", end="", flush=True)
    cost = full_cost_estimate(tmpl, p)
    status, color, msg = get_budget_status(p.budget_dzd, cost)
    print(f" → {dzd(cost['total_low'])} – {dzd(cost['total_high'])}")
    print()

    print("  Décomposition du coût:")
    for cat, (lo, hi) in cost["breakdown"].items():
        bar_len = int(hi / cost["total_high"] * 30)
        bar = "█" * bar_len + "░" * (30 - bar_len)
        print(f"    {cat:<35s}  {bar}  {dzd(lo):>20s} – {dzd(hi)}")
    print()
    print(f"  {'TOTAL BAS':35s}  {dzd(cost['total_low']):>20s}")
    print(f"  {'TOTAL HAUT':35s}  {dzd(cost['total_high']):>20s}")
    print(f"  {'BUDGET DISPONIBLE':35s}  {dzd(p.budget_dzd):>20s}")
    print()

    if status == "ok":
        print(f"  ✅ {msg}")
    elif status == "tight":
        print(f"  ⚠️  {msg}")
    else:
        print(f"  ❌ {msg}")
    print()

    # ── Step 4: Materials ──────────────────────────────────────
    print("  [4/5] Sélection des matériaux...", end="", flush=True)
    mats = get_materials(p.budget_tier, p.wilaya_tier)
    total_items = sum(len(v) for v in mats.values())
    print(f" → {total_items} matériaux pour {len(mats)} catégories")

    print()
    for cat, items in mats.items():
        print(f"  📦 {cat}:")
        for item in items[:3]:  # Show top 3 per category
            print(f"     • {item['name']:<35s}  "
                  f"{dzd(item['price_low'])} – {dzd(item['price_high'])} "
                  f"/ {item['unit']}  [{item['avail']}]")

    print()

    # ── Step 5: Render summary ────────────────────────────────
    print(f"  [5/5] Rendu du résumé → {output_path}...", end="", flush=True)
    img = render_summary_figure(scaled, tmpl, cost, p, lang="fr")
    with open(output_path, "wb") as f:
        f.write(img)
    print(" ✅ Enregistré!")

    print()
    print("=" * 60)
    print(f"  Fichier généré: {os.path.abspath(output_path)}")
    print()
    print("  Pour lancer l'application complète:")
    print("    pip install streamlit")
    print("    streamlit run app.py")
    print("=" * 60)
    print()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="BINAA — Demo")
    parser.add_argument("--interactive", "-i", action="store_true",
                        help="Mode interactif (saisie manuelle)")
    parser.add_argument("--output", "-o", default="BINAA_demo.png",
                        help="Fichier de sortie PNG")
    args = parser.parse_args()

    if args.interactive:
        p = get_input_interactive()
        from engine import classify_budget_tier
        p.budget_tier = classify_budget_tier(p.budget_dzd,
                                             p.net_buildable_area or 100)
    else:
        p = get_input_default()

    run_demo(p, args.output)
