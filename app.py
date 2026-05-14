import streamlit as st
from supabase import create_client
import uuid
import json
from datetime import datetime

# ── Config ──────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Not on my bingo",
    page_icon="🎱",
    layout="wide",
    initial_sidebar_state="collapsed",
)

SUPABASE_URL = st.secrets["SUPABASE_URL"]
SUPABASE_KEY = st.secrets["SUPABASE_KEY"]

@st.cache_resource
def get_supabase():
    return create_client(SUPABASE_URL, SUPABASE_KEY)

supabase = get_supabase()

# ── Dark mode state ──────────────────────────────────────────────────────────
if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = False

def get_css(dark):
    if dark:
        return """
        :root {
            --bg: #0F0F0F;
            --black: #F0EBE0;
            --red: #E63946;
            --gold: #F4A261;
            --muted: #888888;
            --card-bg: #1A1A1A;
            --border: #2A2A2A;
            --input-bg: #1A1A1A;
            --fixed-bg: #222222;
            --tag-bg: #222222;
            --text: #F0EBE0;
        }
        html, body, [data-testid="stAppViewContainer"] { background-color: #0F0F0F !important; }
        .bingo-cell { color: #F0EBE0 !important; background: #1A1A1A !important; }
        .player-card { background: #1A1A1A !important; }
        .stTextInput > div > div > input,
        .stTextArea > div > div > textarea,
        .stNumberInput > div > div > input {
            background: #1A1A1A !important;
            color: #F0EBE0 !important;
            border-color: #2A2A2A !important;
        }
        /* All text elements in dark mode */
        p, span, div, label, .stMarkdown p, .stCaption,
        [data-testid="stMarkdownContainer"] p,
        [data-testid="stMarkdownContainer"] span,
        .stTextInput label, .stNumberInput label, .stCheckbox label,
        [data-baseweb="checkbox"] span { color: #F0EBE0 !important; }
        h1, h2, h3, h4 { color: #F0EBE0 !important; }
        [data-testid="stMetricLabel"] > div, [data-testid="stMetricValue"] > div { color: #F0EBE0 !important; }
        """
    else:
        return """
        :root {
            --bg: #F5F0E8;
            --black: #0A0A0A;
            --red: #E63946;
            --gold: #F4A261;
            --muted: #555555;
            --card-bg: #FFFFFF;
            --border: #C8C3BB;
            --input-bg: #FFFFFF;
            --fixed-bg: #EDE9E2;
            --tag-bg: #E8E4DC;
            --text: #0A0A0A;
        }
        html, body, [data-testid="stAppViewContainer"] { background-color: #F5F0E8 !important; }
        .bingo-cell { color: #0A0A0A !important; background: white !important; }
        .player-card { background: white !important; }
        .stTextInput > div > div > input,
        .stTextArea > div > div > textarea,
        .stNumberInput > div > div > input {
            background: white !important;
            color: #0A0A0A !important;
            border-color: #C8C3BB !important;
        }
        /* All text elements in light mode — force dark so they show on cream */
        p, span, div, label, .stMarkdown p, .stCaption,
        [data-testid="stMarkdownContainer"] p,
        [data-testid="stMarkdownContainer"] span,
        .stTextInput label, .stNumberInput label, .stCheckbox label,
        [data-baseweb="checkbox"] span { color: #0A0A0A !important; }
        h1, h2, h3, h4 { color: #0A0A0A !important; }
        [data-testid="stMetricLabel"] > div, [data-testid="stMetricValue"] > div { color: #0A0A0A !important; }
        """

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Bebas+Neue&family=DM+Sans:wght@300;400;500;600&family=Space+Mono:wght@400;700&display=swap');

{get_css(st.session_state.dark_mode)}

font-family: 'DM Sans', sans-serif;
[data-testid="stHeader"] {{ background: transparent !important; }}

h1, h2, h3 {{ font-family: 'Bebas Neue', sans-serif; letter-spacing: 0.05em; color: var(--black); }}

.main-title {{
    font-family: 'Bebas Neue', sans-serif;
    font-size: clamp(1.8rem, 6vw, 5rem);
    color: var(--black);
    line-height: 1;
    letter-spacing: 0.02em;
    margin-bottom: 0;
    white-space: nowrap;
}}
.main-subtitle {{
    font-family: 'Space Mono', monospace;
    font-size: 0.75rem;
    color: var(--muted);
    text-transform: uppercase;
    letter-spacing: 0.2em;
    margin-top: 0.5rem;
}}

.theme-card {{
    background: var(--card-bg);
    border: 1.5px solid var(--border);
    border-radius: 12px;
    padding: 1.5rem;
    margin-bottom: 1rem;
    transition: box-shadow 0.2s;
    position: relative;
    overflow: hidden;
}}
.theme-card:hover {{ box-shadow: 4px 4px 0px var(--black); }}
.theme-card::before {{
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 3px;
    background: linear-gradient(90deg, var(--red), var(--gold));
}}
.theme-name {{
    font-family: 'Bebas Neue', sans-serif;
    font-size: 1.8rem;
    color: var(--black);
    margin: 0;
}}
.theme-meta {{
    font-family: 'Space Mono', monospace;
    font-size: 0.65rem;
    color: var(--muted);
    text-transform: uppercase;
    letter-spacing: 0.15em;
}}
.theme-stats {{
    display: flex;
    gap: 1.5rem;
    margin-top: 0.75rem;
}}
.stat-item {{ text-align: center; }}
.stat-num {{
    font-family: 'Bebas Neue', sans-serif;
    font-size: 2rem;
    color: var(--red);
    line-height: 1;
}}
.stat-label {{
    font-family: 'Space Mono', monospace;
    font-size: 0.6rem;
    color: var(--muted);
    text-transform: uppercase;
}}

.bingo-grid {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 6px;
    margin: 1rem 0;
}}
.bingo-cell {{
    aspect-ratio: 1;
    border: 1.5px solid var(--border);
    border-radius: 8px;
    display: flex;
    align-items: center;
    justify-content: center;
    text-align: center;
    padding: 8px;
    font-size: 0.7rem;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.15s;
    line-height: 1.2;
    word-break: break-word;
    hyphens: auto;
}}
.bingo-cell.checked {{
    background: var(--black) !important;
    color: {'#0F0F0F' if st.session_state.dark_mode else 'white'} !important;
    border-color: var(--black);
    position: relative;
}}
.bingo-cell.checked::after {{
    content: '✓';
    position: absolute;
    top: 4px;
    right: 6px;
    font-size: 0.6rem;
    color: var(--gold);
}}
.bingo-cell.center-free {{
    background: linear-gradient(135deg, var(--red), var(--gold)) !important;
    color: white !important;
    border-color: transparent;
    font-family: 'Bebas Neue', sans-serif;
    font-size: 1rem;
    letter-spacing: 0.1em;
}}
.bingo-cell.fixed {{
    background: var(--fixed-bg);
}}

.player-card {{
    border: 1.5px solid var(--border);
    border-radius: 12px;
    padding: 1.25rem;
    margin-bottom: 0.75rem;
}}
.player-name {{
    font-family: 'Bebas Neue', sans-serif;
    font-size: 1.4rem;
    color: var(--black);
    margin: 0 0 0.25rem 0;
}}
.progress-bar-bg {{
    background: var(--border);
    border-radius: 99px;
    height: 6px;
    overflow: hidden;
}}
.progress-bar-fill {{
    height: 100%;
    border-radius: 99px;
    background: linear-gradient(90deg, var(--red), var(--gold));
    transition: width 0.4s ease;
}}

.tag-fixed {{
    display: inline-block;
    background: var(--tag-bg);
    border: 1px solid var(--border);
    border-radius: 99px;
    padding: 2px 8px;
    font-size: 0.65rem;
    font-family: 'Space Mono', monospace;
    color: var(--muted);
    margin-right: 4px;
    margin-bottom: 4px;
}}

.divider {{
    border: none;
    border-top: 1.5px solid var(--border);
    margin: 2rem 0;
}}

.badge-bingo {{
    display: inline-block;
    background: var(--red);
    color: white;
    font-family: 'Bebas Neue', sans-serif;
    font-size: 0.9rem;
    letter-spacing: 0.1em;
    padding: 2px 10px;
    border-radius: 4px;
    margin-left: 8px;
    vertical-align: middle;
}}

/* Theme toggle button */
.toggle-btn-wrapper {{
    position: fixed;
    top: 1rem;
    right: 1rem;
    z-index: 9999;
}}

/* Streamlit overrides */
.stButton > button {{
    font-family: 'Space Mono', monospace;
    font-size: 0.75rem;
    font-weight: 700;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    border-radius: 8px;
    border: 1.5px solid var(--black);
    background: var(--black);
    color: {'#0F0F0F' if st.session_state.dark_mode else 'white'};
    padding: 0.5rem 1.25rem;
    transition: all 0.15s;
}}
.stButton > button:hover {{
    background: var(--red) !important;
    border-color: var(--red) !important;
    color: white !important;
}}
.stTextInput > div > div > input,
.stTextArea > div > div > textarea {{
    border-radius: 8px;
    border: 1.5px solid var(--border);
    font-family: 'DM Sans', sans-serif;
}}
.stTextInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus {{
    border-color: var(--black) !important;
    box-shadow: none !important;
}}
.stNumberInput > div > div > input {{
    border-radius: 8px;
    border: 1.5px solid var(--border);
    font-family: 'DM Sans', sans-serif;
}}
[data-testid="stCheckbox"] {{ margin-bottom: 0.25rem; }}

/* Metric labels */
[data-testid="stMetricLabel"], [data-testid="stMetricValue"] {{
    color: var(--black) !important;
}}
</style>
""", unsafe_allow_html=True)


# ── Database helpers ─────────────────────────────────────────────────────────

def create_theme(name, description, fixed_cells, free_slots, center_is_free, center_text="FREE"):
    theme_id = str(uuid.uuid4())[:8].upper()
    data = {
        "id": theme_id,
        "name": name,
        "description": description,
        "fixed_cells": json.dumps(fixed_cells),
        "free_slots": free_slots,
        "center_is_free": center_is_free,
        "center_text": center_text,
        "created_at": datetime.utcnow().isoformat(),
    }
    supabase.table("themes").insert(data).execute()
    return theme_id


def get_theme(theme_id):
    res = supabase.table("themes").select("*").eq("id", theme_id).execute()
    if res.data:
        t = res.data[0]
        t["fixed_cells"] = json.loads(t["fixed_cells"])
        return t
    return None


def get_all_themes():
    res = supabase.table("themes").select("*").order("created_at", desc=True).execute()
    themes = []
    for t in res.data:
        t["fixed_cells"] = json.loads(t["fixed_cells"])
        themes.append(t)
    return themes


def get_cards_for_theme(theme_id):
    res = supabase.table("cards").select("*").eq("theme_id", theme_id).execute()
    cards = []
    for c in res.data:
        c["cells"] = json.loads(c["cells"])
        c["checked"] = json.loads(c["checked"])
        cards.append(c)
    return cards


def create_card(theme_id, player_name, cells):
    card_id = str(uuid.uuid4())
    checked = [False] * 9
    data = {
        "id": card_id,
        "theme_id": theme_id,
        "player_name": player_name,
        "cells": json.dumps(cells),
        "checked": json.dumps(checked),
        "created_at": datetime.utcnow().isoformat(),
    }
    supabase.table("cards").insert(data).execute()
    return card_id


def update_checked(card_id, checked):
    supabase.table("cards").update({"checked": json.dumps(checked)}).eq("id", card_id).execute()


def get_card(card_id):
    res = supabase.table("cards").select("*").eq("id", card_id).execute()
    if res.data:
        c = res.data[0]
        c["cells"] = json.loads(c["cells"])
        c["checked"] = json.loads(c["checked"])
        return c
    return None


def player_has_card(theme_id, player_name):
    res = supabase.table("cards").select("id").eq("theme_id", theme_id).eq("player_name", player_name).execute()
    if res.data:
        return res.data[0]["id"]
    return None


def has_bingo(checked):
    wins = [
        [0,1,2],[3,4,5],[6,7,8],  # rows
        [0,3,6],[1,4,7],[2,5,8],  # cols
        [0,4,8],[2,4,6],          # diagonals
    ]
    return any(all(checked[i] for i in line) for line in wins)


# ── Build cell layout ─────────────────────────────────────────────────────────
def build_cells_template(theme):
    """Returns a list of 9 cell dicts: {text, type: 'fixed'|'free'|'center'}"""
    fixed = theme["fixed_cells"]
    center_is_free = theme["center_is_free"]
    free_slots = theme["free_slots"]

    # Position 4 is center
    positions = list(range(9))
    center = 4

    cells = [None] * 9

    if center_is_free:
        cells[center] = {"text": theme["center_text"], "type": "center"}
        available = [p for p in positions if p != center]
    else:
        available = positions

    # Place fixed cells first
    for i, text in enumerate(fixed):
        if i < len(available):
            cells[available[i]] = {"text": text, "type": "fixed"}

    # Rest are free
    for p in positions:
        if cells[p] is None:
            cells[p] = {"text": "", "type": "free"}

    return cells


# ── Views ─────────────────────────────────────────────────────────────────────

def render_header():
    # Dark mode toggle — top right
    col_spacer, col_toggle = st.columns([10, 1])
    with col_toggle:
        icon = "☀️" if st.session_state.dark_mode else "🌙"
        if st.button(icon, key="dark_mode_toggle", help="Cambiar modo claro/oscuro"):
            st.session_state.dark_mode = not st.session_state.dark_mode
            st.rerun()

    st.markdown("""
    <div style="padding: 1rem 0 1rem 0;">
        <p class="main-title">NOT ON MY BINGO</p>
    </div>
    """, unsafe_allow_html=True)


def view_home():
    render_header()

    col1, col2 = st.columns([2, 1])
    with col2:
        if st.button("＋ Crear tema", use_container_width=True):
            st.session_state.view = "create_theme"
            st.rerun()

    st.markdown('<hr class="divider">', unsafe_allow_html=True)

    themes = get_all_themes()

    if not themes:
        st.markdown("""
        <div style="text-align:center; padding: 4rem 2rem; color: var(--muted);">
            <p style="font-family:'Bebas Neue',sans-serif; font-size:2rem;">Aún no hay temas</p>
            <p style="font-size:0.9rem;">Crea el primero y comparte el link con tus amigos.</p>
        </div>
        """, unsafe_allow_html=True)
        return

    for theme in themes:
        cards = get_cards_for_theme(theme["id"])
        total_checked = sum(sum(c["checked"]) for c in cards)
        bingo_count = sum(1 for c in cards if has_bingo(c["checked"]))

        with st.container():
            st.markdown(f"""
            <div class="theme-card">
                <p class="theme-meta">Tema · {theme['id']}</p>
                <p class="theme-name">{theme['name']}</p>
                <p style="font-size:0.85rem; color:var(--muted); margin:0.25rem 0 0.75rem 0;">{theme.get('description','')}</p>
                <div class="theme-stats">
                    <div class="stat-item">
                        <div class="stat-num">{len(cards)}</div>
                        <div class="stat-label">Cartones</div>
                    </div>
                    <div class="stat-item">
                        <div class="stat-num">{total_checked}</div>
                        <div class="stat-label">Tachadas</div>
                    </div>
                    <div class="stat-item">
                        <div class="stat-num">{bingo_count}</div>
                        <div class="stat-label">Bingos</div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            if st.button("Entrar →", key=f"enter_{theme['id']}"):
                st.session_state.view = "theme"
                st.session_state.theme_id = theme["id"]
                st.rerun()

        st.markdown("")


def view_create_theme():
    render_header()
    st.markdown("## Crear nuevo tema")
    st.markdown('<hr class="divider">', unsafe_allow_html=True)

    with st.form("create_theme_form"):
        name = st.text_input("Nombre del tema", placeholder="Ej: Bingo del Clásico, Bingo de la Oficina...")
        description = st.text_input("Descripción corta (opcional)", placeholder="Ej: Para el partido del sábado")

        st.markdown("#### Casillas fijas")
        st.caption("Estas casillas aparecerán en TODOS los cartones del tema.")

        n_fixed = st.number_input("¿Cuántas casillas fijas?", min_value=0, max_value=8, value=3, step=1)
        fixed_cells = []
        for i in range(int(n_fixed)):
            cell = st.text_input(f"Casilla fija {i+1}", key=f"fixed_{i}", placeholder=f"Ej: Negreira mentioned")
            fixed_cells.append(cell)

        st.markdown("#### Casilla central")
        center_is_free = st.checkbox("La casilla central es FREE (marcada automáticamente)", value=True)
        center_text = "FREE"
        if center_is_free:
            center_text = st.text_input("Texto de la casilla FREE", value="FREE", max_chars=12)

        free_slots = max(0, 9 - int(n_fixed) - (1 if center_is_free else 0))
        st.info(f"🎲 Cada jugador podrá rellenar **{free_slots}** casilla(s) libre(s)")

        submitted = st.form_submit_button("Crear tema →")

    if submitted:
        if not name.strip():
            st.error("El nombre del tema no puede estar vacío.")
            return
        fixed_clean = [c.strip() for c in fixed_cells if c.strip()]
        theme_id = create_theme(
            name=name.strip(),
            description=description.strip(),
            fixed_cells=fixed_clean,
            free_slots=free_slots,
            center_is_free=center_is_free,
            center_text=center_text.strip() if center_is_free else "",
        )
        st.success(f"✅ Tema creado. ID: **{theme_id}**")
        st.info(f"Comparte este link con tus amigos: `?theme={theme_id}`")
        st.session_state.view = "theme"
        st.session_state.theme_id = theme_id
        st.rerun()

    if st.button("← Volver"):
        st.session_state.view = "home"
        st.rerun()


def view_theme(theme_id):
    theme = get_theme(theme_id)
    if not theme:
        st.error("Tema no encontrado.")
        return

    render_header()

    col_back, col_share = st.columns([1, 3])
    with col_back:
        if st.button("← Todos los temas"):
            st.session_state.view = "home"
            st.session_state.pop("theme_id", None)
            st.rerun()

    st.markdown(f"## {theme['name']}")
    if theme.get("description"):
        st.markdown(f"*{theme['description']}*")

    # Share link info
    base_url = st.query_params.get("_stcore_base_url", "")
    st.code(f"?theme={theme_id}", language=None)
    st.caption("Comparte este código o añade `?theme=" + theme_id + "` al final de la URL")

    st.markdown('<hr class="divider">', unsafe_allow_html=True)

    # Fixed cells preview
    if theme["fixed_cells"]:
        st.markdown("**Casillas fijas de este tema:**")
        tags_html = "".join(f'<span class="tag-fixed">{c}</span>' for c in theme["fixed_cells"])
        st.markdown(tags_html, unsafe_allow_html=True)
        st.markdown("")

    # Join / find card
    st.markdown("### Tu cartón")
    player_name = st.text_input("Tu nombre", placeholder="Escribe tu nombre para entrar o crear tu cartón")

    if player_name.strip():
        pname = player_name.strip()
        existing_id = player_has_card(theme_id, pname)
        if existing_id:
            if st.button("Ver mi cartón →"):
                st.session_state.view = "card"
                st.session_state.card_id = existing_id
                st.rerun()
        else:
            st.info(f"No tienes cartón en este tema todavía.")
            if st.button("Crear mi cartón →"):
                st.session_state.view = "create_card"
                st.session_state.theme_id = theme_id
                st.session_state.player_name = pname
                st.rerun()

    st.markdown('<hr class="divider">', unsafe_allow_html=True)

    # Leaderboard
    cards = get_cards_for_theme(theme_id)
    if cards:
        st.markdown("### Marcador")
        cards_sorted = sorted(cards, key=lambda c: sum(c["checked"]), reverse=True)
        for card in cards_sorted:
            checked_count = sum(card["checked"])
            pct = int(checked_count / 9 * 100)
            bingo = has_bingo(card["checked"])
            bingo_badge = '<span class="badge-bingo">BINGO</span>' if bingo else ""
            st.markdown(f"""
            <div class="player-card">
                <p class="player-name">{card['player_name']} {bingo_badge}</p>
                <p style="font-family:'Space Mono',monospace; font-size:0.7rem; color:var(--muted);">
                    {checked_count}/9 casillas tachadas
                </p>
                <div class="progress-bar-bg">
                    <div class="progress-bar-fill" style="width:{pct}%"></div>
                </div>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.markdown("*Nadie ha creado su cartón todavía. ¡Sé el primero!*")


def view_create_card(theme_id, player_name):
    theme = get_theme(theme_id)
    if not theme:
        st.error("Tema no encontrado.")
        return

    render_header()
    st.markdown(f"## Tu cartón — {theme['name']}")
    st.markdown(f"**Jugador:** {player_name}")
    st.markdown('<hr class="divider">', unsafe_allow_html=True)

    template = build_cells_template(theme)
    free_indices = [i for i, c in enumerate(template) if c["type"] == "free"]

    st.markdown("### Rellena tus casillas libres")
    st.caption(f"Tienes {len(free_indices)} casilla(s) libre(s) para personalizar.")

    free_inputs = {}
    for idx in free_indices:
        free_inputs[idx] = st.text_input(
            f"Casilla libre {free_indices.index(idx)+1}",
            key=f"free_input_{idx}",
            placeholder="Escribe tu predicción..."
        )

    st.markdown("### Vista previa de tu cartón")
    grid_html = '<div class="bingo-grid">'
    for i, cell in enumerate(template):
        if cell["type"] == "center":
            grid_html += f'<div class="bingo-cell center-free">{cell["text"]}</div>'
        elif cell["type"] == "fixed":
            grid_html += f'<div class="bingo-cell fixed">{cell["text"]}</div>'
        else:
            preview_text = free_inputs.get(i, "") or "?"
            grid_html += f'<div class="bingo-cell">{preview_text}</div>'
    grid_html += "</div>"
    st.markdown(grid_html, unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        if st.button("Guardar cartón →", use_container_width=True):
            # Build final cells
            final_cells = []
            for i, cell in enumerate(template):
                if cell["type"] == "free":
                    text = free_inputs.get(i, "").strip() or "?"
                    final_cells.append(text)
                else:
                    final_cells.append(cell["text"])

            # Mark center as checked if FREE
            checked = [False] * 9
            if theme["center_is_free"]:
                checked[4] = True

            card_id = create_card(theme_id, player_name, final_cells)
            update_checked(card_id, checked)
            st.session_state.view = "card"
            st.session_state.card_id = card_id
            st.rerun()
    with col2:
        if st.button("← Volver", use_container_width=True):
            st.session_state.view = "theme"
            st.rerun()


def view_card(card_id):
    card = get_card(card_id)
    if not card:
        st.error("Cartón no encontrado.")
        return

    theme = get_theme(card["theme_id"])
    render_header()

    st.markdown(f"## {card['player_name']}")
    st.markdown(f"*{theme['name']}*")
    st.markdown('<hr class="divider">', unsafe_allow_html=True)

    checked = card["checked"]
    cells = card["cells"]
    center_is_free = theme["center_is_free"]

    checked_count = sum(checked)
    bingo = has_bingo(checked)

    if bingo:
        st.success("🎉 ¡BINGO! ¡Lo conseguiste!")

    col_stat1, col_stat2 = st.columns(2)
    with col_stat1:
        pct = int(checked_count / 9 * 100)
        st.metric("Casillas tachadas", f"{checked_count}/9")
    with col_stat2:
        st.metric("Progreso", f"{pct}%")

    st.markdown("### Tu cartón — toca para tachar")
    st.caption("Pulsa el botón de cada casilla para marcarla o desmarcarla.")

    # Render grid with buttons
    cols = st.columns(3)
    for i in range(9):
        col = cols[i % 3]
        with col:
            cell_text = cells[i]
            is_checked = checked[i]
            is_center = (i == 4 and center_is_free)

            if is_center:
                st.markdown(f"""
                <div class="bingo-cell center-free" style="margin-bottom:6px;">
                    {cell_text}
                </div>
                """, unsafe_allow_html=True)
            else:
                label = f"{'✓ ' if is_checked else ''}{cell_text}"
                btn_style = "background:#0A0A0A; color:white;" if is_checked else ""
                if st.button(label, key=f"cell_{card_id}_{i}", use_container_width=True):
                    checked[i] = not checked[i]
                    update_checked(card_id, checked)
                    st.rerun()

    st.markdown('<hr class="divider">', unsafe_allow_html=True)
    if st.button("← Volver al tema"):
        st.session_state.view = "theme"
        st.session_state.theme_id = card["theme_id"]
        st.rerun()


# ── Router ───────────────────────────────────────────────────────────────────

# Handle URL params
params = st.query_params
if "theme" in params and "view" not in st.session_state:
    st.session_state.view = "theme"
    st.session_state.theme_id = params["theme"]

if "view" not in st.session_state:
    st.session_state.view = "home"

view = st.session_state.view

if view == "home":
    view_home()
elif view == "create_theme":
    view_create_theme()
elif view == "theme":
    view_theme(st.session_state.get("theme_id", ""))
elif view == "create_card":
    view_create_card(
        st.session_state.get("theme_id", ""),
        st.session_state.get("player_name", "")
    )
elif view == "card":
    view_card(st.session_state.get("card_id", ""))
