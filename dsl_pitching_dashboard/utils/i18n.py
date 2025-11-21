import streamlit as st

# Minimal EN/ES dictionary. Add keys as needed.
DICT = {
    "en": {
        "app.title": "DSL Pitching Dashboard",
        "home.data_source": "Data Source (CSV only)",
        "home.no_db": "This app never touches a database. Point it to a folder with CSVs, or upload files below.",
        "home.schemas": "Expected CSV Schemas",
        "home.mode": "Choose data input mode:",
        "home.mode.folder": "Folder path",
        "home.mode.upload": "Manual upload",
        "home.folder.label": "Absolute/relative folder path containing required CSVs",
        "home.folder.load": "Load from folder",
        "home.upload.tip": "Upload the required CSVs. You can upload them one by one in any order.",
        "home.upload.use": "Use uploaded files",
        "home.loaded": "Loaded CSVs from",
        "home.success.switch": "Switch pages to explore.",
        "home.quick_peek": "Quick Peek",
        "home.navigate_tip": "Navigate using the sidebar to Leaderboards, Plan Management, or Player Pages.",
        "leaderboards.title": "Leaderboards",
        "leaderboards.filters": "Filters",
        "leaderboards.pitch_type": "Pitch Type",
        "leaderboards.count": "Count",
        "leaderboards.batter_hand": "Batter Hand",
        "leaderboards.date_range": "Date range",
        "leaderboards.metric": "Metric",
        "leaderboards.sort_desc": "Sort descending",
        "leaderboards.tip": "Tip: Use the sidebar to slice by pitch type, count, batter hand, and date.",
        "plan.title": "Plan Management",
        "plan.edit_tip": "Edit in-place then export to CSV. No database required.",
        "plan.tab.goals": "Goals",
        "plan.tab.plans": "Plans",
        "plan.save_goals": "Save Goals to CSV",
        "plan.save_plans": "Save Plans to CSV",
        "player.title": "Individual Player Pages",
        "player.select": "Select Player",
        "player.daily_trend": "Daily Trend",
        "player.player_goals": "Player Goals",
        "player.no_roster": "No roster.csv loaded yet.",
        "common.no_pitches": "No pitches.csv loaded yet. Go to Home and load CSVs.",
        "common.no_goals_player": "No goals defined for this player yet.",
        "common.no_plans": "No plans.csv loaded yet.",
        "common.no_goals": "No goals.csv loaded yet.",
        "metric.swing": "Swing%",
        "metric.miss": "Miss%",
        "metric.swstr": "SwStr%",
        "metric.zone": "Zone%",
        "metric.pitches": "Pitches",
        "common.leader": "Leader",
        "lang.label": "Language",
        "lang.en": "English",
        "lang.es": "Español"
    },
    "es": {
        "app.title": "Tablero DSL de Pitcheo",
        "home.data_source": "Fuente de datos (solo CSV)",
        "home.no_db": "Esta app nunca usa base de datos. Señala una carpeta con CSVs o súbelos aquí.",
        "home.schemas": "Esquemas esperados de CSV",
        "home.mode": "Elige el modo de entrada:",
        "home.mode.folder": "Ruta de carpeta",
        "home.mode.upload": "Carga manual",
        "home.folder.label": "Ruta (absoluta o relativa) con los CSV requeridos",
        "home.folder.load": "Cargar desde carpeta",
        "home.upload.tip": "Sube los CSV requeridos. Puedes subirlos uno por uno en cualquier orden.",
        "home.upload.use": "Usar archivos cargados",
        "home.loaded": "CSV cargados desde",
        "home.success.switch": "Cambia de página para explorar.",
        "home.quick_peek": "Vistazo rápido",
        "home.navigate_tip": "Usa la barra lateral: Rankings, Planes, o Páginas de Jugador.",
        "leaderboards.title": "Rankings",
        "leaderboards.filters": "Filtros",
        "leaderboards.pitch_type": "Tipo de pitcheo",
        "leaderboards.count": "Conteo",
        "leaderboards.batter_hand": "Mano del bateador",
        "leaderboards.date_range": "Rango de fechas",
        "leaderboards.metric": "Métrica",
        "leaderboards.sort_desc": "Orden descendente",
        "leaderboards.tip": "Tip: Usa la barra lateral para filtrar por tipo, conteo, mano y fecha.",
        "plan.title": "Gestión de Planes",
        "plan.edit_tip": "Edita en la tabla y exporta a CSV. Sin base de datos.",
        "plan.tab.goals": "Metas",
        "plan.tab.plans": "Planes",
        "plan.save_goals": "Guardar Metas a CSV",
        "plan.save_plans": "Guardar Planes a CSV",
        "player.title": "Páginas de Jugador",
        "player.select": "Elige Jugador",
        "player.daily_trend": "Tendencia diaria",
        "player.player_goals": "Metas del jugador",
        "player.no_roster": "Aún no hay roster.csv cargado.",
        "common.no_pitches": "Aún no hay pitches.csv. Ve a Inicio y carga CSVs.",
        "common.no_goals_player": "Este jugador no tiene metas definidas.",
        "common.no_plans": "Aún no hay plans.csv cargado.",
        "common.no_goals": "Aún no hay goals.csv cargado.",
        "metric.swing": "Swing%",
        "metric.miss": "Miss%",
        "metric.swstr": "SwStr%",
        "metric.zone": "Zona%",
        "metric.pitches": "Lanzamientos",
        "common.leader": "Líder",
        "lang.label": "Idioma",
        "lang.en": "English",
        "lang.es": "Español"
    }
}

def get_lang():
    return st.session_state.get("lang", "en")

def t(key: str) -> str:
    lang = get_lang()
    return DICT.get(lang, DICT["en"]).get(key, key)

def language_selector():
    # Put a small selector in the sidebar for consistency
    with st.sidebar:
        current_lang = st.session_state.get("lang", "en")
        lang_options = {"English": "en", "Español": "es"}
        
        # Find current display name
        current_display = [k for k, v in lang_options.items() if v == current_lang][0]
        
        choice = st.selectbox(
            "Language / Idioma",
            options=list(lang_options.keys()),
            index=list(lang_options.keys()).index(current_display)
        )
        st.session_state["lang"] = lang_options[choice]
