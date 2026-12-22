import math
import os
import streamlit as st
from fpdf import FPDF

# ==========================================
# 1. НАСТРОЙКИ И СПИСОК ПОЗИЦИЙ (РЕДАКТИРУЙТЕ ЗДЕСЬ)
# ==========================================

NORMS = {
    "meat_per_person": 0.5,  # Норма мяса на 1 человека (кг)
    "extra_tableware": 3,    # Запасные комплекты посуды под мясо/картошку
}

MEAT_OPTIONS = [
    {"name": "Свинина (шашлык)", "unit": "кг", "pack_weight": None},
    {"name": "Курица (крылья / голень / филе)", "unit": "кг", "pack_weight": None},
    {"name": "Чивапчичи (4–5 шт. в уп.)", "unit": "уп.", "pack_weight": 0.4},
    {"name": "Купаты (4–5 шт. в уп.)", "unit": "уп.", "pack_weight": 0.5},
    {"name": "Сосиски для гриля (8–10 шт. в уп.)", "unit": "уп.", "pack_weight": 0.5},
]

# Чтобы добавить новую позицию — просто допишите строчку в нужную категорию!
CATEGORIES = {
    "Алкоголь": [
        {"name": "Виски", "unit": "бут.", "step": 1.0},
        {"name": "Пиво (0,5 л)", "unit": "бут.", "step": 1.0},
        {"name": "Ром", "unit": "бут.", "step": 1.0},
        {"name": "Водка", "unit": "бут.", "step": 1.0},
        {"name": "Вино", "unit": "бут.", "step": 1.0},
        {"name": "Шампанское", "unit": "бут.", "step": 1.0},
        {"name": "Текила", "unit": "бут.", "step": 1.0},
        {"name": "Ягер", "unit": "бут.", "step": 1.0},
    ],
    "Б/А Напитки": [
        {"name": "Кола (2 л)", "unit": "бут.", "step": 1.0},
        {"name": "Фанта (2 л)", "unit": "бут.", "step": 1.0},
        {"name": "Спрайт (2 л)", "unit": "бут.", "step": 1.0},
        {
            "name": "Сочок",
            "unit": "л",
            "step": 1.0,
            "flavors": ["Яблоко", "Апельсин", "Мультифрукт", "Вишня", "Томат", "Персик"],
        },
        {"name": "Вода питьевая без газа", "unit": "л", "step": 0.5},
    ],
    "Гарнир": [
        {"name": "Лаваш", "unit": "уп.", "step": 1.0},
        {"name": "Картофель", "unit": "кг", "step": 0.5},
        {"name": "Хлеб", "unit": "шт.", "step": 1.0},
    ],
    "Овощи и соленья": [
        {"name": "Огурцы свежие", "unit": "кг", "step": 0.5},
        {"name": "Помидоры свежие", "unit": "кг", "step": 0.5},
        {"name": "Лук зелёный", "unit": "пуч.", "step": 1.0},
        {"name": "Соленья", "unit": "бан.", "step": 1.0},
    ],
    "Соусы": [
        {"name": "Кетчуп", "unit": "уп.", "step": 1.0},
        {"name": "Горчичный", "unit": "уп.", "step": 1.0},
        {"name": "Сырный", "unit": "уп.", "step": 1.0},
        {"name": "Барбекю", "unit": "уп.", "step": 1.0},
        {"name": "Кисло-сладкий", "unit": "уп.", "step": 1.0},
    ],
    "Закуски": [
        {
            "name": "Чипсики",
            "unit": "пач.",
            "step": 1.0,
            "flavors": ["Сметана и лук", "Краб", "Паприка", "Соль с перцем"],
        },
        {
            "name": "Греночки / сухарики",
            "unit": "пач.",
            "step": 1.0,
            "flavors": ["Холодец с хреном", "Тайский перец", "Чеснок", "Томат и зелень"],
        },
        {"name": "Семечки", "unit": "уп.", "step": 1.0},
        {"name": "Сушёная рыбка", "unit": "уп.", "step": 1.0},
        {"name": "Арахис / фисташки", "unit": "пач.", "step": 1.0},
    ],
    "Дополнения": [
        {"name": "Фольга", "unit": "рул.", "step": 1.0},
        {"name": "Салфетки обычные", "unit": "пач.", "step": 1.0},
        {"name": "Салфетки влажные", "unit": "уп.", "step": 1.0},
        {"name": "Уголь (мешок 3 кг)", "unit": "меш.", "step": 1.0},
        {"name": "Розжиг", "unit": "бут.", "step": 1.0},
    ],
}

# ==========================================
# 2. ФУНКЦИИ РАСЧЁТА И ГЕНЕРАЦИИ PDF
# ==========================================

def format_qty(val):
    return int(val) if float(val).is_integer() else round(val, 2)

def generate_pdf(sections_data, total_people):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_fill_color(255, 255, 255)
    pdf.set_text_color(0, 0, 0)

    local_font = os.path.join(os.path.dirname(__file__), "arial.ttf")
    win_font = r"C:\Windows\Fonts\arial.ttf"
    font_path = local_font if os.path.exists(local_font) else win_font

    if os.path.exists(font_path):
        pdf.add_font("CustomArial", "", font_path)
        pdf.add_font("CustomArial", "B", font_path)
        font_family = "CustomArial"
    else:
        font_family = "Helvetica"

    pdf.set_font(font_family, "B", 18)
    pdf.cell(0, 12, f"Пьянка — список покупок ({total_people} чел.)", new_x="LMARGIN", new_y="NEXT")
    pdf.set_draw_color(0, 0, 0)
    pdf.set_line_width(0.5)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(5)

    for section_title, items in sections_data:
        pdf.set_font(font_family, "B", 12)
        pdf.cell(0, 8, section_title, new_x="LMARGIN", new_y="NEXT")
        pdf.set_font(font_family, "", 11)
        for item in items:
            pdf.cell(0, 7, f"[  ]  {item}", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(3)

    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(3)
    pdf.set_font(font_family, "", 9)
    pdf.cell(0, 6, "Сформировано в калькуляторе «Пьянка»", new_x="LMARGIN", new_y="NEXT", align="R")

    return bytes(pdf.output())

# ==========================================
# 3. МОБИЛЬНЫЙ ИНТЕРФЕЙС С ВКЛАДКАМИ ВНИЗУ
# ==========================================

st.set_page_config(page_title="Пьянка", page_icon="🔥", layout="centered")

st.markdown(
    """
    <style>
    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 8.5rem !important;
    }
    h3 {
        font-size: 20px !important;
    }
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    div[data-testid="stStatusWidget"],
    div[class*="viewerBadge"] {
        display: none !important;
    }
    div[data-testid="stRadio"] > div[role="radiogroup"] {
        position: fixed;
        bottom: 0;
        left: 0;
        right: 0;
        z-index: 99999;
        background-color: #16181d;
        border-top: 1px solid rgba(255, 255, 255, 0.15);
        display: flex;
        justify-content: space-between;
        align-items: stretch;
        padding: 12px 12px 56px 12px !important;
        gap: 8px;
        box-shadow: 0 -4px 16px rgba(0, 0, 0, 0.4);
    }
    div[data-testid="stRadio"] > div[role="radiogroup"] > label {
        flex: 1;
        min-height: 54px;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        text-align: center !important;
        background-color: rgba(255, 255, 255, 0.08);
        border-radius: 14px;
        padding: 10px 4px !important;
        margin: 0 !important;
        cursor: pointer;
        transition: all 0.15s ease;
    }
    div[data-testid="stRadio"] > div[role="radiogroup"] > label > div:first-child {
        display: none !important;
        width: 0 !important;
        height: 0 !important;
    }
    div[data-testid="stRadio"] > div[role="radiogroup"] > label p {
        font-size: 16px !important;
        font-weight: 700 !important;
        line-height: 1.2 !important;
        margin: 0 !important;
        white-space: nowrap;
    }
    div[data-testid="stRadio"] > div[role="radiogroup"] > label:has(input:checked) {
        background-color: #ff4b4b !important;
        color: #ffffff !important;
    }
    div[data-testid="stRadio"] > div[role="radiogroup"] > label:has(input:checked) p {
        color: #ffffff !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

if "total_people" not in st.session_state:
    st.session_state["total_people"] = 5
if "chosen_meats" not in st.session_state:
    st.session_state["chosen_meats"] = [MEAT_OPTIONS[0]["name"]]
if "last_whiskey" not in st.session_state:
    st.session_state["last_whiskey"] = 0

st.markdown(
    "<h1 style='text-align: center; margin-bottom: 0.5rem;'>🔥 Пьянка 🔥</h1>",
    unsafe_allow_html=True,
)

active_tab = st.radio(
    "Навигация",
    options=["🧮 Калькулятор", "🧾 Чек", "🛒 Покупки"],
    horizontal=True,
    label_visibility="collapsed",
)
total_people = st.session_state["total_people"]
total_meat_kg = round(total_people * NORMS["meat_per_person"], 1)
tableware_sets = total_people + NORMS["extra_tableware"] if total_people > 0 else 0

# Автопересчёт колы в «Б/А Напитки» при изменении количества виски (пропорция 3:4)
ba_sel_key = "sel_Б/А Напитки"
whiskey_key = "qty_Алкоголь_Виски"
cola_key = "qty_Б/А Напитки_Кола (2 л)"

if ba_sel_key not in st.session_state:
    st.session_state[ba_sel_key] = []
if whiskey_key not in st.session_state:
    st.session_state[whiskey_key] = 0
if cola_key not in st.session_state:
    st.session_state[cola_key] = 0

w_current = st.session_state[whiskey_key] if "Виски" in st.session_state.get("sel_Алкоголь", []) else 0
if w_current != st.session_state["last_whiskey"]:
    st.session_state["last_whiskey"] = w_current
    if w_current > 0:
        if "Кола (2 л)" not in st.session_state[ba_sel_key]:
            st.session_state[ba_sel_key] = st.session_state[ba_sel_key] + ["Кола (2 л)"]
        st.session_state[cola_key] = math.ceil((w_current / 3) * 4)
    else:
        st.session_state[cola_key] = 0

# ==========================================
# ВКЛАДКА 1: КАЛЬКУЛЯТОР
# ==========================================
if active_tab == "🧮 Калькулятор":
    with st.container(border=True):
        st.subheader("Сколько человек будет?")
        st.number_input(
            "Количество гостей",
            min_value=0,
            step=1,
            key="total_people",
            label_visibility="collapsed",
        )
        if total_people > 0:
            st.caption(
                f"📊 Сводка на **{total_people} чел.**: "
                f"мяса — **{total_meat_kg} кг**, "
                f"одноразовой посуды — **{tableware_sets} компл.**"
            )

    st.subheader("Список")

    # 1. Мясо и гриль внутри общего списка
    with st.expander("Мясо и гриль", expanded=True):
        meat_names = [m["name"] for m in MEAT_OPTIONS]
        st.multiselect(
            "Что будем жарить?",
            options=meat_names,
            key="chosen_meats",
            placeholder="Выберите мясо или колбаски...",
        )

        chosen_meats = st.session_state["chosen_meats"]
        if len(chosen_meats) > 1:
            st.caption("Сколько человек едят каждый вид:")
            for m_name in chosen_meats:
                vote_key = f"vote_{m_name}"
                if vote_key not in st.session_state:
                    st.session_state[vote_key] = max(1, total_people // 2)
                st.slider(
                    f"Едят «{m_name}»",
                    min_value=1,
                    max_value=max(1, total_people),
                    key=vote_key,
                )

    # 2. Остальные категории с выпадающим выбором позиций
    for cat_name, items in CATEGORIES.items():
        with st.expander(cat_name, expanded=False):
            if cat_name == "Дополнения" and total_people > 0:
                st.info(
                    f"Одноразовая посуда: **{tableware_sets} компл.** "
                    f"({total_people} чел. + {NORMS['extra_tableware']} под еду)"
                )

            item_map = {item["name"]: item for item in items}
            sel_key = f"sel_{cat_name}"
            if sel_key not in st.session_state:
                st.session_state[sel_key] = []

            chosen_names = st.multiselect(
                f"Выберите позиции ({cat_name.lower()}):",
                options=list(item_map.keys()),
                key=sel_key,
                placeholder="Нажмите, чтобы выбрать...",
                label_visibility="collapsed",
            )

            if cat_name == "Б/А Напитки" and w_current > 0:
                st.caption("💡 Кола добавлена и рассчитана под виски (3:4).")

            for name in chosen_names:
                item = item_map[name]
                step = item.get("step", 1.0)
                is_int = float(step).is_integer()

                if "flavors" in item:
                    fl_key = f"fl_{cat_name}_{name}"
                    chosen_flavors = st.multiselect(
                        f"{name} ({item['unit']}) — выберите вкусы:",
                        options=item["flavors"],
                        key=fl_key,
                        placeholder="Выберите вкусы...",
                    )
                    for fl in chosen_flavors:
                        q_key = f"qty_{cat_name}_{name}_{fl}"
                        if q_key not in st.session_state:
                            st.session_state[q_key] = 1 if is_int else 1.0
                        c_name, c_qty = st.columns([2, 1])
                        c_name.markdown(f"↳ **{name}** [{fl}] ({item['unit']})")
                        c_qty.number_input(
                            "Кол-во",
                            min_value=0 if is_int else 0.0,
                            step=int(step) if is_int else step,
                            label_visibility="collapsed",
                            key=q_key,
                        )
                else:
                    q_key = f"qty_{cat_name}_{name}"
                    if q_key not in st.session_state or st.session_state[q_key] == 0:
                        st.session_state[q_key] = 1 if is_int else 1.0
                    c_name, c_qty = st.columns([2, 1])
                    c_name.markdown(f"**{name}** ({item['unit']})")
                    c_qty.number_input(
                        "Кол-во",
                        min_value=0 if is_int else 0.0,
                        step=int(step) if is_int else step,
                        label_visibility="collapsed",
                        key=q_key,
                    )

# ==========================================
# СБОРКА ИТОГОВОГО СПИСКА ДЛЯ ВКЛАДОК 2 И 3
# ==========================================
else:
    if total_people == 0:
        st.warning("Перейдите во вкладку «🧮 Калькулятор» и укажите количество человек.")
    else:
        sections_for_pdf = []
        preview_lines = [f"ПЬЯНКА — СПИСОК ПОКУПОК ({total_people} чел.)\n"]

        # 1. Мясо
        chosen_meats = st.session_state.get("chosen_meats", [])
        meat_votes = {}
        for m_name in chosen_meats:
            meat_votes[m_name] = st.session_state.get(f"vote_{m_name}", max(1, total_people))
        total_votes = sum(meat_votes.values()) if meat_votes else 1

        meat_items = []
        for m in MEAT_OPTIONS:
            if m["name"] in chosen_meats:
                share = meat_votes[m["name"]] / total_votes
                weight = total_meat_kg * share
                if m["pack_weight"] is None:
                    meat_items.append(f"{m['name']} — {round(weight, 1)} {m['unit']}")
                else:
                    packs = max(1, math.ceil(weight / m["pack_weight"]))
                    meat_items.append(f"{m['name']} — {packs} {m['unit']} (~{round(weight, 1)} кг)")
        if meat_items:
            sections_for_pdf.append(("МЯСО И ГРИЛЬ", meat_items))
            preview_lines.append("МЯСО И ГРИЛЬ:")
            preview_lines.extend([f"• {x}" for x in meat_items])

        # 2. Все выбранные позиции из категорий
        for cat_name, items in CATEGORIES.items():
            cat_results = []
            if cat_name == "Дополнения":
                cat_results.append(
                    f"Одноразовая посуда — {tableware_sets} компл. "
                    f"({total_people} чел. + {NORMS['extra_tableware']} под мясо/картошку)"
                )

            chosen_names = st.session_state.get(f"sel_{cat_name}", [])
            item_map = {item["name"]: item for item in items}

            for name in chosen_names:
                item = item_map[name]
                if "flavors" in item:
                    chosen_flavors = st.session_state.get(f"fl_{cat_name}_{name}", [])
                    for fl in chosen_flavors:
                        qty = st.session_state.get(f"qty_{cat_name}_{name}_{fl}", 0)
                        if qty > 0:
                            cat_results.append(f"{name} [{fl}] — {format_qty(qty)} {item['unit']}")
                else:
                    qty = st.session_state.get(f"qty_{cat_name}_{name}", 0)
                    if qty > 0:
                        cat_results.append(f"{name} — {format_qty(qty)} {item['unit']}")

            if cat_results:
                sections_for_pdf.append((cat_name.upper(), cat_results))
                preview_lines.append(f"\n{cat_name.upper()}:")
                preview_lines.extend([f"• {x}" for x in cat_results])

        # ==========================================
        # ВКЛАДКА 2: ЧЕК (ТЕКСТ + PDF)
        # ==========================================
        if active_tab == "🧾 Чек":
            st.subheader(f"Итоговый чек ({total_people} чел.)")
            st.code("\n".join(preview_lines), language=None)

            pdf_bytes = generate_pdf(sections_for_pdf, total_people)
            st.download_button(
                label="📄 Скачать аккуратный чек (PDF)",
                data=pdf_bytes,
                file_name="pyanka_list.pdf",
                mime="application/pdf",
                use_container_width=True,
            )

        # ==========================================
        # ВКЛАДКА 3: ПОКУПКИ (ГАЛОЧКИ В МАГАЗИНЕ)
        # ==========================================
        elif active_tab == "🛒 Покупки":
            st.subheader("Отмечайте купленное")
            for section_title, items in sections_for_pdf:
                st.markdown(f"**{section_title}**")
                for idx, item in enumerate(items):
                    st.checkbox(item, key=f"shop_chk_{section_title}_{idx}")
