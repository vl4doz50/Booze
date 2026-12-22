import math
import os
import streamlit as st
from fpdf import FPDF

# ==========================================
# 1. НАСТРОЙКИ И КАТЕГОРИИ (РЕДАКТИРУЙТЕ ЗДЕСЬ)
# ==========================================

NORMS = {
    "meat_man": 0.50,
    "meat_woman": 0.40,
    "meat_child": 0.15,
    "extra_tableware": 3,
}

MEAT_OPTIONS = [
    {"name": "Свинина (шашлык)", "unit": "кг", "pack_weight": None},
    {"name": "Курица (крылья / голень / филе)", "unit": "кг", "pack_weight": None},
    {"name": "Чивапчичи (4–5 шт. в уп.)", "unit": "уп.", "pack_weight": 0.4},
    {"name": "Купаты (4–5 шт. в уп.)", "unit": "уп.", "pack_weight": 0.5},
    {"name": "Сосиски для гриля (8–10 шт. в уп.)", "unit": "уп.", "pack_weight": 0.5},
]

CATEGORIES = {
    "Гарниры и хлеб": [
        {"name": "Картофель (для запекания в углях / на решётке)", "unit": "кг", "step": 0.5},
        {"name": "Хлеб чёрный / батон", "unit": "шт.", "step": 1.0},
    ],
    "Овощи и соленья": [
        {"name": "Огурцы свежие", "unit": "кг", "step": 0.5},
        {"name": "Помидоры свежие", "unit": "кг", "step": 0.5},
        {"name": "Лук репчатый / красный", "unit": "кг", "step": 0.5},
        {"name": "Лук зелёный", "unit": "пуч.", "step": 1.0},
        {"name": "Корнишоны маринованные", "unit": "бан.", "step": 1.0},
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
            "name": "Чипсы",
            "unit": "пач.",
            "step": 1.0,
            "flavors": ["Сметана и лук", "Сыр", "Бекон", "Краб", "Паприка", "Соль"],
        },
        {
            "name": "Сухарики",
            "unit": "пач.",
            "step": 1.0,
            "flavors": ["Холодец с хреном", "Сыр", "Бекон", "Чеснок", "Томат и зелень"],
        },
        {"name": "Сырная нарезка / сыр косичка", "unit": "уп.", "step": 1.0},
        {"name": "Мясная нарезка (колбаса, карбонад)", "unit": "уп.", "step": 1.0},
        {"name": "Арахис / фисташки", "unit": "пач.", "step": 1.0},
    ],
    "Напитки (без алкоголя)": [
        {
            "name": "Сок (пакет 2 л)",
            "unit": "пак.",
            "step": 1.0,
            "flavors": ["Яблоко", "Апельсин", "Мультифрукт", "Вишня", "Томат", "Персик"],
        },
        {"name": "Вода питьевая без газа (1,5–2 л)", "unit": "бут.", "step": 1.0},
    ],
    "Хозтовары и мангал": [
        {"name": "Решётка-гриль", "unit": "шт.", "step": 1.0},
        {"name": "Фольга для запекания картошки", "unit": "рул.", "step": 1.0},
        {"name": "Салфетки обычные", "unit": "пач.", "step": 1.0},
        {"name": "Салфетки влажные", "unit": "уп.", "step": 1.0},
        {"name": "Уголь (мешок 3 кг)", "unit": "меш.", "step": 1.0},
        {"name": "Розжиг", "unit": "бут.", "step": 1.0},
        {"name": "Мешки для мусора", "unit": "рул.", "step": 1.0},
    ],
}

# ==========================================
# 2. ФУНКЦИИ РАСЧЁТА И ГЕНЕРАЦИИ PDF
# ==========================================

def calculate_lavash(total_people):
    if total_people < 4:
        return 1
    elif 4 <= total_people <= 6:
        return 2
    return 3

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

# CSS: закрепляем панель вкладок в самом низу экрана телефона
st.markdown(
    """
    <style>
    /* Отступ снизу у контента, чтобы высокая панель вкладок не перекрывала текст */
    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 8.5rem !important;
    }

    /* Пробуем скрыть системную панель и плавающую кнопку в правом нижнем углу */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    div[data-testid="stStatusWidget"],
    div[class*="viewerBadge"] {
        display: none !important;
    }

    /* Закреплённая нижняя панель вкладок — высокая и с запасом под системный низ экрана */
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

    /* Каждая вкладка — крупная кнопка */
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

    /* Полностью прячем круглую точку радиокнопки */
    div[data-testid="stRadio"] > div[role="radiogroup"] > label > div:first-child {
        display: none !important;
        width: 0 !important;
        height: 0 !important;
    }

    /* Крупный текст и иконки внутри вкладок */
    div[data-testid="stRadio"] > div[role="radiogroup"] > label p {
        font-size: 16px !important;
        font-weight: 700 !important;
        line-height: 1.2 !important;
        margin: 0 !important;
        white-space: nowrap;
    }

    /* Активная выбранная вкладка */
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

# Инициализация состояния, чтобы данные не сбрасывались при переключении вкладок
if "men" not in st.session_state:
    st.session_state["men"] = 3
if "women" not in st.session_state:
    st.session_state["women"] = 2
if "children" not in st.session_state:
    st.session_state["children"] = 0
if "chosen_meats" not in st.session_state:
    st.session_state["chosen_meats"] = [MEAT_OPTIONS[0]["name"]]
if "whiskey" not in st.session_state:
    st.session_state["whiskey"] = 0
if "cola" not in st.session_state:
    st.session_state["cola"] = 1
if "beer" not in st.session_state:
    st.session_state["beer"] = 0

st.title("🔥 Пьянка")

# Нижняя панель навигации
active_tab = st.radio(
    "Навигация",
    options=["🧮 Калькулятор", "🧾 Чек", "🛒 В магазине"],
    horizontal=True,
    label_visibility="collapsed",
)
# --- СОБИРАЕМ ДАННЫЕ ИЗ SESSION_STATE ДЛЯ ВСЕХ ВКЛАДОК ---
men = st.session_state["men"]
women = st.session_state["women"]
children = st.session_state["children"]
total_people = men + women + children

total_meat_kg = round(
    men * NORMS["meat_man"]
    + women * NORMS["meat_woman"]
    + children * NORMS["meat_child"],
    1,
)
lavash_packs = calculate_lavash(total_people) if total_people > 0 else 0
tableware_sets = total_people + NORMS["extra_tableware"] if total_people > 0 else 0

# ==========================================
# ВКЛАДКА 1: КАЛЬКУЛЯТОР
# ==========================================
if active_tab == "🧮 Калькулятор":
    with st.container(border=True):
        st.subheader("1. Компания")
        c1, c2, c3 = st.columns(3)
        c1.number_input("Мужчин", min_value=0, step=1, key="men")
        c2.number_input("Женщин", min_value=0, step=1, key="women")
        c3.number_input("Детей", min_value=0, step=1, key="children")

    with st.container(border=True):
        st.subheader(f"2. Мясо и гриль ({total_meat_kg} кг)")
        meat_names = [m["name"] for m in MEAT_OPTIONS]
        st.multiselect(
            "Что будем жарить?",
            options=meat_names,
            key="chosen_meats",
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

    with st.container(border=True):
        st.subheader("3. Алкоголь и кола")
        a1, a2, a3 = st.columns(3)
        a1.number_input("Виски (бут.)", min_value=0, step=1, key="whiskey")
        if st.session_state["whiskey"] > 0:
            st.session_state["cola"] = math.ceil((st.session_state["whiskey"] / 3) * 4)
            a2.number_input("Кола 2 л (3:4)", min_value=0, step=1, key="cola")
        else:
            a2.number_input("Кола 2 л (бут.)", min_value=0, step=1, key="cola")
        a3.number_input("Пиво 0,5 л", min_value=0, step=1, key="beer")

    st.subheader("4. Гарниры, закуски и хозтовары")
    for cat_name, items in CATEGORIES.items():
        with st.expander(cat_name, expanded=(cat_name == "Гарниры и хлеб")):
            if cat_name == "Гарниры и хлеб" and total_people > 0:
                st.info(f"Лаваш (авторасчёт): **{lavash_packs} уп.**")
            if cat_name == "Хозтовары и мангал" and total_people > 0:
                st.info(
                    f"Одноразовая посуда: **{tableware_sets} компл.** "
                    f"({total_people} чел. + {NORMS['extra_tableware']} под еду)"
                )

            for item in items:
                step = item.get("step", 1.0)
                is_int = float(step).is_integer()

                if "flavors" in item:
                    fl_key = f"fl_{cat_name}_{item['name']}"
                    chosen_flavors = st.multiselect(
                        f"{item['name']} ({item['unit']}) — вкусы:",
                        options=item["flavors"],
                        key=fl_key,
                    )
                    for fl in chosen_flavors:
                        q_key = f"qty_{cat_name}_{item['name']}_{fl}"
                        if q_key not in st.session_state:
                            st.session_state[q_key] = 1 if is_int else 1.0
                        st.number_input(
                            f"↳ {item['name']} [{fl}] ({item['unit']})",
                            min_value=0 if is_int else 0.0,
                            step=int(step) if is_int else step,
                            key=q_key,
                        )
                else:
                    q_key = f"qty_{cat_name}_{item['name']}"
                    if q_key not in st.session_state:
                        st.session_state[q_key] = 0 if is_int else 0.0
                    c_name, c_qty = st.columns([2, 1])
                    c_name.markdown(f"**{item['name']}** ({item['unit']})")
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
        st.warning("Перейдите во вкладку «🧮 Калькулятор» и добавьте хотя бы одного человека.")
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

        # 2. Алкоголь и кола
        drinks_items = []
        w_qty = st.session_state.get("whiskey", 0)
        c_qty = st.session_state.get("cola", 0)
        b_qty = st.session_state.get("beer", 0)
        if w_qty > 0:
            drinks_items.append(f"Виски — {w_qty} бут.")
        if c_qty > 0:
            drinks_items.append(f"Кола (2 л) — {c_qty} бут.")
        if b_qty > 0:
            drinks_items.append(f"Пиво (0,5 л) — {b_qty} бут.")
        if drinks_items:
            sections_for_pdf.append(("АЛКОГОЛЬ И КОЛА", drinks_items))
            preview_lines.append("\nАЛКОГОЛЬ И КОЛА:")
            preview_lines.extend([f"• {x}" for x in drinks_items])

        # 3. Остальные категории
        for cat_name, items in CATEGORIES.items():
            cat_results = []
            if cat_name == "Гарниры и хлеб":
                cat_results.append(f"Лаваш (хлебная закуска) — {lavash_packs} уп.")
            if cat_name == "Хозтовары и мангал":
                cat_results.append(
                    f"Одноразовая посуда — {tableware_sets} компл. "
                    f"({total_people} чел. + {NORMS['extra_tableware']} под мясо/картошку)"
                )

            for item in items:
                if "flavors" in item:
                    chosen_flavors = st.session_state.get(f"fl_{cat_name}_{item['name']}", [])
                    for fl in chosen_flavors:
                        qty = st.session_state.get(f"qty_{cat_name}_{item['name']}_{fl}", 0)
                        if qty > 0:
                            cat_results.append(f"{item['name']} [{fl}] — {format_qty(qty)} {item['unit']}")
                else:
                    qty = st.session_state.get(f"qty_{cat_name}_{item['name']}", 0)
                    if qty > 0:
                        cat_results.append(f"{item['name']} — {format_qty(qty)} {item['unit']}")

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
        # ВКЛАДКА 3: В МАГАЗИНЕ (ГАЛОЧКИ ПОКУПОК)
        # ==========================================
        elif active_tab == "🛒 В магазине":
            st.subheader("Отмечайте купленное")
            for section_title, items in sections_for_pdf:
                st.markdown(f"**{section_title}**")
                for idx, item in enumerate(items):
                    st.checkbox(item, key=f"shop_chk_{section_title}_{idx}")
