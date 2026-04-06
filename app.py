"""
BINAA — Main Application
Streamlit multi-step questionnaire interface.

Run:  streamlit run app.py
Deps: pip install streamlit matplotlib numpy
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

import streamlit as st
from data import WILAYAS
from engine import (
    ProjectInput, match_template, full_cost_estimate,
    get_materials, get_budget_status, classify_budget_tier,
    scale_template_to_land,
)
from visualizer import (
    render_floor_plan, render_3d_massing,
    render_cost_chart, render_summary_figure,
)

# ─────────────────────────────────────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="BINAA — بناء",
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ─────────────────────────────────────────────────────────────────────────────
# STYLE
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');
  html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

  .stApp { background: #F8FAFC; }

  .binaa-header {
    background: linear-gradient(135deg, #1A3C5E 0%, #0F2744 100%);
    color: white; padding: 2rem 2.5rem; border-radius: 12px;
    margin-bottom: 1.5rem;
  }
  .binaa-header h1 { font-size: 2.6rem; font-weight: 800; margin: 0; color: #E8622A; }
  .binaa-header p  { margin: 0.4rem 0 0; opacity: 0.8; font-size: 1rem; }

  .step-badge {
    display: inline-block; background: #E8622A; color: white;
    border-radius: 50%; width: 2rem; height: 2rem;
    line-height: 2rem; text-align: center; font-weight: 700;
    margin-right: 0.5rem; font-size: 0.9rem;
  }
  .step-title { font-size: 1.4rem; font-weight: 700; color: #1A3C5E; }

  .info-card {
    background: #EBF2FA; border-left: 4px solid #1A3C5E;
    padding: 0.9rem 1.2rem; border-radius: 6px; margin: 0.8rem 0;
    font-size: 0.9rem; color: #374151;
  }
  .warn-card {
    background: #FDF0EA; border-left: 4px solid #E8622A;
    padding: 0.9rem 1.2rem; border-radius: 6px; margin: 0.8rem 0;
    font-size: 0.9rem;
  }
  .ok-card {
    background: #ECFDF5; border-left: 4px solid #16A34A;
    padding: 0.9rem 1.2rem; border-radius: 6px; margin: 0.8rem 0;
    font-size: 0.9rem;
  }
  .err-card {
    background: #FEF2F2; border-left: 4px solid #DC2626;
    padding: 0.9rem 1.2rem; border-radius: 6px; margin: 0.8rem 0;
    font-size: 0.9rem;
  }

  .metric-box {
    background: white; border: 1px solid #E2E8F0; border-radius: 10px;
    padding: 1rem 1.2rem; text-align: center; box-shadow: 0 1px 4px rgba(0,0,0,0.06);
  }
  .metric-box .val { font-size: 1.6rem; font-weight: 700; color: #1A3C5E; }
  .metric-box .lbl { font-size: 0.78rem; color: #64748B; margin-top: 0.2rem; }

  .progress-bar-outer {
    background: #E2E8F0; border-radius: 6px; height: 8px;
    margin-bottom: 1.5rem;
  }
  .progress-bar-inner {
    background: linear-gradient(90deg, #1A3C5E, #E8622A);
    height: 8px; border-radius: 6px; transition: width 0.4s;
  }

  div.stButton > button {
    background: #E8622A; color: white; border: none;
    border-radius: 8px; padding: 0.6rem 2rem;
    font-weight: 600; font-size: 1rem;
    transition: background 0.2s;
  }
  div.stButton > button:hover { background: #C4501F; }

  .mat-item {
    background: white; border: 1px solid #E2E8F0; border-radius: 8px;
    padding: 0.6rem 1rem; margin: 0.35rem 0;
    display: flex; justify-content: space-between; align-items: center;
  }
  .mat-name { font-weight: 600; color: #1A3C5E; font-size: 0.88rem; }
  .mat-price { color: #E8622A; font-weight: 700; font-size: 0.88rem; }
  .mat-avail { color: #64748B; font-size: 0.75rem; }

  .disclaimer {
    background: #F1F5F9; border-radius: 8px; padding: 0.8rem 1rem;
    font-size: 0.78rem; color: #64748B; margin-top: 1.5rem;
    border: 1px solid #E2E8F0;
  }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# TRANSLATIONS
# ─────────────────────────────────────────────────────────────────────────────
T = {
    "fr": {
        "title":        "BINAA — بناء",
        "subtitle":     "Transformez votre terrain et budget en concept de maison en 10 minutes",
        "step_land":    "Informations sur le terrain",
        "step_budget":  "Budget de construction",
        "step_family":  "Composition familiale",
        "step_style":   "Style et hauteur",
        "step_plan":    "Plan de masse",
        "step_3d":      "Maquette 3D",
        "step_mats":    "Matériaux suggérés",
        "step_cost":    "Estimation du coût",
        "step_export":  "Résumé et export",
        "next":         "Continuer →",
        "prev":         "← Retour",
        "restart":      "🔄 Recommencer",
        "download":     "⬇ Télécharger le résumé (PNG)",
    },
    "ar": {
        "title":        "بِناء — BINAA",
        "subtitle":     "حوّل أرضك وميزانيتك إلى مشروع منزل في 10 دقائق",
        "step_land":    "معلومات القطعة",
        "step_budget":  "ميزانية البناء",
        "step_family":  "تكوين الأسرة",
        "step_style":   "الطراز والارتفاع",
        "step_plan":    "المخطط الأرضي",
        "step_3d":      "النموذج ثلاثي الأبعاد",
        "step_mats":    "مواد البناء المقترحة",
        "step_cost":    "تقدير التكلفة",
        "step_export":  "الملخص والتصدير",
        "next":         "متابعة ←",
        "prev":         "→ رجوع",
        "restart":      "🔄 إعادة البدء",
        "download":     "⬇ تحميل الملخص",
    }
}

# ─────────────────────────────────────────────────────────────────────────────
# SESSION STATE INIT
# ─────────────────────────────────────────────────────────────────────────────
if "step" not in st.session_state:
    st.session_state.step = 0
if "lang" not in st.session_state:
    st.session_state.lang = "fr"
if "project" not in st.session_state:
    st.session_state.project = ProjectInput()
if "template" not in st.session_state:
    st.session_state.template = None
if "cost" not in st.session_state:
    st.session_state.cost = None
if "scaled_rooms" not in st.session_state:
    st.session_state.scaled_rooms = None

lang = st.session_state.lang
t    = T[lang]
p    = st.session_state.project

TOTAL_STEPS = 9

# ─────────────────────────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────────────────────────
def dzd(val: float) -> str:
    return f"{val:,.0f} DZD"

def usd(val: float) -> str:
    return f"≈ ${val/137:,.0f}"

def next_step(): st.session_state.step += 1
def prev_step(): st.session_state.step -= 1
def restart():
    st.session_state.step = 0
    st.session_state.project = ProjectInput()
    st.session_state.template = None
    st.session_state.cost = None
    st.session_state.scaled_rooms = None

# ─────────────────────────────────────────────────────────────────────────────
# HEADER
# ─────────────────────────────────────────────────────────────────────────────
col_hdr, col_lang, col_restart = st.columns([6, 1, 1])
with col_hdr:
    st.markdown(f"""
    <div class="binaa-header">
      <h1>{t['title']}</h1>
      <p>{t['subtitle']}</p>
    </div>
    """, unsafe_allow_html=True)
with col_lang:
    st.markdown("<br>", unsafe_allow_html=True)
    new_lang = st.selectbox("🌐", ["fr", "ar"],
                            index=0 if lang == "fr" else 1,
                            label_visibility="collapsed")
    if new_lang != lang:
        st.session_state.lang = new_lang
        st.rerun()
with col_restart:
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button(t["restart"], use_container_width=True):
        restart(); st.rerun()

# Progress bar
pct = int((st.session_state.step / TOTAL_STEPS) * 100)
st.markdown(f"""
<div class="progress-bar-outer">
  <div class="progress-bar-inner" style="width:{pct}%"></div>
</div>
<p style="color:#64748B;font-size:0.82rem;margin-top:-1rem;">
  Étape {st.session_state.step + 1} sur {TOTAL_STEPS}
</p>
""", unsafe_allow_html=True)

step = st.session_state.step

# ─────────────────────────────────────────────────────────────────────────────
# STEP 0 — WELCOME
# ─────────────────────────────────────────────────────────────────────────────
if step == 0:
    st.markdown("""
    <div class="step-title">
      <span class="step-badge">0</span>Bienvenue sur BINAA
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    for col, icon, title, desc in [
        (col1, "🏗️", "Plan de masse", "Obtenez un plan 2D réaliste basé sur vos dimensions"),
        (col2, "📐", "Volume 3D", "Visualisez le volume et la hauteur de votre future maison"),
        (col3, "💰", "Estimation DZD", "Coût estimé calibré par wilaya et qualité de finitions"),
    ]:
        with col:
            st.markdown(f"""
            <div class="metric-box">
              <div style="font-size:2rem">{icon}</div>
              <div class="val" style="font-size:1rem">{title}</div>
              <div class="lbl">{desc}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("""
    <div class="info-card">
    ℹ️  <strong>Ce que BINAA n'est PAS</strong> — BINAA est un outil d'aide à la décision.
    Les résultats sont indicatifs et ne remplacent pas un architecte agréé.
    Toujours consulter un professionnel avant de commencer la construction.
    </div>
    """, unsafe_allow_html=True)

    if st.button(f"{t['next']}  Commencer", use_container_width=False):
        next_step(); st.rerun()

# ─────────────────────────────────────────────────────────────────────────────
# STEP 1 — LAND
# ─────────────────────────────────────────────────────────────────────────────
elif step == 1:
    st.markdown(f"""
    <div class="step-title">
      <span class="step-badge">1</span>{t['step_land']}
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        width = st.number_input("Largeur du terrain (m)", min_value=4.0,
                                max_value=100.0, value=float(p.land_width) or 12.0,
                                step=0.5, format="%.1f")
        depth = st.number_input("Profondeur du terrain (m)", min_value=4.0,
                                max_value=100.0, value=float(p.land_depth) or 15.0,
                                step=0.5, format="%.1f")

        # Wilaya selector
        wilaya_options = {v["name"]: k for k, v in sorted(
            WILAYAS.items(), key=lambda x: x[1]["name"])}
        wilaya_names = sorted(wilaya_options.keys())
        current_name = WILAYAS.get(p.wilaya_code, WILAYAS[16])["name"]
        if current_name not in wilaya_names:
            current_name = "Alger"
        sel_wilaya = st.selectbox("Wilaya", wilaya_names,
                                  index=wilaya_names.index(current_name))

    with col2:
        zone_opts = {"Urbain (ville)": "urban",
                     "Péri-urbain (banlieue)": "peri_urban",
                     "Rural (campagne)": "rural"}
        zone_key = st.selectbox("Type de zone", list(zone_opts.keys()))
        zone_val = zone_opts[zone_key]

        # Computed area
        p_tmp = ProjectInput(land_width=width, land_depth=depth,
                             wilaya_code=wilaya_options[sel_wilaya],
                             zone_type=zone_val)
        gross  = p_tmp.gross_area
        net    = p_tmp.net_buildable_area
        sb     = p_tmp.setback

        st.markdown(f"""
        <div class="info-card">
        📏 <strong>Surface brute:</strong> {gross:.0f} m²<br>
        🏗️ <strong>Surface constructible nette:</strong> {net:.0f} m²<br>
        📐 <strong>Reculs:</strong> Avant {sb['front']}m · Côtés {sb['sides']}m · Arrière {sb['rear']}m
        </div>
        """, unsafe_allow_html=True)

        if net < 40:
            st.markdown("""<div class="err-card">
            ⚠️ Surface constructible insuffisante (&lt; 40m²). Vérifiez les dimensions.
            </div>""", unsafe_allow_html=True)
        elif net < 60:
            st.markdown("""<div class="warn-card">
            ⚠️ Surface constructible réduite. Conception compacte recommandée.
            </div>""", unsafe_allow_html=True)
        else:
            st.markdown(f"""<div class="ok-card">
            ✅ Surface constructible suffisante pour les typologies standard.
            </div>""", unsafe_allow_html=True)

    col_prev, col_next = st.columns([1, 5])
    with col_prev:
        if st.button(t["prev"]): prev_step(); st.rerun()
    with col_next:
        if st.button(t["next"]):
            p.land_width  = width
            p.land_depth  = depth
            p.wilaya_code = wilaya_options[sel_wilaya]
            p.zone_type   = zone_val
            next_step(); st.rerun()

# ─────────────────────────────────────────────────────────────────────────────
# STEP 2 — BUDGET
# ─────────────────────────────────────────────────────────────────────────────
elif step == 2:
    st.markdown(f"""
    <div class="step-title">
      <span class="step-badge">2</span>{t['step_budget']}
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns([2, 1])
    with col1:
        preset_labels = ["5,000,000 DZD", "8,000,000 DZD",
                         "12,000,000 DZD", "20,000,000 DZD", "Personnalisé"]
        preset_vals   = [5_000_000, 8_000_000, 12_000_000, 20_000_000, None]
        current_idx   = 4  # default: custom
        if p.budget_dzd in preset_vals[:-1]:
            current_idx = preset_vals.index(p.budget_dzd)

        preset_sel = st.radio("Budget rapide", preset_labels,
                              index=current_idx, horizontal=True)
        preset_idx = preset_labels.index(preset_sel)

        if preset_vals[preset_idx] is not None:
            budget_input = preset_vals[preset_idx]
        else:
            budget_input = st.number_input(
                "Budget total (DZD)", min_value=2_000_000,
                max_value=100_000_000, value=int(p.budget_dzd) or 10_000_000,
                step=500_000, format="%d"
            )

        budget_tier = classify_budget_tier(budget_input, p.net_buildable_area or 100)
        tier_labels = {"economy": "Économique", "standard": "Standard", "premium": "Premium"}
        tier_colors = {"economy": "#D97706", "standard": "#1A3C5E", "premium": "#7C3AED"}

        st.markdown(f"""
        <div class="info-card">
        💵 <strong>Budget saisi:</strong> {dzd(budget_input)} &nbsp; {usd(budget_input)}<br>
        📊 <strong>Gamme détectée:</strong>
        <span style="color:{tier_colors[budget_tier]};font-weight:700">
          {tier_labels[budget_tier]}
        </span><br>
        📐 <strong>Coût/m²:</strong> ~{dzd(budget_input / max(p.net_buildable_area, 100))} / m²
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        tier_info = {
            "economy": ("< 55,000 DZD/m²",
                        "Matériaux de base, finitions simples. Carrelage économique, peinture standard."),
            "standard": ("55,000–85,000 DZD/m²",
                         "Bonne qualité, finitions soignées. Carrelage 60x60, aluminium double vitrage."),
            "premium": ("> 85,000 DZD/m²",
                        "Haut de gamme. Marbre, parquet, menuiserie thermolaquée, équipements importés."),
        }
        info = tier_info[budget_tier]
        st.markdown(f"""
        <div class="warn-card" style="font-size:0.85rem">
        <strong>{tier_labels[budget_tier]}</strong><br>
        {info[0]}<br><br>
        {info[1]}
        </div>
        """, unsafe_allow_html=True)

    col_prev, col_next = st.columns([1, 5])
    with col_prev:
        if st.button(t["prev"]): prev_step(); st.rerun()
    with col_next:
        if st.button(t["next"]):
            p.budget_dzd  = budget_input
            p.budget_tier = budget_tier
            next_step(); st.rerun()

# ─────────────────────────────────────────────────────────────────────────────
# STEP 3 — FAMILY
# ─────────────────────────────────────────────────────────────────────────────
elif step == 3:
    st.markdown(f"""
    <div class="step-title">
      <span class="step-badge">3</span>{t['step_family']}
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        occupants = st.slider("Nombre de personnes", 1, 15,
                              value=int(p.occupants) or 4)
        generations = st.selectbox("Générations vivant ensemble",
                                   [1, 2, 3],
                                   index=int(p.generations) - 1,
                                   format_func=lambda x: {
                                       1: "1 génération (couple/famille nucléaire)",
                                       2: "2 générations (parents + enfants)",
                                       3: "3 générations (grands-parents inclus)"
                                   }[x])
    with col2:
        has_commercial = st.checkbox("Local commercial au RDC",
                                     value=p.has_commercial,
                                     help="Boutique, atelier, cabinet médical...")
        has_garage     = st.checkbox("Garage voiture", value=p.has_garage)
        has_courtyard  = st.checkbox("Cour intérieure (architecture traditionnelle)",
                                     value=p.has_courtyard)

    # Programme preview
    from engine import _derive_required_programme
    prog = _derive_required_programme(ProjectInput(
        occupants=occupants, generations=generations,
        has_commercial=has_commercial, has_garage=has_garage,
        has_courtyard=has_courtyard
    ))
    prog_count = {}
    for r in prog:
        prog_count[r] = prog_count.get(r, 0) + 1

    labels_fr = {
        "chambre": "Chambre", "salon": "Salon famille",
        "salon_g": "Salon guest", "cuisine": "Cuisine",
        "sdb": "Salle de bain", "local": "Local comm.",
        "garage": "Garage", "cour": "Cour", "suite": "Suite indép.",
    }
    programme_str = " · ".join(
        f"{v}× {labels_fr.get(k, k)}" for k, v in prog_count.items()
    )
    st.markdown(f"""
    <div class="ok-card">
    🏠 <strong>Programme généré:</strong> {programme_str}
    </div>
    """, unsafe_allow_html=True)

    col_prev, col_next = st.columns([1, 5])
    with col_prev:
        if st.button(t["prev"]): prev_step(); st.rerun()
    with col_next:
        if st.button(t["next"]):
            p.occupants      = occupants
            p.generations    = generations
            p.has_commercial = has_commercial
            p.has_garage     = has_garage
            p.has_courtyard  = has_courtyard
            next_step(); st.rerun()

# ─────────────────────────────────────────────────────────────────────────────
# STEP 4 — STYLE & FLOORS
# ─────────────────────────────────────────────────────────────────────────────
elif step == 4:
    st.markdown(f"""
    <div class="step-title">
      <span class="step-badge">4</span>{t['step_style']}
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    with col1:
        floor_map = {"RDC seulement (R+0)": 0,
                     "Rez + 1 étage (R+1)": 1,
                     "Rez + 2 étages (R+2)": 2}
        floor_sel = st.selectbox("Nombre de niveaux",
                                 list(floor_map.keys()),
                                 index=int(p.floor_count))
        floor_count = floor_map[floor_sel]

        # Budget warning for R+2
        if floor_count == 2 and p.budget_dzd < 12_000_000:
            st.markdown("""<div class="warn-card" style="font-size:0.82rem">
            ⚠️ R+2 nécessite un budget minimum d'environ <strong>12 M DZD</strong>.
            Votre budget pourrait être insuffisant.
            </div>""", unsafe_allow_html=True)

    with col2:
        roof_map = {"Toit plat (toit-terrasse)": "flat",
                    "Toit en pente (tuile)": "pitched"}
        roof_sel = st.selectbox("Type de toiture", list(roof_map.keys()),
                                index=0 if p.roof_type == "flat" else 1)
        roof_type = roof_map[roof_sel]

    with col3:
        style_map = {"Moderne": "modern",
                     "Traditionnel": "traditional",
                     "Rustique / Rural": "rustic"}
        style_sel = st.selectbox("Style architectural", list(style_map.keys()))
        style_tag = style_map[style_sel]

    # Info card
    total_h = (floor_count + 1) * 3.0
    st.markdown(f"""
    <div class="info-card">
    🏗️ <strong>{floor_sel}</strong>  ·  hauteur totale ~{total_h:.0f}m<br>
    🏠 <strong>Toiture:</strong> {roof_sel}<br>
    🎨 <strong>Style:</strong> {style_sel}
    </div>
    """, unsafe_allow_html=True)

    col_prev, col_next = st.columns([1, 5])
    with col_prev:
        if st.button(t["prev"]): prev_step(); st.rerun()
    with col_next:
        if st.button(t["next"]):
            p.floor_count = floor_count
            p.roof_type   = roof_type
            p.style_tag   = style_tag
            # Run matching engine
            tmpl, scores = match_template(p)
            st.session_state.template = tmpl
            scaled = scale_template_to_land(tmpl, p.land_width, p.land_depth)
            st.session_state.scaled_rooms = scaled
            next_step(); st.rerun()

# ─────────────────────────────────────────────────────────────────────────────
# STEP 5 — FLOOR PLAN
# ─────────────────────────────────────────────────────────────────────────────
elif step == 5:
    tmpl = st.session_state.template
    scaled = st.session_state.scaled_rooms

    st.markdown(f"""
    <div class="step-title">
      <span class="step-badge">5</span>{t['step_plan']}
    </div>
    """, unsafe_allow_html=True)

    if tmpl is None:
        st.error("Erreur: aucun template sélectionné. Recommencez.")
    else:
        col1, col2 = st.columns([3, 1])
        with col1:
            plan_png = render_floor_plan(
                scaled, tmpl, p.land_width, p.land_depth, lang
            )
            st.image(plan_png, use_column_width=True)

        with col2:
            st.markdown(f"""
            <div class="metric-box">
              <div class="val">{tmpl['id']}</div>
              <div class="lbl">{tmpl['name']}</div>
            </div>
            """, unsafe_allow_html=True)
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown(f"""
            <div class="info-card" style="font-size:0.85rem">
            📐 <strong>Emprise:</strong> {tmpl['footprint_w']:.1f}×{tmpl['footprint_d']:.1f}m<br>
            🏗️ <strong>Surface bâtie:</strong> ~{tmpl['base_area']*(tmpl['floors']+1)}m²<br>
            🏠 <strong>Niveaux:</strong> {tmpl['floors']+1}<br><br>
            <em>{tmpl['description']}</em>
            </div>
            """, unsafe_allow_html=True)

            # Room list
            st.markdown("**Pièces (RDC):**")
            rdc_rooms = [r for r in scaled if r["floor"] == 0]
            for r in rdc_rooms:
                name = r["name_fr"] if lang == "fr" else r.get("name_ar", r["name_fr"])
                st.markdown(f"- {name}: **{r['area_m2']}m²**")

    col_prev, col_next = st.columns([1, 5])
    with col_prev:
        if st.button(t["prev"]): prev_step(); st.rerun()
    with col_next:
        if st.button(t["next"]): next_step(); st.rerun()

# ─────────────────────────────────────────────────────────────────────────────
# STEP 6 — 3D MASSING
# ─────────────────────────────────────────────────────────────────────────────
elif step == 6:
    tmpl = st.session_state.template
    st.markdown(f"""
    <div class="step-title">
      <span class="step-badge">6</span>{t['step_3d']}
    </div>
    """, unsafe_allow_html=True)

    if tmpl is None:
        st.error("Erreur de session. Recommencez.")
    else:
        massing_png = render_3d_massing(tmpl, p.land_width, p.land_depth,
                                        p.roof_type)
        col1, col2 = st.columns([3, 1])
        with col1:
            st.image(massing_png, use_column_width=True)
        with col2:
            total_h = (tmpl["floors"] + 1) * 3.0
            st.markdown(f"""
            <div class="info-card" style="font-size:0.85rem">
            📏 <strong>Hauteur totale:</strong> {total_h:.0f}m<br>
            🏠 <strong>Emprise au sol:</strong> {tmpl['footprint_w']:.1f}×{tmpl['footprint_d']:.1f}m<br>
            🏗️ <strong>Toiture:</strong> {'En pente' if p.roof_type=='pitched' else 'Plate (toit-terrasse)'}<br>
            </div>
            """, unsafe_allow_html=True)
            st.markdown("""
            <div class="warn-card" style="font-size:0.8rem">
            ℹ️ Ce modèle 3D est une maquette volumétrique simplifiée.
            Il représente l'enveloppe extérieure du bâtiment, pas les finitions.
            </div>
            """, unsafe_allow_html=True)

    col_prev, col_next = st.columns([1, 5])
    with col_prev:
        if st.button(t["prev"]): prev_step(); st.rerun()
    with col_next:
        if st.button(t["next"]): next_step(); st.rerun()

# ─────────────────────────────────────────────────────────────────────────────
# STEP 7 — MATERIALS
# ─────────────────────────────────────────────────────────────────────────────
elif step == 7:
    st.markdown(f"""
    <div class="step-title">
      <span class="step-badge">7</span>{t['step_mats']}
    </div>
    """, unsafe_allow_html=True)

    materials = get_materials(p.budget_tier, p.wilaya_tier)
    tier_labels = {"economy": "Économique", "standard": "Standard", "premium": "Premium"}

    st.markdown(f"""
    <div class="info-card">
    📍 <strong>Wilaya:</strong> {p.wilaya_name}  ·
    💰 <strong>Gamme:</strong> {tier_labels.get(p.budget_tier, 'Standard')}  ·
    🏗️ <strong>Matériaux calibrés pour votre zone</strong>
    </div>
    """, unsafe_allow_html=True)

    for category, items in materials.items():
        with st.expander(f"📦 {category}", expanded=True):
            for item in items:
                name = item["name"]
                name_ar = item.get("name_ar", "")
                lo, hi = item["price_low"], item["price_high"]
                avail = item["avail"]
                unit = item["unit"]
                avail_icon = "✅" if "Partout" in avail else "🏙️"
                st.markdown(f"""
                <div class="mat-item">
                  <div>
                    <span class="mat-name">{name}</span>
                    <span style="color:#94A3B8;font-size:0.8rem;margin-left:6px">{name_ar}</span>
                    <br>
                    <span class="mat-avail">{avail_icon} {avail} · par {unit}</span>
                  </div>
                  <span class="mat-price">{dzd(lo)} – {dzd(hi)}</span>
                </div>
                """, unsafe_allow_html=True)

    col_prev, col_next = st.columns([1, 5])
    with col_prev:
        if st.button(t["prev"]): prev_step(); st.rerun()
    with col_next:
        if st.button(t["next"]):
            # Pre-compute cost for next step
            if st.session_state.template:
                cost = full_cost_estimate(st.session_state.template, p)
                st.session_state.cost = cost
            next_step(); st.rerun()

# ─────────────────────────────────────────────────────────────────────────────
# STEP 8 — COST ESTIMATE
# ─────────────────────────────────────────────────────────────────────────────
elif step == 8:
    st.markdown(f"""
    <div class="step-title">
      <span class="step-badge">8</span>{t['step_cost']}
    </div>
    """, unsafe_allow_html=True)

    cost = st.session_state.cost
    if cost is None and st.session_state.template:
        cost = full_cost_estimate(st.session_state.template, p)
        st.session_state.cost = cost

    if cost is None:
        st.error("Erreur de calcul. Recommencez.")
    else:
        status, color, msg = get_budget_status(p.budget_dzd, cost)

        st.markdown(f"""
        <div style="background:{color}15;border-left:5px solid {color};
        padding:1rem 1.2rem;border-radius:6px;margin-bottom:1rem">
        <strong style="color:{color}">{msg}</strong>
        </div>
        """, unsafe_allow_html=True)

        # Key metrics
        mc1, mc2, mc3, mc4 = st.columns(4)
        for col, val, lbl in [
            (mc1, dzd(cost["total_low"]),         "Estimation basse"),
            (mc2, dzd(cost["total_mid"]),          "Estimation médiane"),
            (mc3, dzd(cost["total_high"]),         "Estimation haute"),
            (mc4, f"{cost['built_area']:.0f} m²", "Surface bâtie"),
        ]:
            with col:
                st.markdown(f"""
                <div class="metric-box">
                  <div class="val" style="font-size:1.1rem">{val}</div>
                  <div class="lbl">{lbl}</div>
                </div>
                """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        cost_png = render_cost_chart(cost, p.budget_dzd)
        st.image(cost_png, use_column_width=True)

        # Detailed breakdown table
        with st.expander("📋 Détail du calcul", expanded=False):
            for cat, (lo, hi) in cost["breakdown"].items():
                st.markdown(f"""
                <div style="display:flex;justify-content:space-between;
                padding:0.4rem 0.6rem;border-bottom:1px solid #E2E8F0;font-size:0.88rem">
                  <span style="color:#374151">{cat}</span>
                  <span style="color:#E8622A;font-weight:600">
                    {dzd(lo)} – {dzd(hi)}
                  </span>
                </div>
                """, unsafe_allow_html=True)

        st.markdown("""
        <div class="disclaimer">
        ⚖️ <strong>Avis légal:</strong> Cette estimation est fournie à titre indicatif uniquement.
        Les prix réels peuvent varier selon les conditions locales, la disponibilité des matériaux,
        et les méthodes de construction. BINAA n'est pas un service d'architecture agréé.
        Consultez toujours un architecte ou ingénieur certifié avant tout projet de construction.
        </div>
        """, unsafe_allow_html=True)

    col_prev, col_next = st.columns([1, 5])
    with col_prev:
        if st.button(t["prev"]): prev_step(); st.rerun()
    with col_next:
        if st.button(t["next"]): next_step(); st.rerun()

# ─────────────────────────────────────────────────────────────────────────────
# STEP 9 — SUMMARY & EXPORT
# ─────────────────────────────────────────────────────────────────────────────
elif step >= 9:
    st.markdown(f"""
    <div class="step-title">
      <span class="step-badge">✓</span>{t['step_export']}
    </div>
    """, unsafe_allow_html=True)

    tmpl   = st.session_state.template
    cost   = st.session_state.cost
    scaled = st.session_state.scaled_rooms

    if tmpl and cost and scaled:
        # Generate summary figure
        with st.spinner("Génération du résumé..."):
            summary_png = render_summary_figure(scaled, tmpl, cost, p, lang)

        st.image(summary_png, use_column_width=True)

        # Download button
        st.download_button(
            label=t["download"],
            data=summary_png,
            file_name=f"BINAA_{tmpl['id']}_{p.wilaya_name}.png",
            mime="image/png",
            use_container_width=False,
        )

        st.markdown("<br>", unsafe_allow_html=True)

        # Next steps CTA
        st.markdown("""
        <div class="info-card">
        <strong>🚀 Prochaines étapes recommandées:</strong><br>
        1. Prenez rendez-vous avec un architecte agréé dans votre wilaya<br>
        2. Obtenez 3 devis de maçons/entrepreneurs locaux<br>
        3. Vérifiez les exigences de permis de construire auprès de votre APC<br>
        4. Constituez votre dossier: plan de masse, plan de situation, acte de propriété
        </div>
        """, unsafe_allow_html=True)

        # Project summary table
        with st.expander("📊 Récapitulatif du projet", expanded=True):
            data = {
                "Paramètre": [
                    "Wilaya", "Terrain", "Surface brute", "Surface constructible",
                    "Budget", "Gamme finitions", "Template", "Niveaux",
                    "Toiture", "Style", "Surface bâtie",
                    "Coût estimé (bas)", "Coût estimé (haut)",
                ],
                "Valeur": [
                    p.wilaya_name,
                    f"{p.land_width}m × {p.land_depth}m",
                    f"{p.gross_area:.0f} m²",
                    f"{p.net_buildable_area:.0f} m²",
                    dzd(p.budget_dzd),
                    p.budget_tier.capitalize(),
                    f"{tmpl['id']} — {tmpl['name']}",
                    f"R+{tmpl['floors']}",
                    "Toit plat" if p.roof_type == "flat" else "Toit en pente",
                    p.style_tag.capitalize(),
                    f"{cost['built_area']:.0f} m²",
                    dzd(cost["total_low"]),
                    dzd(cost["total_high"]),
                ]
            }
            import pandas as pd
            st.table(pd.DataFrame(data).set_index("Paramètre"))
    else:
        st.error("Données manquantes. Recommencez depuis le début.")

    col_prev, _ = st.columns([1, 5])
    with col_prev:
        if st.button(t["prev"]): prev_step(); st.rerun()

# ─────────────────────────────────────────────────────────────────────────────
# SIDEBAR — Debug info (hide in production)
# ─────────────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 🔧 Debug")
    st.write(f"Step: {step}")
    st.write(f"Lang: {lang}")
    if st.session_state.template:
        st.write(f"Template: {st.session_state.template['id']}")
    st.write(f"Land: {p.land_width}×{p.land_depth}")
    st.write(f"Budget: {dzd(p.budget_dzd)}")
    st.write(f"Wilaya: {p.wilaya_name} (Tier {p.wilaya_tier})")
