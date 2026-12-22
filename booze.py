import io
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

    # Ищем шрифт сначала рядом со скриптом (для облака/телефона), затем в Windows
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
# 3. ИНТЕРФЕЙС ПРИЛОЖЕНИЯ (STREAMLIT)
# ==========================================

st.set_page_config(page_title="Пьянка — калькулятор закупок", page_icon="🔥", layout="wide")

st.title("🔥 Пьянка")
st.caption("Калькулятор мяса, гарниров, алкоголя и хозтоваров — собери аккуратный чек в PDF за минуту.")

col_left, col_right = st.columns([1.3, 1], gap="large")
with col_left:
    # --- БЛОК 1: КОМПАНИЯ ---
    with st.container(border=True):
        st.subheader("1. Сколько человек идёт?")
        c1, c2, c3 = st.columns(3)
        men = c1.number_input("Мужчин", min_value=0, value=3, step=1)
        women = c2.number_input("Женщин", min_value=0, value=2, step=1)
        children = c3.number_input("Детей", min_value=0, value=0, step=1)

    total_people = men + women + children
    total_meat_kg = round(
        men * NORMS["meat_man"]
        + women * NORMS["meat_woman"]
        + children * NORMS["meat_child"],
        1,
    )
    lavash_packs = calculate_lavash(total_people) if total_people > 0 else 0
    tableware_sets = total_people + NORMS["extra_tableware"] if total_people > 0 else 0

    # --- БЛОК 2: МЯСО ---
    with st.container(border=True):
        st.subheader(f"2. Мясо и гриль (норма: {total_meat_kg} кг)")
        meat_names = [m["name"] for m in MEAT_OPTIONS]
        chosen_meat_names = st.multiselect(
            "Что будем жарить?",
            options=meat_names,
            default=[meat_names[0]],
        )

        meat_votes = {}
        if len(chosen_meat_names) > 1:
            st.caption("Укажите, сколько человек едят каждый вид (для пропорции):")
            for m_name in chosen_meat_names:
                meat_votes[m_name] = st.slider(
                    f"Едят «{m_name}»",
                    min_value=1,
                    max_value=max(1, total_people),
                    value=max(1, total_people // 2),
                    key=f"vote_{m_name}",
                )
        elif len(chosen_meat_names) == 1:
            meat_votes[chosen_meat_names[0]] = max(1, total_people)

    # --- БЛОК 3: АЛКОГОЛЬ И КОЛА ---
    with st.container(border=True):
        st.subheader("3. Алкоголь и кола")
        a1, a2, a3 = st.columns(3)
        whiskey_bottles = a1.number_input("Виски (бут.)", min_value=0, value=0, step=1)
        if whiskey_bottles > 0:
            auto_cola = math.ceil((whiskey_bottles / 3) * 4)
            cola_bottles = a2.number_input(
                "Кола 2 л (авторасчёт 3:4)",
                min_value=0,
                value=auto_cola,
                step=1,
            )
        else:
            cola_bottles = a2.number_input("Кола 2 л (бут.)", min_value=0, value=1, step=1)
        beer_bottles = a3.number_input("Пиво 0,5 л (бут.)", min_value=0, value=0, step=1)

    # --- БЛОК 4: ОСТАЛЬНЫЕ КАТЕГОРИИ ---
    st.subheader("4. Гарниры, закуски и хозтовары")
    selected_by_category = {}

    for cat_name, items in CATEGORIES.items():
        is_expanded = cat_name in ("Гарниры и хлеб", "Овощи и соленья")
        with st.expander(cat_name, expanded=is_expanded):
            cat_results = []

            if cat_name == "Гарниры и хлеб" and total_people > 0:
                st.info(f"Лаваш (авторасчёт на {total_people} чел.): **{lavash_packs} уп.**")
                cat_results.append(f"Лаваш (хлебная закуска) — {lavash_packs} уп.")

            if cat_name == "Хозтовары и мангал" and total_people > 0:
                st.info(
                    f"Одноразовая посуда: **{tableware_sets} компл.** "
                    f"({total_people} чел. + {NORMS['extra_tableware']} под мясо и картошку)"
                )
                cat_results.append(
                    f"Одноразовая посуда (тарелки, вилки, стаканы) — {tableware_sets} компл. "
                    f"({total_people} чел. + {NORMS['extra_tableware']} под мясо/картошку)"
                )

            for item in items:
                step = item.get("step", 1.0)
                is_int = float(step).is_integer()

                if "flavors" in item:
                    chosen_flavors = st.multiselect(
                        f"{item['name']} ({item['unit']}) — выберите вкусы:",
                        options=item["flavors"],
                        key=f"fl_{cat_name}_{item['name']}",
                    )
                    for fl in chosen_flavors:
                        qty = st.number_input(
                            f"↳ {item['name']} [{fl}] ({item['unit']})",
                            min_value=0 if is_int else 0.0,
                            value=1 if is_int else 1.0,
                            step=int(step) if is_int else step,
                            key=f"qty_{cat_name}_{item['name']}_{fl}",
                        )
                        if qty > 0:
                            cat_results.append(f"{item['name']} [{fl}] — {format_qty(qty)} {item['unit']}")
                else:
                    c_name, c_qty = st.columns([2, 1])
                    c_name.markdown(f"**{item['name']}** ({item['unit']})")
                    qty = c_qty.number_input(
                        "Кол-во",
                        min_value=0 if is_int else 0.0,
                        value=0 if is_int else 0.0,
                        step=int(step) if is_int else step,
                        label_visibility="collapsed",
                        key=f"qty_{cat_name}_{item['name']}",
                    )
                    if qty > 0:
                        cat_results.append(f"{item['name']} — {format_qty(qty)} {item['unit']}")

            if cat_results:
                selected_by_category[cat_name] = cat_results

# --- ПРАВАЯ КОЛОНКА: ГОТОВЫЙ ЧЕК И PDF ---
with col_right:
    with st.container(border=True):
        st.subheader("Итоговый чек: Пьянка")

        if total_people == 0:
            st.warning("Добавьте хотя бы одного человека, чтобы рассчитать список.")
        else:
            sections_for_pdf = []
            preview_lines = [f"ПЬЯНКА — СПИСОК ПОКУПОК ({total_people} чел.)\n"]

            meat_items = []
            total_votes = sum(meat_votes.values()) if meat_votes else 1
            for m in MEAT_OPTIONS:
                if m["name"] in chosen_meat_names:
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

            drinks_items = []
            if whiskey_bottles > 0:
                drinks_items.append(f"Виски — {whiskey_bottles} бут.")
            if cola_bottles > 0:
                drinks_items.append(f"Кола (2 л) — {cola_bottles} бут.")
            if beer_bottles > 0:
                drinks_items.append(f"Пиво (0,5 л) — {beer_bottles} бут.")
            if drinks_items:
                sections_for_pdf.append(("АЛКОГОЛЬ И КОЛА", drinks_items))
                preview_lines.append("\nАЛКОГОЛЬ И КОЛА:")
                preview_lines.extend([f"• {x}" for x in drinks_items])

            for cat_name, items in selected_by_category.items():
                sections_for_pdf.append((cat_name.upper(), items))
                preview_lines.append(f"\n{cat_name.upper()}:")
                preview_lines.extend([f"• {x}" for x in items])

            st.code("\n".join(preview_lines), language=None)

            pdf_bytes = generate_pdf(sections_for_pdf, total_people)
            st.download_button(
                label="📄 Скачать аккуратный чек (PDF)",
                data=pdf_bytes,
                file_name="pyanka_list.pdf",
                mime="application/pdf",
                use_container_width=True,
            )

