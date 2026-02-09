import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from datetime import date
from facture import Facture, FactureStatus

# --- CONFIGURATION DE LA PAGE ---
st.set_page_config(
    page_title="NetVision - Recouvrement",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- INJECTION DE CSS PERSONNALISÉ (Premium UI) ---
def apply_theme(dark_mode):
    if dark_mode:
        bg_app = "#1e293b"
        bg_sidebar = "#0f172a"
        text_main = "#ffffff"
        text_sub = "#f3f4f6"
        text_muted = "#9ca3af"
        text_amount = "#ffffff"
        border_color = "#374151"
        card_bg = "#334155" # Darker card for dark mode
        card_border = "#475569"
    else:
        bg_app = "#f1f5f9" # Bleu/Gris Profond Doux (#f1f5f9 or #e2e8f0)
        bg_sidebar = "#0f172a" 
        text_main = "#1e293b" 
        text_sub = "#475569" 
        text_muted = "#94a3b8" 
        text_amount = "#1e293b" 
        border_color = "#e2e8f0"
        card_bg = "#ffffff" 
        card_border = "#cbd5e1" # Bordure plus sombre

    st.markdown(f'''
    <style>
        /* 1. Force le fond de toute l'application */
        .stApp {{
            background: {bg_app} !important;
        }}
        /* 2. Force la Sidebar */
        section[data-testid="stSidebar"] {{
            background-color: {bg_sidebar} !important;
        }}
        /* 3. Supprime les bordures et lignes blanches parasites */
        header, .stDivider {{
            background: transparent !important;
            display: none !important;
        }}
        /* 4. Force les titres */
        h1, h2, h3, .stMarkdown p {{
            color: {text_main} !important;
        }}
        
        /* 5. Custom Classes for Dynamic Theme */
        .text-main {{ color: {text_main} !important; }}
        .text-sub {{ color: {text_sub} !important; }}
        .text-muted {{ color: {text_muted} !important; }}
        .text-amount {{ color: {text_amount} !important; }}
        .separator {{ border-bottom: 1px solid {border_color}; margin-top: 12px; opacity: 0.3; }}

        /* 6. KPI CARDS (Light & Pro) */
        [data-testid="stMetric"] {{
            background-color: {card_bg};
            border: 1px solid {card_border};
            padding: 15px 20px;
            border-radius: 12px;
            box-shadow: 0 4px 6px -1px rgb(0 0 0 / 0.1);
        }}
        /* Force label colors in Metric to match theme*/
        [data-testid="stMetricLabel"] p {{
            color: {text_muted} !important;
            font-size: 0.9rem !important;
            font-weight: 600;
        }}
        [data-testid="stMetricValue"] div {{
            color: {text_amount} !important;
            font-family: 'Inter', sans-serif;
            font-weight: 700;
        }}

        /* BADGES PASTEL FLUO */
        .badge-base {{
            padding: 4px 12px;
            border-radius: 6px;
            font-weight: 700;
            font-size: 0.8rem;
            display: inline-block;
            min-width: 90px;
            text-align: center;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}
        /* SOLDEE: Vert Pastel Fond, Texte Foncé */
        .badge-paid {{ background-color: #d1fae5 !important; color: #065f46 !important; border: 1px solid #34d399; }}
        
        /* EN ATTENTE: Bleu Clair Pastel */
        .badge-wait {{ background-color: #e0f2fe !important; color: #075985 !important; border: 1px solid #38bdf8; }}
        
        /* RETARD: Rouge Pastel */
        .badge-danger {{ background-color: #fee2e2 !important; color: #991b1b !important; border: 1px solid #f87171; }}
        .badge-warn {{ background-color: #ffedd5 !important; color: #9a3412 !important; border: 1px solid #fb923c; }}

        /* ACTION BUTTON (CYAN PRO) */
        div.stButton > button {{
            border-radius: 8px; /* Rounded 8px */
            border: none;
            background-color: #00D1FF; /* Cyan Electric */
            color: #0f172a; /* Dark Slate Text */
            font-weight: 700;
            font-size: 0.9rem;
        }}
        div.stButton > button:hover {{
            background-color: #22d3ee; /* Lighter Cyan */
            box-shadow: 0 0 15px rgba(0, 209, 255, 0.5);
            color: #000000;
        }}
        
        /* 7. INPUT FIELDS VISIBILITY (Light/Dark Fix) */
        /* Force Input Background to Light Grey/White and Text to Dark for visibility */
        input[type="text"], input[type="number"] {{
            background-color: #ffffff !important; /* Pure White */
            color: #000000 !important; /* Pure Black */
            border: 1px solid #cccccc !important; /* Visible Grey Border 1px */
            border-radius: 6px !important;
        }}
        /* Labels Visibility - Force Dark Anthracite/Black */
        /* Target generic labels AND specific Streamlit widget labels */
        .stTextInput label p, .stNumberInput label p, .stSelectbox label p, .stSlider label p {{
            color: #000000 !important; /* Pure Black */
            font-weight: 700 !important;
            font-size: 1rem !important;
        }}
        /* Markdown Text in Settings (Using a specific container reference if possible, otherwise generic p) */
        
        /* Focus state */
        input:focus {{
            border-color: #00D1FF !important;
            box-shadow: 0 0 0 2px rgba(0, 209, 255, 0.2) !important;
        }}
        /* Selectbox specific */
        div[data-baseweb="select"] > div {{
            background-color: #ffffff !important;
            color: #000000 !important;
            border-color: #cccccc !important;
        }}
        
        /* 8. SAVE BUTTON - BLEU ROI */
        .save-btn > button {{
            background-color: #2563eb !important; /* Royal Blue */
            color: white !important;
            font-size: 1.1rem !important;
            padding: 0.75rem 1rem !important;
            border: 1px solid #1d4ed8 !important;
            width: 100%;
        }}
        .save-btn > button:hover {{
            background-color: #1d4ed8 !important;
            box-shadow: 0 4px 12px rgba(37, 99, 235, 0.3);
        }}
        
        /* 9. SETTINGS ICONS */
        .settings-icon {{
            font-size: 1.5rem;
            margin-right: 8px;
            vertical-align: middle;
        }}
        
        /* 10. SIDEBAR SIMULATION BUTTONS (APPLE STYLE PILLS) */
        /* Save Sim - Emerald */
        .sim-btn-save > button {{
            background-color: #10b981 !important; /* Emerald 500 */
            color: white !important;
            border-radius: 20px !important; /* Pill Shape */
            border: none !important;
            font-weight: 700 !important;
            box-shadow: 0 4px 6px -1px rgba(16, 185, 129, 0.3);
            transition: all 0.2s ease-in-out;
        }}
        .sim-btn-save > button:hover {{
            background-color: #059669 !important; /* Emerald 600 */
            box-shadow: 0 6px 8px -1px rgba(16, 185, 129, 0.5);
            transform: translateY(-1px);
        }}
        
        /* Cancel Sim - Dark Slate */
        .sim-btn-cancel > button {{
            background-color: #334155 !important; /* Slate 700 */
            color: #f8fafc !important; /* Slate 50 */
            border-radius: 20px !important;
            border: none !important;
            font-weight: 700 !important;
            box-shadow: 0 4px 6px -1px rgba(51, 65, 85, 0.3);
            transition: all 0.2s ease-in-out;
        }}
        .sim-btn-cancel > button:hover {{
            background-color: #1e293b !important; /* Slate 800 */
            box-shadow: 0 6px 8px -1px rgba(51, 65, 85, 0.5);
            transform: translateY(-1px);
        }}
    </style>
    ''', unsafe_allow_html=True)

# --- FONCTIONS UTILITAIRES ---
# --- FONCTIONS UTILITAIRES ---
# --- FONCTIONS UTILITAIRES ---
def get_badge_html(status):
    if status == FactureStatus.SOLDEE:
        return f'<span class="badge-base badge-paid">Soldée</span>'
    elif status == FactureStatus.MISE_EN_DEMEURE:
        return f'<span class="badge-base badge-danger">Mise en Demeure</span>'
    elif status in [FactureStatus.RELANCE_1, FactureStatus.RELANCE_2]:
        return f'<span class="badge-base badge-warn">Relance</span>'
    return f'<span class="badge-base badge-wait">En attente</span>'

# Utilisation de la logique existante de main.py pour l'initialisation
# On copie la logique d'init mais on la cache pour ne pas recréer les objets à chaque refresh
@st.cache_resource
def get_data_manager():
    # Simulation d'une base de données persistante en mémoire
    from main import init_factures
    return init_factures()

# --- LOGIQUE PRINCIPALE ---
def main():
    # --- ACTION BAR & THEME ---
    with st.sidebar:
        dark_mode = st.toggle("🌙 Mode Sombre", value=False)
    
    apply_theme(dark_mode)

    # Chargement des données
    factures = get_data_manager()
    
    # --- MISE A JOUR DES STATUTS (Fix: avoid "EN ATTENTE") ---
    # On force le recalcul dès l'ouverture
    
    # Init Session State for Paid Invoices
    if "paid_invoices" not in st.session_state:
        st.session_state["paid_invoices"] = set()
        
    # Init Session State for Settings (Official/Live State)
    if "company_name" not in st.session_state: st.session_state["company_name"] = ""
    if "company_siret" not in st.session_state: st.session_state["company_siret"] = ""
    if "company_iban" not in st.session_state: st.session_state["company_iban"] = ""
    if "social_rate" not in st.session_state: st.session_state["social_rate"] = 22.0
    if "vat_rate" not in st.session_state: st.session_state["vat_rate"] = 20.0
    if "revenue_goal" not in st.session_state: st.session_state["revenue_goal"] = 50000.0

    # Init Form State (Draft State for Widgets)
    # We must ensure they exist so widgets don't crash, initialized with current live values
    if "form_company_name" not in st.session_state: st.session_state["form_company_name"] = st.session_state["company_name"]
    if "form_company_siret" not in st.session_state: st.session_state["form_company_siret"] = st.session_state["company_siret"]
    if "form_company_iban" not in st.session_state: st.session_state["form_company_iban"] = st.session_state["company_iban"]
    if "form_social_rate" not in st.session_state: st.session_state["form_social_rate"] = st.session_state["social_rate"]
    if "form_vat_rate" not in st.session_state: st.session_state["form_vat_rate"] = st.session_state["vat_rate"]
    if "form_revenue_goal" not in st.session_state: st.session_state["form_revenue_goal"] = st.session_state["revenue_goal"]

    # Callbacks for Settings Actions
    def save_settings_callback():
        st.session_state["company_name"] = st.session_state["form_company_name"]
        st.session_state["company_siret"] = st.session_state["form_company_siret"]
        st.session_state["company_iban"] = st.session_state["form_company_iban"]
        st.session_state["social_rate"] = st.session_state["form_social_rate"]
        st.session_state["vat_rate"] = st.session_state["form_vat_rate"]
        st.session_state["revenue_goal"] = st.session_state["form_revenue_goal"]
        st.session_state["settings_saved"] = True # Trigger success message
        
    def cancel_settings_callback():
        # Revert form state to official state
        st.session_state["form_company_name"] = st.session_state["company_name"]
        st.session_state["form_company_siret"] = st.session_state["company_siret"]
        st.session_state["form_company_iban"] = st.session_state["company_iban"]
        st.session_state["form_social_rate"] = st.session_state["social_rate"]
        st.session_state["form_vat_rate"] = st.session_state["vat_rate"]
        st.session_state["form_revenue_goal"] = st.session_state["revenue_goal"]
        st.session_state["settings_saved"] = False

    for f in factures:
        # DATA TEST 2025: Distribution Spatiale des encaissements & Cohérence Nom/Statut
        
        # F001 -> Janvier (Bon Payeur)
        if f.id_facture == "F001":
            f.client_name = "Agence Créative Paris"
            f.date_due = date(2025, 1, 15)
            f.status = FactureStatus.SOLDEE
            
        # F003 -> Mars (Bon Payeur)
        elif f.id_facture == "F003":
            f.client_name = "Start-up Innovante"
            f.date_due = date(2025, 3, 10)
            f.status = FactureStatus.SOLDEE
            
        # F005 -> Juin (Bon Payeur)
        elif f.id_facture == "F005":
            f.client_name = "Groupe Industriel Est"
            f.date_due = date(2025, 6, 20)
            f.status = FactureStatus.SOLDEE
            
        # F007 -> Septembre (Bon Payeur)
        elif f.id_facture == "F007":
            f.client_name = "Cabinet Conseil RH"
            f.date_due = date(2025, 9, 5)
            f.status = FactureStatus.SOLDEE
        
        # F004 -> Novembre (Bon Payeur)
        elif f.id_facture == "F004":
            f.client_name = "Tech Solutions Ltd"
            f.date_due = date(2025, 11, 15)
            f.status = FactureStatus.SOLDEE
        
        # F002 -> Futur (En Attente)
        elif f.id_facture == "F002":
            f.client_name = "Projet En Cours"
            f.date_due = date(2025, 12, 15) # Fin d'année
            f.status = FactureStatus.A_ECHEANCE

        # LES MAUVAIS PAYEURS (Mise en Demeure / Retard)
        elif f.id_facture == "F006":
             f.client_name = "Mauvais Payeur SAS"
             f.date_due = date(2025, 2, 1) # Vieux retard
             # Status sera calculé par update_status comme très en retard
             
        elif f.id_facture == "F008":  
             pass

        else:
             # Les autres (ex: F005 original became Good, let's keep one bad guy)
             if "Mauvais" in f.client_name or "Oubli" in f.client_name:
                 f.date_due = date(2025, 4, 1) # Retard moyen
             else:
                 f.date_due = f.date_due.replace(year=2025)
        
        # PERSISTENCE: Apply Manual Payments overrides
        if f.id_facture in st.session_state["paid_invoices"]:
            f.status = FactureStatus.SOLDEE

        f.update_status()
    
    # --- SIDEBAR ---
    with st.sidebar:
        st.title("⚖️ NetVision")
        st.write("---")
        # Icons added to menu + Key for navigation control
        menu = st.radio("Navigation", ["📊 Dashboard", "➕ Ajouter Facture", "⚙️ Paramètres"], key="navigation_menu")
        
        st.write("---")
        st.write("### 📊 Analyse Revenus")
        
        # Calculs Avancés
        vat_rate_val = st.session_state.get("vat_rate", 20.0)
        social_rate_val = st.session_state.get("social_rate", 22.0)
        
        total_prevu = sum(f.amount_ttc for f in factures)
        total_encaisse = sum(f.amount_ttc for f in factures if f.status == FactureStatus.SOLDEE)
        
        # APPROXIMATION: User asked for "Sélecteur Taux TVA"
        tva_collectee = total_encaisse * (vat_rate_val / 100)
        
        # New: Revenu Net Estimé (Simulation Social)
        revenu_net_estime = (total_encaisse - tva_collectee) * (1 - social_rate_val / 100)

        # Taux de recouvrement
        if total_prevu > 0:
            taux_recouvrement = (total_encaisse / total_prevu) * 100
        else:
            taux_recouvrement = 0

        st.metric("TVA collectée", f"{tva_collectee:,.2f} €", help=f"Calculé sur un taux de {vat_rate_val}% sur les montants encaissés")
        st.metric("Revenu Net Estimé", f"{revenu_net_estime:,.2f} €", help=f"Estimation après déduction TVA et {social_rate_val}% de charges")
        
        st.write("---")
        st.write("---")
        # Final Feature: Simulation Slider
        st.write("### 🔮 Simulation Trésorerie")
        
        # Simulation Callbacks
        def reset_sim():
            st.session_state["sim_slider"] = 0
            
        def save_sim():
            st.toast("✅ Simulation enregistrée (Visuel)", icon="💾")

        # Buttons Row (Above Slider)
        c_sim_save, c_sim_cancel = st.columns(2)
        with c_sim_save:
             st.markdown('<div class="sim-btn-save">', unsafe_allow_html=True)
             st.button("💾 Enregistrer", on_click=save_sim, key="btn_save_sim", use_container_width=True)
             st.markdown('</div>', unsafe_allow_html=True)
             
        with c_sim_cancel:
             st.markdown('<div class="sim-btn-cancel">', unsafe_allow_html=True)
             st.button("↺ Annuler", on_click=reset_sim, key="btn_reset_sim", use_container_width=True)
             st.markdown('</div>', unsafe_allow_html=True)

        # Slider with session state key for auto-update from callback
        sim_taux = st.slider("Simulation : Encaissement des retards (%)", 0, 100, 0, key="sim_slider")
        
        # Jauge Semi-Circulaire (Gauge Chart type Revolut)
        # Donut Chart pour Taux de Recouvrement (Anneau Fin)
        fig_gauge = go.Figure(go.Pie(
            values=[taux_recouvrement, 100-taux_recouvrement],
            labels=["Recouvré", "Reste"],
            hole=0.85, # Anneau très fin
            sort=False,
            marker=dict(colors=["#00D1FF", "#374151"], line=dict(color='#111827', width=0)),
            textinfo='none',
            hoverinfo='label+percent'
        ))
        
        # Ajout du texte au centre
        fig_gauge.update_layout(
            annotations=[dict(text=f"{int(taux_recouvrement)}%", x=0.5, y=0.5, font_size=24, font_color="white", showarrow=False)],
            showlegend=False,
            height=180,
            margin=dict(l=20, r=20, t=20, b=20),
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)'
        )
        st.write("Taux de Recouvrement")
        st.plotly_chart(fig_gauge, use_container_width=True)
        
        st.write("---")
        st.write("### Actions Rapides")
        if st.button("🔄 Rafraîchir & Scanner", use_container_width=True):
            with st.spinner("Analyse des retards en cours..."):
                for f in factures:
                    f.update_status()
            st.success("Statuts mis à jour !")
            
    if menu == "📊 Dashboard":
        # Pass simulation param to render_dashboard
        render_dashboard(factures, sim_taux)
    elif menu == "➕ Ajouter Facture":
        st.markdown("### ➕ Nouvelle Facture")
        st.write("Saisie simplifiée pour ajouter une facture au suivi.")
        
        col_form, col_display = st.columns(2)
        
        with col_form:
            new_client = st.text_input("Nom du Client", placeholder="Ex: Studio Design SAS")
            new_desc = st.text_input("Description", placeholder="Ex: Refonte Site Web")
            new_amount_ht = st.number_input("Montant HT (€)", min_value=0.0, step=100.0, format="%.2f")
            new_due_date = st.date_input("Date d'échéance", value=date.today()) # Fixed: Removed timedelta logic
        
        # Simple Calculation Display
        tva_calc = new_amount_ht * 0.20
        ttc_calc = new_amount_ht * 1.20
        
        with col_display:
            st.markdown("#### 📝 Récapitulatif")
            st.write(f"**Montant HT :** {new_amount_ht:,.2f} €")
            st.write(f"**TVA (20%) :** {tva_calc:,.2f} €")
            st.markdown(f"### Total TTC : {ttc_calc:,.2f} €")

        st.write("---")
        
        if st.button("💾 Enregistrer la Facture", use_container_width=True, type="primary"):
            if new_client and new_amount_ht > 0:
                new_id = f"F{len(factures)+1:03d}"
                new_facture = Facture(
                    id_facture=new_id,
                    client_name=new_client,
                    client_email="contact@client.com", # Placeholder restoration
                    amount_ttc=ttc_calc,
                    date_due=new_due_date,
                    status=FactureStatus.A_ECHEANCE
                )
                new_facture.description = new_desc # Attach description dynamically
                
                factures.append(new_facture)
                if 'df_factures' in st.session_state:
                         del st.session_state['df_factures']
                
                st.success("✅ Facture ajoutée avec succès !")
            else:
                st.error("⚠️ Veuillez remplir le nom du client et un montant valide.")
    elif menu == "⚙️ Paramètres":
        st.markdown("### ⚙️ Centre de Contrôle")
        
        st.markdown("#### <span class='settings-icon'>🏢</span> Informations Entreprise", unsafe_allow_html=True)
        # Layout amélioré avec icônes
        col_company, col_bank = st.columns(2)
        
        with col_company:
            st.markdown("<p style='color:#1e293b; font-weight:600; margin-bottom:5px;'>Nom de l'entreprise</p>", unsafe_allow_html=True)
            st.text_input("Nom de l'entreprise", key="form_company_name", placeholder="Ex: Mon Entreprise SAS", label_visibility="collapsed")
            
            st.markdown("<p style='color:#1e293b; font-weight:600; margin-bottom:5px; margin-top:15px;'>🏢 Numéro SIRET</p>", unsafe_allow_html=True)
            st.text_input("Numéro SIRET", key="form_company_siret", placeholder="14 chiffres", label_visibility="collapsed")
            
        with col_bank:
            st.markdown("<p style='color:#1e293b; font-weight:600; margin-bottom:5px;'>🏦 IBAN</p>", unsafe_allow_html=True)
            st.text_input("IBAN", key="form_company_iban", placeholder="FR76 ...", label_visibility="collapsed")
            
        st.markdown("---")
        st.markdown("#### <span class='settings-icon'>⚖️</span> Comptabilité & Objectifs", unsafe_allow_html=True)
        
        col_rates, col_goal = st.columns(2)
        with col_rates:
             st.markdown("<p style='color:#1e293b; font-weight:600; margin-bottom:5px;'>Taux de TVA (%)</p>", unsafe_allow_html=True)
             st.selectbox("Taux de TVA", [0.0, 5.5, 10.0, 20.0], key="form_vat_rate", label_visibility="collapsed")
             
             st.markdown("<p style='color:#1e293b; font-weight:600; margin-bottom:5px; margin-top:15px;'>Taux de Cotisations Sociales (%)</p>", unsafe_allow_html=True)
             st.slider("Taux de Cotisations Sociales", 0.0, 50.0, step=0.5, key="form_social_rate", help="Déduit du CA pour l'estimation net", label_visibility="collapsed")
            
        with col_goal:
            st.markdown("<p style='color:#1e293b; font-weight:600; margin-bottom:5px;'>🎯 Objectif CA Annuel (€)</p>", unsafe_allow_html=True)
            st.number_input("Objectif CA", min_value=0.0, step=1000.0, key="form_revenue_goal", label_visibility="collapsed")
            
        st.markdown("---")
        
        # Bouton Save Large et Bleu
        c_cancel, c_save, c_void = st.columns([1, 1, 2])
        
        with c_cancel:
             # Grey Cancel Button
             st.button("Annuler / Retour", on_click=cancel_settings_callback, use_container_width=True)
             
        with c_save:
             st.markdown('<div class="save-btn">', unsafe_allow_html=True)
             st.button("💾 Enregistrer la Version Finale", on_click=save_settings_callback, use_container_width=True)
             st.markdown('</div>', unsafe_allow_html=True)

        # Success Message Handling (triggered by state)
        if st.session_state.get("settings_saved", False):
             st.success("✅ Configuration NetVision enregistrée !")
             st.session_state["settings_saved"] = False # Reset flag after showing

def render_dashboard(factures, sim_taux=0): # Accept sim_taux
    # --- FOCUS DU JOUR (WIDGET ALERT) ---
    from datetime import timedelta # Ensure import logic is covered
    
    factures_non_soldees = [f for f in factures if f.status != FactureStatus.SOLDEE]
    if factures_non_soldees:
        critical_invoice = min(factures_non_soldees, key=lambda x: x.date_due)
        st.markdown(f"""
        <div style="background-color: #fef2f2; border-left: 5px solid #ef4444; padding: 15px; border-radius: 5px; margin-bottom: 20px;">
            <p style="color: #991b1b; margin:0; font-weight:bold; font-size: 1.1em;">🚨 Focus du Jour : Relance Critique</p>
            <p style="color: #7f1d1d; margin:0; margin-top:5px;">La facture <strong>#{critical_invoice.id_facture}</strong> de <strong>{critical_invoice.amount_ttc} €</strong> (Client : {critical_invoice.client_name}) est la plus ancienne (Échéance : {critical_invoice.date_due}).</p>
        </div>
        """, unsafe_allow_html=True)

    # --- PREPARATION DES DONNEES ---
    data = []
    priorite = {
        FactureStatus.MISE_EN_DEMEURE: 0,
        FactureStatus.RELANCE_2: 1,
        FactureStatus.RELANCE_1: 2,
        FactureStatus.A_ECHEANCE: 3,
        FactureStatus.SOLDEE: 4
    }
    factures_tries = sorted(factures, key=lambda x: priorite.get(x.status, 99))
    
    for f in factures_tries:
        retard = f.calculer_jours_retard()
        retard_display = f"{retard}j" if retard > 0 and f.status != FactureStatus.SOLDEE else "-"
        # Audit Action
        last_action = getattr(f, 'last_action_date', '-')
        
        data.append({
            "Objet_Python": f,
            "ID": f.id_facture,
            "Client": f.client_name,
            "Montant": f"{f.amount_ttc:,.2f} €", # Format with 2 decimals
            "Retard": retard_display,
            "DerniereAction": last_action, # For column
            "Statut_Badge": get_badge_html(f.status)
        })
    df = pd.DataFrame(data)
    # Fix NameError / Scope issue: Ensure df is explicitly stored in session state if needed
    if 'df_factures' not in st.session_state:
        st.session_state['df_factures'] = df

    # --- KPIS ---
    col1, col2, col3 = st.columns(3)
    
    total_paye = sum(f.amount_ttc for f in factures if f.status == FactureStatus.SOLDEE)
    total_impaye = sum(f.obtenir_total_du() for f in factures if f.status != FactureStatus.SOLDEE)
    nb_actions = sum(1 for f in factures if f.status in [FactureStatus.RELANCE_1, FactureStatus.RELANCE_2, FactureStatus.MISE_EN_DEMEURE])
    
    # Calculate recovery rate for Health Tip
    total_prevu = sum(f.amount_ttc for f in factures)
    t_recouv = (total_paye / total_prevu * 100) if total_prevu > 0 else 0
    
    col1.metric("💰 Total Encaissé", f"{total_paye:,.2f} €")
    col2.metric("🕒 Reste à Percevoir", f"{total_impaye:,.2f} €", delta_color="inverse")
    col3.metric("🚨 Actions Requises", f"{nb_actions} factures", delta_color="inverse")
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # --- GRAPHIQUE REVENUS (NEON FLOW CORRECTED) ---
    st.markdown("### 📈 Performance Financière")

    # 1. Base Real Data
    df_chart = pd.DataFrame([
        {"Date": f.date_due, "Montant": f.amount_ttc, "Type": "Encaissé" if f.status == FactureStatus.SOLDEE else "En attente"}
        for f in factures
    ])
    df_chart["Date"] = pd.to_datetime(df_chart["Date"])
    
    # 2. Force Full Year Skeleton (Jan-Dec of 2025)
    target_year = 2025
    full_year_dates = pd.date_range(start=f"{target_year}-01-01", end=f"{target_year}-12-31", freq='D')
    df_skeleton = pd.DataFrame({"Date": full_year_dates})
    
    # Merge skeleton with actual data
    df_chart_full = pd.merge(df_skeleton, df_chart, on="Date", how="left")
    df_chart_full["Montant"] = df_chart_full["Montant"].fillna(0)
    df_chart_full["Type"] = df_chart_full["Type"].fillna("None")
    
    # Logic: 
    # - Total_Prevu increases on due date
    # - Total_Encaisse increases on due date IF Type=Encaissé (simplified logic as we don't have pay date)
    
    # We want cumulative sum over the year
    df_chart_full["Montant_Prevu"] = df_chart_full["Montant"] # All amounts are expected
    df_chart_full["Montant_Encaisse"] = df_chart_full.apply(lambda x: x["Montant"] if x["Type"] == "Encaissé" else 0, axis=1)
    
    df_merged = df_chart_full.copy()
    df_merged["Total_Prevu"] = df_merged["Montant_Prevu"].cumsum()
    
    # FIXED: Default Objective Logic (Requested)
    # Target Line based on Annual Goal
    annual_goal = st.session_state.get("revenue_goal", 50000.0)
    
    # We maintain the "Total_Prevu" as "Facturé" (Invoiced Scope)
    # And we add a new line for the Goal.
    
    # Linear interpolation for the goal line over the year
    # df_merged has one row per day.
    df_merged["MonthIdx"] = df_merged["Date"].dt.month
    days_in_year = 365 # Approx
    df_merged["DayOfYear"] = df_merged["Date"].dt.dayofyear
    df_merged["Goal_Line"] = df_merged["DayOfYear"] * (annual_goal / days_in_year)

    df_merged["Total_Encaisse"] = df_merged["Montant_Encaisse"].cumsum()

    # Apply Simulation to Chart Data (Virtual increase of final realized amount)
    # We create a new column or just a separate trace for the "Projected" part
    # Let's add a "Total_Encaisse_Sim" which starts at current level and jumps up at 'today'
    sim_amount = total_impaye * (sim_taux / 100.0)
    current_realized = df_merged["Total_Encaisse"].iloc[-1]
    
    # Filter for markers (End of month only)
    df_markers = df_merged.copy()
    df_markers['Month'] = df_markers['Date'].dt.to_period('M')
    df_markers = df_markers.groupby('Month').tail(1)

    # Calculate Gap for Subtitle
    total_prevu_chart = df_merged["Goal_Line"].iloc[-1] # Target
    total_encaisse_chart = current_realized
    ecart = total_encaisse_chart - total_prevu_chart
    ecart_color = "#ef4444" if ecart < 0 else "#10b981"
    
    # New Dynamic Subtitle logic
    chart_subtitle = f"Écart actuel : <span style='color:{ecart_color}'><b>{ecart:,.2f} €</b></span> par rapport à l'objectif annuel"

    fig = go.Figure()

    # Zone 2: Prévu (Fond discret / Thin Grey) -> Maintenant "Facturé"
    fig.add_trace(go.Scatter(
        x=df_merged["Date"], y=df_merged["Total_Prevu"],
        mode='lines',
        name='Facturé',
        line=dict(width=1, color='#64748b', dash='dot', shape='spline'), # Slate 500
        hovertemplate='Facturé: %{y:,.0f} €<extra></extra>'
    ))

    # Zone 3: Objectif (New Linear Target)
    fig.add_trace(go.Scatter(
        x=df_merged["Date"], y=df_merged["Goal_Line"],
        mode='lines',
        name='Objectif',
        line=dict(width=2, color='#9ca3af', dash='longdash'), 
        hoverinfo='skip'
    ))

    # Zone 1: Encaissé (Royal Blue for Light Pro)
    fig.add_trace(go.Scatter(
        x=df_merged["Date"], y=df_merged["Total_Encaisse"],
        mode='lines',
        name='Réalisé',
        line=dict(width=4, color='#1d4ed8', shape='spline', smoothing=1.3), # Bleu Electrique
        fill='tozeroy', # Zone remplie
        fillcolor='rgba(29, 78, 216, 0.1)', # Electric Blue Light
        hovertemplate='<b style="color:#1d4ed8">%{y:,.0f} €</b><extra></extra>' # Enable hover on line
    ))
    
    # Zone 3: Simulation (Dotted Blue Line projection)
    if sim_amount > 0:
        # We create a 2-point trace from Today to End of Year (or just a jump at today?)
        # Let's make it a horizontal line from Today onwards showing the new level?
        # Or just a point at the end of the year? 
        # User said: "to see if I catch up with the objective". 
        # Best visual: A dashed line continuing from current date to end of year at the new level (Current + Sim).
        today_idx = pd.Timestamp(date.today())
        # Find closest date in df_merged
        # Actually simplest is to plot a line from [Today, Dec 31] with y = [Current+Sim, Current+Sim]
        projected_total = current_realized + sim_amount
        
        fig.add_trace(go.Scatter(
            x=[today_idx, pd.Timestamp(f"{target_year}-12-31")], 
            y=[projected_total, projected_total],
            mode='lines',
            name=f'Simulation (+{int(sim_taux)}%)',
            line=dict(width=2, color='#3b82f6', dash='dash'), # Light Blue Dash
            hovertemplate='<b style="color:#3b82f6">Proj: %{y:,.0f} €</b><extra></extra>'
        ))
        
        # Also connect current realized to projection vertical jump? No, keep it clean.
            
    # Add Markers separately for interactions (circles) - Only End of Month
    fig.add_trace(go.Scatter(
        x=df_markers["Date"], y=df_markers["Total_Encaisse"],
        mode='markers',
        name='Point',
        marker=dict(size=8, color='#1d4ed8', line=dict(color='white', width=2)),
        hovertemplate='<b style="color:#1d4ed8">%{y:,.0f} €</b><extra></extra>',
        showlegend=False
    ))

    fig.update_layout(
        title=dict(
            text=chart_subtitle,
            font=dict(size=14, color="#64748b", family="Inter"),
            x=0,
            y=1,
            xanchor='left',
            yanchor='bottom'
        ),
        height=380, # Slightly increased for title
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(family="Inter, sans-serif", size=11, color="#1e293b"), # Dark Text for Axes
        hovermode="x unified",
        xaxis=dict(
            showgrid=False, showline=False, visible=True, 
            tickformat="%b", tickfont=dict(color='#475569'), # Slate 600
            dtick="M1", # Maintain monthly ticks for clarity
            zeroline=False
        ),
        yaxis=dict(
            showgrid=True, 
            gridcolor='rgba(0,0,0,0.05)', # Dark Grid
            visible=True, 
            zeroline=False
        ), 
        margin=dict(l=0, r=0, t=30, b=0), # Top margin for subtitle
        legend=dict(orientation="h", y=1.2, x=0, bgcolor='rgba(0,0,0,0)', font=dict(color='#334155'))
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # --- LAYOUT ACTIONS (EXPORT & CONSEIL) ---
    c_export, c_advice = st.columns([1, 3])
    
    with c_export:
        # --- EXPORT CSV (MASTER 2) ---
        # Génération d'un DataFrame propre pour l'export (Pas de HTML, Pas d'objets)
        export_data = []
        for f in factures:
            export_data.append({
                "ID Facture": f.id_facture,
                "Client": f.client_name,
                "Email": f.client_email,
                "Montant TTC": f.amount_ttc,
                "Date Échéance": f.date_due,
                "Statut": f.status.value,
                "Jours de Retard": f.calculer_jours_retard() if f.status != FactureStatus.SOLDEE else 0
            })
        
        df_export = pd.DataFrame(export_data)
        # Encodage utf-8-sig pour compatibilité Excel (accents, symboles €)
        csv = df_export.to_csv(index=False, sep=';', decimal=',').encode('utf-8-sig')
        
        st.download_button(
            label="📥 Exporter en CSV",
            data=csv,
            file_name='export_factures.csv',
            mime='text/csv',
            key='download-csv'
        )

    with c_advice:
        # Health Tip (Indicator) - NEW BLUE STYLE
        if total_impaye > 0:
            st.markdown(f"""
            <div style="background-color: #dbeafe; padding: 12px 15px; border-radius: 8px; border-left: 5px solid #1e3a8a; display: flex; align-items: center;">
                <span style="font-size: 1.2rem; margin-right: 10px;">💡</span>
                <span style="color: #1e3a8a; font-weight: 500; font-size: 0.95rem;">
                    <strong>Analyse de Trésorerie :</strong> Il vous manque <strong>{total_impaye:,.2f} €</strong> pour atteindre vos objectifs. Priorisez la relance de vos <strong>{nb_actions} factures</strong> en retard.
                </span>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div style="background-color: #dcfce7; padding: 12px 15px; border-radius: 8px; border-left: 5px solid #166534; display: flex; align-items: center;">
                <span style="font-size: 1.2rem; margin-right: 10px;">✨</span>
                <span style="color: #14532d; font-weight: 500; font-size: 0.95rem;">
                    <strong>Excellence :</strong> Tous vos objectifs sont atteints ! Trésorerie saine à 100%.
                </span>
            </div>
            """, unsafe_allow_html=True)
    # --- RECHERCHE ---
    col_search, col_dummy = st.columns([1, 2])
    with col_search:
        # Help message requested explicitly in placeholder
        search_query = st.text_input("🔍 Rechercher", placeholder="🔍 Rechercher un client ou un numéro de facture (#F00...)", label_visibility="collapsed")
    
    st.markdown("<br>", unsafe_allow_html=True)

    # --- LISTE TUILES (MODERN TILES) ---
    st.markdown("### 🧾 Dernières Factures")
    
    # Filtrage Dynamique (Nom Client OU ID Facture)
    if search_query:
        # Normalize search (lowercase)
        q = search_query.lower()
        # Filter matches in Client OR ID columns
        mask = df["Client"].str.lower().str.contains(q, na=False) | df["ID"].str.lower().str.contains(q, na=False)
        df = df[mask]

    # Calcul du RISQUE
    from collections import Counter
    risk_counter = Counter([f.client_name for f in factures if f.status == FactureStatus.MISE_EN_DEMEURE])

    # Header de Colonnes 
    cols = st.columns([0.6, 2, 0.8, 1.2, 1, 1, 1, 1.4]) 
    headers = ["ID", "CLIENT", "RISQUE", "PAIEME. EST.", "MONTANT", "STATUT", "DERN. ACT.", "ACTIONS"]
    
    for col, h in zip(cols, headers):
        col.markdown(f"<div style='color: #94A3B8; font-size: 0.75em; font-weight: 700; letter-spacing: 1px; margin-bottom: 10px;'>{h}</div>", unsafe_allow_html=True)

    # PDF GENERATION FUNCTION (Inner Helper)
    from fpdf import FPDF
    import io

    def create_invoice_pdf(facture):
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", 'B', 16)
        pdf.cell(0, 10, "FACTURE PROFESSIONNELLE", ln=True, align='C')
        pdf.ln(10)
        
        pdf.set_font("Arial", size=10)
        # Safe text handling for FPDF (latin-1)
        def safe_text(text):
            return str(text).encode('latin-1', 'replace').decode('latin-1')

        pdf.cell(0, 5, f"Facture #{safe_text(facture.id_facture)}", ln=True)
        pdf.cell(0, 5, f"Date: {date.today().strftime('%d/%m/%Y')}", ln=True)
        pdf.ln(5)
        
        pdf.cell(0, 5, f"Client: {safe_text(facture.client_name)}", ln=True)
        pdf.cell(0, 5, f"Email: {safe_text(facture.client_email)}", ln=True)
        
        # Description
        desc = getattr(facture, 'description', 'Prestation de services')
        if desc:
            pdf.ln(5)
            pdf.multi_cell(0, 5, f"Description: {safe_text(desc)}")
            
        pdf.ln(10)
        
        # Table Headers
        pdf.set_fill_color(240, 240, 240)
        pdf.cell(100, 8, "Description", 1, 0, 'L', 1)
        pdf.cell(30, 8, "Montant HT", 1, 0, 'R', 1)
        pdf.cell(30, 8, "TVA (20%)", 1, 0, 'R', 1)
        pdf.cell(30, 8, "TTC", 1, 1, 'R', 1)
        
        # Row
        montant_ht = facture.amount_ttc / 1.2
        tva = facture.amount_ttc - montant_ht
        
        pdf.cell(100, 8, "Prestation forfaitaire", 1)
        pdf.cell(30, 8, f"{montant_ht:.2f}", 1, 0, 'R')
        pdf.cell(30, 8, f"{tva:.2f}", 1, 0, 'R')
        pdf.cell(30, 8, f"{facture.amount_ttc:.2f}", 1, 1, 'R')
        
        pdf.ln(5)
        # Total
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(130, 10, "")
        pdf.cell(30, 10, "NET A PAYER", 0, 0, 'R')
        pdf.cell(30, 10, f"{facture.amount_ttc:.2f} EUR", 0, 1, 'R')
        
        # Penalties if MiseenDemeure
        if facture.status == FactureStatus.MISE_EN_DEMEURE:
             pdf.set_text_color(220, 50, 50)
             pdf.ln(5)
             pdf.cell(0, 10, "MAJORATION RETARD: +40.00 EUR (Indemnité Forfaitaire)", ln=True, align='R')
             pdf.set_text_color(0)
             
        # Footer Statut
        pdf.ln(10)
        status_text = "PAYÉE" if facture.status == FactureStatus.SOLDEE else "A RÉGLER"
        pdf.set_font("Arial", 'I', 10)
        pdf.cell(0, 10, f"Statut: {status_text}", ln=True, align='C')

        return pdf.output(dest='S').encode('latin-1')

    # Liste des factures Stylisée (SaaS Row)
    for index, row in df.iterrows():
        f = row["Objet_Python"]
        
        # Risk Computation
        risk_count = risk_counter.get(f.client_name, 0)
        if risk_count > 2:
            risk_badge = "<span style='color:#ef4444; font-weight:bold; font-size:0.8rem;'>⚠️ Élevé</span>"
        elif risk_count > 0:
             risk_badge = "<span style='color:#f97316; font-weight:bold; font-size:0.8rem;'>⚠️ Moyen</span>"
        else:
            risk_badge = "<span style='color:#10b981; font-weight:bold; font-size:0.8rem;'>✅ Fiable</span>"

        # Payment Estimation (Due + 5 days)
        est_payment_date = f.date_due + timedelta(days=5)
        est_payment_str = est_payment_date.strftime("%d/%m")

        # Calcul HT (20%)
        montant_ht = f.amount_ttc / 1.2

        # Spacer
        st.markdown("<div style='height: 12px'></div>", unsafe_allow_html=True)
        
        with st.container():
            c1, c2, c3, c4, c5, c6, c7, c8 = st.columns([0.6, 2, 0.8, 1.2, 1, 1, 1, 1.4])
            
            # ID
            c1.markdown(f"<span class='text-muted' style='font-family: monospace; font-size: 0.875rem;'>#{row['ID']}</span>", unsafe_allow_html=True)
            
            # Client
            c2.markdown(f"<span class='text-main' style='font-weight: 600; font-size: 1rem;'>{row['Client']}</span>", unsafe_allow_html=True)
            
            # Risque
            c3.markdown(risk_badge, unsafe_allow_html=True)
            
            # Paiement Estimé (New)
            c4.markdown(f"<span class='text-sub' style='font-size: 0.9rem;'>📅 {est_payment_str}</span>", unsafe_allow_html=True)
            
            # Montant TTC (Bleu)
            c5.markdown(f"<div class='text-amount' style='text-align: right; width: 100%; font-weight: 700; font-size: 1rem; padding-right: 1rem;'>{row['Montant']}</div>", unsafe_allow_html=True)
            
            # Statut
            c6.markdown(row["Statut_Badge"], unsafe_allow_html=True)
            
            # Column 7: Audit (Last Action)
            last_act_text = row['DerniereAction']
            if last_act_text != '-':
                c7.markdown(f"<span style='font-size: 0.8rem; color: #475569;'>📩 {last_act_text}</span>", unsafe_allow_html=True)
            else:
                c7.markdown("<span style='color: #cbd5e1;'>-</span>", unsafe_allow_html=True)

            # Actions Buttons + PDF
            # We must handle 3 elements now: Email, PDF, Check
            # Using columns(3) inside the actions column
            
            acol1, acol2, acol3 = c8.columns(3)
            
            if f.status != FactureStatus.SOLDEE:
                # 1. Email (Relance) + AUDIT UPDATE
                if f.status != FactureStatus.A_ECHEANCE:
                     if acol1.button("📩", key=f"rel_{f.id_facture}", help="Envoyer Relance"):
                        # UPDATE AUDIT
                        f.last_action_date = date.today().strftime("%d/%m")
                        st.session_state["selected_facture"] = f
                        st.toast(f"Relance notée pour {f.client_name} !")
                        st.rerun()
                else:
                    acol1.write("")
                
                # 2. PDF (Always available)
                pdf_data = create_invoice_pdf(f)
                acol2.download_button(
                    label="📄",
                    data=pdf_data,
                    file_name=f"Facture_{f.id_facture}.pdf",
                    mime="application/pdf",
                    key=f"pdf_{f.id_facture}",
                    help="Télécharger PDF"
                )

                # 3. Pay (Check)
                if acol3.button("✅", key=f"pay_{f.id_facture}", help="Encaisser"):
                    f.status = FactureStatus.SOLDEE
                    st.session_state["paid_invoices"].add(f.id_facture)
                    st.toast(f"Paiement enregistré pour {f.client_name} ! 💰")
                    st.rerun()
            else:
                # If payée, only PDF
                 pdf_data = create_invoice_pdf(f)
                 acol2.download_button(
                    label="📄",
                    data=pdf_data,
                    file_name=f"Facture_{f.id_facture}.pdf",
                    mime="application/pdf",
                    key=f"pdf_sold_{f.id_facture}",
                    help="Télécharger Reçu"
                )
            
            # Separator
            st.markdown("<div class='separator'></div>", unsafe_allow_html=True)

    # --- POPUP / DETAILS (MODAL PRO) ---
    if "selected_facture" in st.session_state:
        selected_f = st.session_state["selected_facture"]
        email_modal(selected_f)

@st.experimental_dialog("📧 Relance Client")
def email_modal(f):
    # 1. Calcul des intérêts (3x Taux Légal - Simulation)
    # Taux légal ~4% -> 3x = 12%
    jours_retard = f.calculer_jours_retard()
    interets = (f.amount_ttc * 0.12 * jours_retard) / 365
    interets = round(interets, 2) if jours_retard > 0 else 0.00
    
    # 2. Génération du Message
    # On surcharge le message standard pour inclure les intérêts
    subject = f"Relance Facture #{f.id_facture} - {f.client_name}"
    
    body = (
        f"Bonjour {f.client_name},\n\n"
        f"Sauf erreur de notre part, la facture #{f.id_facture} de {f.amount_ttc} € est toujours impayée.\n"
        f"Date d'échéance : {f.date_due}\n"
        f"Retard : {jours_retard} jours\n\n"
    )
    
    if jours_retard > 0:
        body += (
            f"Conformément à nos CGV, des pénalités de retard s'appliquent (3x taux légal) :\n"
            f"- Base : {f.amount_ttc} €\n"
            f"- Montant intérêts : {interets} €\n"
            f"--------------------------------\n"
            f"TOTAL RÉCLAMÉ : {f.amount_ttc + interets} €\n"
            f"--------------------------------\n\n"
        )
    
    body += "Merci de procéder au règlement sans délai.\n\nCordialement,\nService Comptabilité"

    st.write(f"**Destinataire** : {f.client_email}")
    st.write(f"**Montant** : {f.amount_ttc} € (+ {interets} € intérêts)")
    
    # Zone de texte modifiable
    msg_final = st.text_area("Message à envoyer :", value=body, height=250)
    
    col_a, col_b = st.columns(2)
    
    # Bouton Copier (Simulation UX)
    if col_a.button("📋 Copier le texte", use_container_width=True):
        st.toast("Texte copié dans le presse-papier !")
        
    # Bouton Mailto (Vrai lien)
    import urllib.parse
    safe_subject = urllib.parse.quote(subject)
    safe_body = urllib.parse.quote(msg_final)
    mailto_link = f"mailto:{f.client_email}?subject={safe_subject}&body={safe_body}"
    
    col_b.markdown(f'''
        <a href="{mailto_link}" target="_blank" style="text-decoration:none;">
            <button style="
                width: 100%;
                background-color: #00D1FF;
                color: #0f172a;
                border: none;
                padding: 0.6rem;
                border-radius: 8px;
                font-weight: 700;
                cursor: pointer;
            ">
            🚀 Envoyer l'email
            </button>
        </a>
        ''', unsafe_allow_html=True)
        
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("Fermer"):
        del st.session_state["selected_facture"]
        st.rerun()

if __name__ == "__main__":
    main()
