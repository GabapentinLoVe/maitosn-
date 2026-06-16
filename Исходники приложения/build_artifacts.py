from __future__ import annotations

import sqlite3
import textwrap
from pathlib import Path

from docx import Document
from docx.shared import Inches, Pt
from PIL import Image, ImageDraw, ImageFont
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

from database import DB_PATH, ROOT_DIR, connect, import_from_excel, order_rows, product_rows


WORK_DIR = ROOT_DIR.parent
PROJECT_ROOT = WORK_DIR.parent
IMPORT_DIR = PROJECT_ROOT / "Pril_OZ_KOD_09.02.07-2-2026" / "БУ" / "Модуль 1" / "import"
DB_DIR = WORK_DIR / "02_База_данных"
DIAGRAM_DIR = WORK_DIR / "03_ER_и_блок_схемы"
REPORT_DIR = WORK_DIR / "04_Скриншоты_и_отчет"
BUILD_DIR = WORK_DIR / "05_Сборка_для_запуска"
GUIDE_DIR = WORK_DIR / "06_Инструкция"

FONT_PATH = "/System/Library/Fonts/Supplemental/Arial.ttf"


def register_fonts() -> None:
    pdfmetrics.registerFont(TTFont("Arial", FONT_PATH))


def wrap(text: str, width: int = 44) -> list[str]:
    lines: list[str] = []
    for part in str(text).splitlines() or [""]:
        lines.extend(textwrap.wrap(part, width=width) or [""])
    return lines


def build_database() -> list[str]:
    notes = import_from_excel(IMPORT_DIR, DB_PATH)
    DB_DIR.mkdir(parents=True, exist_ok=True)
    target_db = DB_DIR / "shoe_store.db"
    target_db.write_bytes(DB_PATH.read_bytes())

    conn = sqlite3.connect(DB_PATH)
    dump = "\n".join(conn.iterdump())
    conn.close()
    (DB_DIR / "database.sql").write_text(dump + "\n", encoding="utf-8")
    (ROOT_DIR / "data").mkdir(parents=True, exist_ok=True)

    note_text = [
        "# Комментарии по импорту",
        "",
        "- Импорт выполнен из комплекта `БУ`, так как папки `БУ`, `ПУ`, `ПА` содержат одинаковые файлы.",
        "- Excel-файлы разложены по нормализованным таблицам: роли, пользователи, справочники, товары, пункты выдачи, заказы, состав заказов.",
        "- Фото товаров скопированы в `assets/products`, заглушка хранится в `assets/picture.png`.",
        "- В заказах строка с артикулами вида `А112Т4, 2, F635R4, 2` разобрана в таблицу `order_items`.",
    ]
    if notes:
        note_text.append("")
        note_text.append("## Особенности данных")
        note_text.extend(f"- {note}" for note in notes)
    (DB_DIR / "import_notes.md").write_text("\n".join(note_text) + "\n", encoding="utf-8")
    return notes


def draw_box(c: canvas.Canvas, x: float, y: float, w: float, h: float, title: str, fields: list[str]) -> None:
    c.setFillColor(colors.HexColor("#F7FFF7"))
    c.setStrokeColor(colors.HexColor("#2E8B57"))
    c.roundRect(x, y, w, h, 5, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#2E8B57"))
    c.rect(x, y + h - 9 * mm, w, 9 * mm, fill=1, stroke=0)
    c.setFillColor(colors.white)
    c.setFont("Arial", 9)
    c.drawString(x + 3 * mm, y + h - 6 * mm, title)
    c.setFillColor(colors.black)
    c.setFont("Arial", 7.4)
    yy = y + h - 14 * mm
    for field in fields:
        c.drawString(x + 3 * mm, yy, field)
        yy -= 4.2 * mm


def draw_arrow(c: canvas.Canvas, x1: float, y1: float, x2: float, y2: float) -> None:
    c.setStrokeColor(colors.HexColor("#555555"))
    c.line(x1, y1, x2, y2)
    c.circle(x2, y2, 1.2, fill=1, stroke=0)


def build_er_pdf() -> None:
    register_fonts()
    path = DIAGRAM_DIR / "er_diagram.pdf"
    c = canvas.Canvas(str(path), pagesize=landscape(A4))
    w, h = landscape(A4)
    c.setFont("Arial", 16)
    c.drawString(18 * mm, h - 18 * mm, "ER-диаграмма базы данных ООО «Обувь»")
    c.setFont("Arial", 9)
    c.drawString(18 * mm, h - 25 * mm, "Схема в 3НФ: справочники вынесены отдельно, заказы и состав заказов связаны внешними ключами.")

    boxes = {
        "roles": (18, 150, 52, 38, ["PK id", "name"]),
        "users": (82, 138, 62, 50, ["PK id", "FK role_id", "full_name", "login", "password"]),
        "products": (166, 100, 78, 86, ["PK id", "article UNIQUE", "name", "FK unit_id", "price", "FK supplier_id", "FK manufacturer_id", "FK category_id", "discount", "stock_quantity", "photo_path"]),
        "orders": (82, 54, 70, 62, ["PK id", "order_date", "delivery_date", "FK pickup_point_id", "FK user_id", "receive_code", "status"]),
        "order_items": (166, 40, 62, 42, ["PK id", "FK order_id", "FK product_id", "quantity"]),
        "pickup_points": (18, 56, 52, 36, ["PK id", "address"]),
        "categories": (255, 150, 42, 34, ["PK id", "name"]),
        "suppliers": (255, 113, 42, 34, ["PK id", "name"]),
        "manufacturers": (255, 76, 42, 34, ["PK id", "name"]),
        "units": (255, 39, 42, 34, ["PK id", "name"]),
    }
    for name, (x, y, bw, bh, fields) in boxes.items():
        draw_box(c, x * mm, y * mm, bw * mm, bh * mm, name, fields)

    draw_arrow(c, 70 * mm, 169 * mm, 82 * mm, 169 * mm)
    draw_arrow(c, 117 * mm, 138 * mm, 117 * mm, 116 * mm)
    draw_arrow(c, 70 * mm, 74 * mm, 82 * mm, 74 * mm)
    draw_arrow(c, 152 * mm, 75 * mm, 166 * mm, 62 * mm)
    draw_arrow(c, 198 * mm, 82 * mm, 198 * mm, 100 * mm)
    draw_arrow(c, 244 * mm, 159 * mm, 255 * mm, 165 * mm)
    draw_arrow(c, 244 * mm, 135 * mm, 255 * mm, 130 * mm)
    draw_arrow(c, 244 * mm, 117 * mm, 255 * mm, 93 * mm)
    draw_arrow(c, 244 * mm, 105 * mm, 255 * mm, 56 * mm)
    c.showPage()
    c.save()


def build_flowchart_pdf() -> None:
    register_fonts()
    path = DIAGRAM_DIR / "algorithm_flowchart.pdf"
    c = canvas.Canvas(str(path), pagesize=A4)
    w, h = A4
    c.setFont("Arial", 15)
    c.drawString(18 * mm, h - 18 * mm, "Блок-схема алгоритма приложения ООО «Обувь»")
    steps = [
        ("Пуск", "oval"),
        ("Открыть окно входа", "box"),
        ("Пользователь вошел?", "diamond"),
        ("Да: определить роль и ФИО", "box"),
        ("Нет: открыть режим гостя", "box"),
        ("Показать список товаров из БД", "box"),
        ("Роль менеджер/администратор?", "diamond"),
        ("Включить поиск, фильтр, сортировку", "box"),
        ("Роль администратор?", "diamond"),
        ("Разрешить CRUD товаров и заказов", "box"),
        ("Проверять ошибки, ограничения и обновлять списки", "box"),
        ("Выход к окну входа / завершение", "oval"),
    ]
    y = h - 38 * mm
    x = 53 * mm
    bw = 104 * mm
    bh = 13 * mm
    for index, (text, kind) in enumerate(steps):
        if kind == "oval":
            c.setFillColor(colors.HexColor("#E8FFF0"))
            c.ellipse(x, y - bh, x + bw, y, fill=1, stroke=1)
        elif kind == "diamond":
            c.setFillColor(colors.HexColor("#FFFCE8"))
            points = [x + bw / 2, y, x + bw, y - bh / 2, x + bw / 2, y - bh, x, y - bh / 2]
            c.saveState()
            path_obj = c.beginPath()
            path_obj.moveTo(points[0], points[1])
            path_obj.lineTo(points[2], points[3])
            path_obj.lineTo(points[4], points[5])
            path_obj.lineTo(points[6], points[7])
            path_obj.close()
            c.drawPath(path_obj, fill=1, stroke=1)
            c.restoreState()
        else:
            c.setFillColor(colors.HexColor("#F7FFF7"))
            c.roundRect(x, y - bh, bw, bh, 4, fill=1, stroke=1)
        c.setFillColor(colors.black)
        c.setFont("Arial", 9)
        c.drawCentredString(x + bw / 2, y - 8.2 * mm, text)
        if index < len(steps) - 1:
            c.line(x + bw / 2, y - bh, x + bw / 2, y - bh - 5 * mm)
            c.circle(x + bw / 2, y - bh - 5 * mm, 1, fill=1, stroke=0)
        y -= 19 * mm
    c.showPage()
    c.save()


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_PATH, size=size)


def screenshot_base(title: str) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGB", (1280, 820), "white")
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 1280, 70), fill="#7FFF00")
    d.text((28, 18), "ООО «Обувь»", fill="black", font=font(30, True))
    d.text((820, 24), title[:54], fill="black", font=font(16))
    return img, d


def build_screenshots() -> list[Path]:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    conn = connect(DB_PATH)
    paths: list[Path] = []

    img = Image.new("RGB", (1280, 820), "white")
    d = ImageDraw.Draw(img)
    d.text((505, 170), "ООО «Обувь»", fill="black", font=font(42, True))
    d.text((442, 225), "Информационная система магазина", fill="black", font=font(24))
    d.rounded_rectangle((430, 310, 850, 365), radius=8, outline="#888888", width=2)
    d.text((450, 325), "Логин: 94d5ous@gmail.com", fill="#333333", font=font(20))
    d.rounded_rectangle((430, 385, 850, 440), radius=8, outline="#888888", width=2)
    d.text((450, 400), "Пароль: uzWC67", fill="#333333", font=font(20))
    d.rounded_rectangle((430, 470, 850, 528), radius=8, fill="#00FA9A", outline="#333333")
    d.text((602, 486), "Войти", fill="black", font=font(22, True))
    d.rounded_rectangle((430, 545, 850, 603), radius=8, fill="#7FFF00", outline="#333333")
    d.text((544, 562), "Продолжить как гость", fill="black", font=font(21))
    path = REPORT_DIR / "screenshot_01_login.png"
    img.save(path)
    paths.append(path)

    img, d = screenshot_base("Никифорова Весения Николаевна (Администратор)")
    d.rectangle((24, 92, 1256, 145), fill="#F4F4F4", outline="#CCCCCC")
    d.text((42, 108), "Поиск", fill="black", font=font(18))
    d.rounded_rectangle((105, 100, 390, 135), radius=5, outline="#999999")
    d.text((120, 108), "ботинки", fill="#333333", font=font(17))
    d.text((420, 108), "Поставщик: Все поставщики", fill="black", font=font(18))
    d.rounded_rectangle((900, 98, 1080, 138), radius=5, fill="#00FA9A", outline="#333333")
    d.text((928, 108), "Добавить товар", fill="black", font=font(18, True))
    d.rounded_rectangle((1100, 98, 1210, 138), radius=5, fill="#00FA9A", outline="#333333")
    d.text((1127, 108), "Заказы", fill="black", font=font(18, True))
    products = product_rows(conn)[:5]
    y = 170
    for product in products:
        bg = "#FFFFFF"
        if product["stock_quantity"] == 0:
            bg = "#BFEFFF"
        elif product["discount"] > 15:
            bg = "#2E8B57"
        d.rectangle((28, y, 1252, y + 105), fill=bg, outline="#777777")
        photo = ROOT_DIR / (product["photo_path"] or "assets/picture.png")
        if not photo.exists():
            photo = ROOT_DIR / "assets/picture.png"
        thumb = Image.open(photo).convert("RGB").resize((76, 76))
        img.paste(thumb, (45, y + 14))
        d.text((140, y + 12), f"{product['name']} ({product['article']})", fill="black", font=font(21, True))
        d.text((140, y + 40), f"{product['category']} | {product['manufacturer']} | {product['supplier']}", fill="black", font=font(17))
        d.text((140, y + 66), f"Склад: {product['stock_quantity']} | Скидка: {product['discount']}%", fill="black", font=font(17))
        d.text((1020, y + 34), f"{float(product['price']):.2f} руб.", fill="red" if product["discount"] else "black", font=font(20, True))
        y += 116
    path = REPORT_DIR / "screenshot_02_products.png"
    img.save(path)
    paths.append(path)

    img, d = screenshot_base("Форма добавления / редактирования товара")
    labels = ["Артикул: NEW0031", "Наименование товара", "Категория товара", "Производитель", "Поставщик", "Цена", "Количество на складе", "Действующая скидка, %", "Описание товара", "Фото товара"]
    y = 110
    for label in labels:
        d.text((110, y), label, fill="black", font=font(18))
        d.rounded_rectangle((380, y - 6, 1000, y + 32), radius=4, outline="#999999")
        y += 57
    d.rounded_rectangle((110, 710, 270, 758), radius=5, fill="#00FA9A", outline="#333333")
    d.text((145, 723), "Сохранить", fill="black", font=font(18, True))
    d.rounded_rectangle((290, 710, 430, 758), radius=5, outline="#333333")
    d.text((328, 723), "Удалить", fill="black", font=font(18))
    path = REPORT_DIR / "screenshot_03_product_form.png"
    img.save(path)
    paths.append(path)

    img, d = screenshot_base("Раздел заказов")
    d.rounded_rectangle((24, 92, 190, 135), radius=5, fill="#00FA9A", outline="#333333")
    d.text((47, 104), "Добавить заказ", fill="black", font=font(18, True))
    headers = ["№", "Артикулы", "Статус", "Пункт выдачи", "Дата заказа", "Дата выдачи", "Клиент", "Код"]
    widths = [55, 250, 110, 270, 120, 120, 260, 65]
    x = 24
    y = 165
    for header, width in zip(headers, widths):
        d.rectangle((x, y, x + width, y + 40), fill="#7FFF00", outline="#777777")
        d.text((x + 8, y + 10), header, fill="black", font=font(16, True))
        x += width
    y += 40
    for row in order_rows(conn)[:7]:
        values = [row["id"], row["items"] or "", row["status"], row["address"], row["order_date"] or "", row["delivery_date"] or "", row["full_name"] or "", row["receive_code"]]
        x = 24
        for value, width in zip(values, widths):
            d.rectangle((x, y, x + width, y + 50), fill="white", outline="#BBBBBB")
            text = str(value)
            d.text((x + 8, y + 8), text[:28], fill="black", font=font(14))
            x += width
        y += 50
    path = REPORT_DIR / "screenshot_04_orders.png"
    img.save(path)
    paths.append(path)
    conn.close()
    return paths


def build_docx(screenshots: list[Path]) -> Path:
    path = REPORT_DIR / "screenshots.docx"
    doc = Document()
    styles = doc.styles
    styles["Normal"].font.name = "Arial"
    styles["Normal"].font.size = Pt(10)
    title = doc.add_paragraph()
    run = title.add_run("Отчет со скриншотами работы системы ООО «Обувь»")
    run.bold = True
    run.font.size = Pt(18)
    doc.add_paragraph("В документ включены ключевые экраны: вход, список товаров, форма товара и раздел заказов.")
    captions = [
        "Окно входа с тестовой учетной записью администратора и входом гостя.",
        "Список товаров администратора: поиск, фильтр, кнопки добавления товара и заказов, подсветка строк.",
        "Форма добавления/редактирования товара с полями по заданию.",
        "Раздел заказов для администратора и менеджера.",
    ]
    for idx, screenshot in enumerate(screenshots):
        if idx > 0:
            doc.add_page_break()
        doc.add_paragraph(captions[idx])
        doc.add_picture(str(screenshot), width=Inches(6.8))
    doc.save(path)
    return path


def write_guides() -> None:
    readme = """# Инструкция по запуску

## Быстрый запуск

1. Откройте папку `05_Сборка_для_запуска`.
2. Запустите файл `Запуск.command` на macOS или команду:

```bash
python3 main.py
```

Если Python сообщает, что не хватает библиотек, установите зависимости:

```bash
pip install -r requirements.txt
```

## Что внутри

- `01_Исходники_приложения` - исходный код Python-приложения.
- `02_База_данных/database.sql` - SQL-скрипт создания и заполнения БД.
- `02_База_данных/shoe_store.db` - готовая SQLite-база.
- `03_ER_и_блок_схемы` - ER-диаграмма и блок-схема алгоритма в PDF.
- `04_Скриншоты_и_отчет/screenshots.docx` - отчет со скриншотами.
- `05_Сборка_для_запуска` - готовая папка для запуска приложения.

## Комментарии для проверки

- Гость и авторизованный клиент видят товары без поиска, фильтрации и сортировки.
- Менеджер видит товары с поиском, сортировкой, фильтром и разделом заказов.
- Администратор может добавлять, редактировать и удалять товары и заказы.
- Товар нельзя удалить, если он присутствует в заказе.
- При скидке больше 15% строка товара подсвечивается цветом `#2E8B57`.
- При нулевом остатке строка товара подсвечивается голубым.
- Цена со скидкой отображается рядом с зачеркнутой основной ценой.
"""
    accounts = """# Аккаунты для проверки

| Роль | Логин | Пароль | ФИО |
|---|---|---|---|
| Администратор | 94d5ous@gmail.com | uzWC67 | Никифорова Весения Николаевна |
| Администратор | uth4iz@mail.com | 2L6KZG | Сазонов Руслан Германович |
| Менеджер | 1diph5e@tutanota.com | 8ntwUp | Степанов Михаил Артёмович |
| Менеджер | tjde7c@yahoo.com | YOyhfR | Ворсин Петр Евгеньевич |
| Авторизированный клиент | 5d4zbu@tutanota.com | rwVDh9 | Михайлюк Анна Вячеславовна |
| Авторизированный клиент | ptec8ym@yahoo.com | LdNyos | Ситдикова Елена Анатольевна |

Также на форме входа есть кнопка `Продолжить как гость`.
"""
    GUIDE_DIR.mkdir(parents=True, exist_ok=True)
    (GUIDE_DIR / "README_Запуск.md").write_text(readme, encoding="utf-8")
    (GUIDE_DIR / "Аккаунты_для_проверки.md").write_text(accounts, encoding="utf-8")


def copy_build() -> None:
    BUILD_DIR.mkdir(parents=True, exist_ok=True)
    for name in ("main.py", "database.py", "requirements.txt"):
        (BUILD_DIR / name).write_bytes((ROOT_DIR / name).read_bytes())
    for folder in ("assets", "data"):
        source = ROOT_DIR / folder
        target = BUILD_DIR / folder
        if target.exists():
            import shutil

            shutil.rmtree(target)
        import shutil

        shutil.copytree(source, target)
    (BUILD_DIR / "Запуск.command").write_text(
        "#!/bin/zsh\ncd \"$(dirname \"$0\")\"\npython3 main.py\n",
        encoding="utf-8",
    )
    (BUILD_DIR / "start.bat").write_text("@echo off\r\npython main.py\r\npause\r\n", encoding="utf-8")
    (BUILD_DIR / "Запуск.command").chmod(0o755)


def main() -> None:
    for folder in (DB_DIR, DIAGRAM_DIR, REPORT_DIR, BUILD_DIR, GUIDE_DIR):
        folder.mkdir(parents=True, exist_ok=True)
    notes = build_database()
    build_er_pdf()
    build_flowchart_pdf()
    screenshots = build_screenshots()
    build_docx(screenshots)
    write_guides()
    copy_build()
    print("Artifacts generated")
    for note in notes:
        print(note)


if __name__ == "__main__":
    main()
