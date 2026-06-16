from __future__ import annotations

import shutil
import sqlite3
from pathlib import Path
from tkinter import (
    BOTH,
    BOTTOM,
    END,
    LEFT,
    RIGHT,
    TOP,
    X,
    Y,
    Button,
    Canvas,
    Entry,
    Frame,
    Label,
    Listbox,
    Menu,
    Message,
    StringVar,
    Text,
    Tk,
    Toplevel,
    filedialog,
    messagebox,
)
from tkinter import ttk
from tkinter.font import Font

from PIL import Image, ImageTk

from database import (
    ASSETS_DIR,
    DB_PATH,
    PRODUCT_IMAGES_DIR,
    ROOT_DIR,
    connect,
    ensure_database,
    next_article,
    order_rows,
    product_rows,
    sanitize_filename,
    scalar_id,
)


STYLE = {
    "bg": "#FFFFFF",
    "secondary": "#7FFF00",
    "accent": "#00FA9A",
    "discount": "#2E8B57",
    "empty_stock": "#BFEFFF",
}


class ShoeStoreApp:
    def __init__(self, root: Tk) -> None:
        ensure_database()
        self.root = root
        self.root.title("ООО Обувь - вход")
        self.root.geometry("1180x760")
        self.root.minsize(1000, 650)
        self.root.configure(bg=STYLE["bg"])

        icon = ASSETS_DIR / "Icon.png"
        if icon.exists():
            self.icon_image = ImageTk.PhotoImage(Image.open(icon).resize((32, 32)))
            self.root.iconphoto(True, self.icon_image)

        self.conn = connect(DB_PATH)
        self.current_user: sqlite3.Row | None = None
        self.current_role = "Гость"
        self.product_images: list[ImageTk.PhotoImage] = []
        self.edit_product_window: Toplevel | None = None
        self.edit_order_window: Toplevel | None = None

        self.search_var = StringVar()
        self.supplier_var = StringVar(value="Все поставщики")
        self.sort_var = StringVar(value="Без сортировки")
        self.show_login()

    def clear(self) -> None:
        for widget in self.root.winfo_children():
            widget.destroy()

    def show_login(self) -> None:
        self.clear()
        self.root.title("ООО Обувь - вход")
        box = Frame(self.root, bg=STYLE["bg"], padx=32, pady=28)
        box.place(relx=0.5, rely=0.5, anchor="center")

        logo_path = ASSETS_DIR / "Icon.png"
        if logo_path.exists():
            logo = Image.open(logo_path).resize((96, 96))
            self.login_logo = ImageTk.PhotoImage(logo)
            Label(box, image=self.login_logo, bg=STYLE["bg"]).pack(pady=(0, 12))

        Label(box, text="ООО «Обувь»", font=("Times New Roman", 26, "bold"), bg=STYLE["bg"]).pack()
        Label(box, text="Информационная система магазина", font=("Times New Roman", 15), bg=STYLE["bg"]).pack(pady=(0, 20))

        Label(box, text="Логин", font=("Times New Roman", 13), bg=STYLE["bg"], anchor="w").pack(fill=X)
        login_entry = Entry(box, width=38, font=("Times New Roman", 14))
        login_entry.pack(pady=(4, 12), ipady=4)

        Label(box, text="Пароль", font=("Times New Roman", 13), bg=STYLE["bg"], anchor="w").pack(fill=X)
        password_entry = Entry(box, width=38, font=("Times New Roman", 14), show="*")
        password_entry.pack(pady=(4, 18), ipady=4)

        def do_login() -> None:
            login = login_entry.get().strip()
            password = password_entry.get().strip()
            row = self.conn.execute(
                """
                SELECT u.*, r.name AS role
                FROM users u
                JOIN roles r ON r.id = u.role_id
                WHERE u.login = ? AND u.password = ?
                """,
                (login, password),
            ).fetchone()
            if not row:
                messagebox.showerror("Ошибка входа", "Неверный логин или пароль. Проверьте данные и повторите вход.")
                return
            self.current_user = row
            self.current_role = row["role"]
            self.show_products()

        Button(box, text="Войти", font=("Times New Roman", 14, "bold"), bg=STYLE["accent"], command=do_login).pack(fill=X, ipady=6)
        Button(
            box,
            text="Продолжить как гость",
            font=("Times New Roman", 13),
            bg=STYLE["secondary"],
            command=self.login_as_guest,
        ).pack(fill=X, pady=(10, 0), ipady=5)

        login_entry.bind("<Return>", lambda _: password_entry.focus_set())
        password_entry.bind("<Return>", lambda _: do_login())
        login_entry.focus_set()

    def login_as_guest(self) -> None:
        self.current_user = None
        self.current_role = "Гость"
        self.show_products()

    def show_products(self) -> None:
        self.clear()
        self.root.title("ООО Обувь - товары")

        header = Frame(self.root, bg=STYLE["secondary"], padx=16, pady=10)
        header.pack(side=TOP, fill=X)
        Label(header, text="ООО «Обувь»", font=("Times New Roman", 22, "bold"), bg=STYLE["secondary"]).pack(side=LEFT)

        user_text = "Гость"
        if self.current_user:
            user_text = f"{self.current_user['full_name']} ({self.current_role})"
        Label(header, text=user_text, font=("Times New Roman", 13), bg=STYLE["secondary"]).pack(side=RIGHT, padx=(8, 0))
        Button(header, text="Выйти", font=("Times New Roman", 12), command=self.show_login).pack(side=RIGHT)

        controls = Frame(self.root, bg=STYLE["bg"], padx=14, pady=10)
        controls.pack(side=TOP, fill=X)

        if self.current_role in ("Менеджер", "Администратор"):
            Label(controls, text="Поиск", font=("Times New Roman", 12), bg=STYLE["bg"]).pack(side=LEFT)
            search = Entry(controls, textvariable=self.search_var, width=30, font=("Times New Roman", 12))
            search.pack(side=LEFT, padx=(6, 14))
            self.search_var.trace_add("write", lambda *_: self.refresh_products())

            Label(controls, text="Поставщик", font=("Times New Roman", 12), bg=STYLE["bg"]).pack(side=LEFT)
            suppliers = ["Все поставщики"] + [r["name"] for r in self.conn.execute("SELECT name FROM suppliers ORDER BY name")]
            supplier_box = ttk.Combobox(controls, textvariable=self.supplier_var, values=suppliers, state="readonly", width=18)
            supplier_box.pack(side=LEFT, padx=(6, 14))
            supplier_box.bind("<<ComboboxSelected>>", lambda _: self.refresh_products())

            sort_box = ttk.Combobox(
                controls,
                textvariable=self.sort_var,
                values=["Без сортировки", "Количество по возрастанию", "Количество по убыванию"],
                state="readonly",
                width=26,
            )
            sort_box.pack(side=LEFT, padx=(0, 14))
            sort_box.bind("<<ComboboxSelected>>", lambda _: self.refresh_products())

        if self.current_role == "Администратор":
            Button(controls, text="Добавить товар", font=("Times New Roman", 12, "bold"), bg=STYLE["accent"], command=self.open_product_form).pack(side=LEFT, padx=4)

        if self.current_role in ("Менеджер", "Администратор"):
            Button(controls, text="Заказы", font=("Times New Roman", 12, "bold"), bg=STYLE["accent"], command=self.show_orders).pack(side=LEFT, padx=4)

        self.canvas = Canvas(self.root, bg=STYLE["bg"], highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=self.canvas.yview)
        self.products_frame = Frame(self.canvas, bg=STYLE["bg"])
        self.products_frame.bind("<Configure>", lambda _: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.create_window((0, 0), window=self.products_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        self.canvas.pack(side=LEFT, fill=BOTH, expand=True)
        self.scrollbar.pack(side=RIGHT, fill=Y)
        self.refresh_products()

    def refresh_products(self) -> None:
        if not hasattr(self, "products_frame"):
            return
        for widget in self.products_frame.winfo_children():
            widget.destroy()
        self.product_images.clear()

        allow_filters = self.current_role in ("Менеджер", "Администратор")
        rows = product_rows(
            self.conn,
            self.search_var.get() if allow_filters else "",
            self.supplier_var.get() if allow_filters else "Все поставщики",
            self.sort_var.get() if allow_filters else "Без сортировки",
        )
        for row in rows:
            self.add_product_row(row)

    def add_product_row(self, product: sqlite3.Row) -> None:
        bg = STYLE["bg"]
        if int(product["stock_quantity"]) == 0:
            bg = STYLE["empty_stock"]
        elif int(product["discount"]) > 15:
            bg = STYLE["discount"]

        row = Frame(self.products_frame, bg=bg, bd=1, relief="solid", padx=10, pady=8)
        row.pack(fill=X, padx=12, pady=6)
        if self.current_role == "Администратор":
            row.bind("<Button-1>", lambda _, item=product: self.open_product_form(item))

        img_path = ROOT_DIR / (product["photo_path"] or "assets/picture.png")
        if not img_path.exists():
            img_path = ASSETS_DIR / "picture.png"
        image = Image.open(img_path).resize((86, 86))
        photo = ImageTk.PhotoImage(image)
        self.product_images.append(photo)
        Label(row, image=photo, bg=bg).pack(side=LEFT, padx=(0, 12))

        info = Frame(row, bg=bg)
        info.pack(side=LEFT, fill=X, expand=True)
        Label(info, text=f"{product['name']} ({product['article']})", font=("Times New Roman", 15, "bold"), bg=bg, anchor="w").pack(fill=X)
        Label(
            info,
            text=f"{product['category']} | {product['manufacturer']} | {product['supplier']} | {product['unit']}",
            font=("Times New Roman", 12),
            bg=bg,
            anchor="w",
        ).pack(fill=X)
        Message(info, text=product["description"], font=("Times New Roman", 11), bg=bg, width=650).pack(fill=X)
        Label(info, text=f"На складе: {product['stock_quantity']} | Скидка: {product['discount']}%", font=("Times New Roman", 12), bg=bg, anchor="w").pack(fill=X)

        prices = Frame(row, bg=bg)
        prices.pack(side=RIGHT, padx=8)
        price = float(product["price"])
        discount = int(product["discount"])
        if discount > 0:
            old_font = Font(family="Times New Roman", size=13, overstrike=1)
            Label(prices, text=f"{price:.2f} руб.", fg="red", bg=bg, font=old_font).pack()
            Label(prices, text=f"{price * (100 - discount) / 100:.2f} руб.", fg="black", bg=bg, font=("Times New Roman", 15, "bold")).pack()
        else:
            Label(prices, text=f"{price:.2f} руб.", fg="black", bg=bg, font=("Times New Roman", 15, "bold")).pack()

    def open_product_form(self, product: sqlite3.Row | None = None) -> None:
        if self.edit_product_window and self.edit_product_window.winfo_exists():
            self.edit_product_window.lift()
            messagebox.showinfo("Редактирование товара", "Одновременно можно открыть только одну форму товара.")
            return

        win = Toplevel(self.root)
        self.edit_product_window = win
        win.title("Редактирование товара" if product else "Добавление товара")
        win.geometry("560x650")
        win.configure(bg=STYLE["bg"])
        win.protocol("WM_DELETE_WINDOW", lambda: self.close_product_form(win))

        fields = Frame(win, bg=STYLE["bg"], padx=16, pady=14)
        fields.pack(fill=BOTH, expand=True)

        values = {
            "article": product["article"] if product else next_article(self.conn),
            "name": product["name"] if product else "",
            "category": product["category"] if product else "",
            "description": product["description"] if product else "",
            "manufacturer": product["manufacturer"] if product else "",
            "supplier": product["supplier"] if product else "",
            "price": str(product["price"]) if product else "0",
            "unit": product["unit"] if product else "шт.",
            "stock": str(product["stock_quantity"]) if product else "0",
            "discount": str(product["discount"]) if product else "0",
            "photo_path": product["photo_path"] if product else "",
        }
        vars_ = {key: StringVar(value=value) for key, value in values.items() if key != "description"}

        def add_labeled(label: str, widget) -> None:
            Label(fields, text=label, bg=STYLE["bg"], font=("Times New Roman", 12), anchor="w").pack(fill=X, pady=(4, 1))
            widget.pack(fill=X, ipady=3)

        article_entry = Entry(fields, textvariable=vars_["article"], font=("Times New Roman", 12), state="readonly" if product else "normal")
        add_labeled("Артикул", article_entry)
        add_labeled("Наименование товара", Entry(fields, textvariable=vars_["name"], font=("Times New Roman", 12)))

        categories = [r["name"] for r in self.conn.execute("SELECT name FROM categories ORDER BY name")]
        manufacturers = [r["name"] for r in self.conn.execute("SELECT name FROM manufacturers ORDER BY name")]
        suppliers = [r["name"] for r in self.conn.execute("SELECT name FROM suppliers ORDER BY name")]
        units = [r["name"] for r in self.conn.execute("SELECT name FROM units ORDER BY name")]
        add_labeled("Категория товара", ttk.Combobox(fields, textvariable=vars_["category"], values=categories, state="readonly"))
        add_labeled("Производитель", ttk.Combobox(fields, textvariable=vars_["manufacturer"], values=manufacturers, state="readonly"))
        add_labeled("Поставщик", ttk.Combobox(fields, textvariable=vars_["supplier"], values=suppliers, state="readonly"))
        add_labeled("Единица измерения", ttk.Combobox(fields, textvariable=vars_["unit"], values=units, state="readonly"))
        add_labeled("Цена", Entry(fields, textvariable=vars_["price"], font=("Times New Roman", 12)))
        add_labeled("Количество на складе", Entry(fields, textvariable=vars_["stock"], font=("Times New Roman", 12)))
        add_labeled("Действующая скидка, %", Entry(fields, textvariable=vars_["discount"], font=("Times New Roman", 12)))

        Label(fields, text="Описание товара", bg=STYLE["bg"], font=("Times New Roman", 12), anchor="w").pack(fill=X, pady=(4, 1))
        description = Text(fields, height=4, font=("Times New Roman", 12))
        description.insert("1.0", values["description"])
        description.pack(fill=X)

        photo_line = Frame(fields, bg=STYLE["bg"])
        photo_line.pack(fill=X, pady=8)
        Label(photo_line, textvariable=vars_["photo_path"], bg=STYLE["bg"], font=("Times New Roman", 11), anchor="w").pack(side=LEFT, fill=X, expand=True)

        def choose_photo() -> None:
            selected = filedialog.askopenfilename(filetypes=[("Изображения", "*.png *.jpg *.jpeg")])
            if selected:
                vars_["photo_path"].set(selected)

        Button(photo_line, text="Выбрать фото", bg=STYLE["accent"], command=choose_photo).pack(side=RIGHT)

        actions = Frame(fields, bg=STYLE["bg"])
        actions.pack(fill=X, pady=(8, 0))

        Button(actions, text="Сохранить", font=("Times New Roman", 12, "bold"), bg=STYLE["accent"], command=lambda: self.save_product(product, vars_, description, win)).pack(side=LEFT, padx=(0, 8))
        if product:
            Button(actions, text="Удалить", font=("Times New Roman", 12), command=lambda: self.delete_product(product, win)).pack(side=LEFT)
        Button(actions, text="Отмена", font=("Times New Roman", 12), command=lambda: self.close_product_form(win)).pack(side=RIGHT)

    def save_product(self, product: sqlite3.Row | None, vars_: dict[str, StringVar], description: Text, win: Toplevel) -> None:
        try:
            price = float(vars_["price"].get().replace(",", "."))
            stock = int(vars_["stock"].get())
            discount = int(vars_["discount"].get())
            if price < 0 or stock < 0 or discount < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Ошибка в данных", "Цена, количество и скидка должны быть неотрицательными числами.")
            return

        required = ["article", "name", "category", "manufacturer", "supplier", "unit"]
        if any(not vars_[name].get().strip() for name in required):
            messagebox.showwarning("Не заполнены поля", "Заполните артикул, название, категорию, производителя, поставщика и единицу измерения.")
            return

        photo_path = self.prepare_product_photo(vars_["photo_path"].get(), product["photo_path"] if product else None, vars_["article"].get())
        category_id = scalar_id(self.conn, "categories", vars_["category"].get())
        manufacturer_id = scalar_id(self.conn, "manufacturers", vars_["manufacturer"].get())
        supplier_id = scalar_id(self.conn, "suppliers", vars_["supplier"].get())
        unit_id = scalar_id(self.conn, "units", vars_["unit"].get())

        data = (
            vars_["article"].get().strip(),
            vars_["name"].get().strip(),
            unit_id,
            price,
            supplier_id,
            manufacturer_id,
            category_id,
            discount,
            stock,
            description.get("1.0", END).strip(),
            photo_path,
        )
        if product:
            self.conn.execute(
                """
                UPDATE products SET article=?, name=?, unit_id=?, price=?, supplier_id=?, manufacturer_id=?,
                    category_id=?, discount=?, stock_quantity=?, description=?, photo_path=?
                WHERE id=?
                """,
                data + (product["id"],),
            )
        else:
            self.conn.execute(
                """
                INSERT INTO products(article, name, unit_id, price, supplier_id, manufacturer_id,
                                     category_id, discount, stock_quantity, description, photo_path)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                data,
            )
        self.conn.commit()
        self.refresh_products()
        self.close_product_form(win)

    def prepare_product_photo(self, selected: str, old_path: str | None, article: str) -> str | None:
        if not selected:
            return old_path
        if selected.startswith("assets/"):
            return selected
        source = Path(selected)
        if not source.exists():
            return old_path
        PRODUCT_IMAGES_DIR.mkdir(parents=True, exist_ok=True)
        target_name = f"custom_{sanitize_filename(article)}{source.suffix.lower()}"
        target = PRODUCT_IMAGES_DIR / target_name
        image = Image.open(source)
        image.thumbnail((300, 200))
        image.save(target)
        if old_path and old_path.startswith("assets/products/") and old_path != f"assets/products/{target_name}":
            old_file = ROOT_DIR / old_path
            if old_file.exists():
                old_file.unlink()
        return f"assets/products/{target_name}"

    def delete_product(self, product: sqlite3.Row, win: Toplevel) -> None:
        linked = self.conn.execute("SELECT COUNT(*) AS total FROM order_items WHERE product_id = ?", (product["id"],)).fetchone()["total"]
        if linked:
            messagebox.showerror("Удаление запрещено", "Товар присутствует в заказе, поэтому удалить его нельзя.")
            return
        if not messagebox.askyesno("Подтверждение удаления", "Удалить выбранный товар? Это действие нельзя отменить."):
            return
        self.conn.execute("DELETE FROM products WHERE id = ?", (product["id"],))
        self.conn.commit()
        self.refresh_products()
        self.close_product_form(win)

    def close_product_form(self, win: Toplevel) -> None:
        win.destroy()
        self.edit_product_window = None

    def show_orders(self) -> None:
        self.clear()
        self.root.title("ООО Обувь - заказы")
        header = Frame(self.root, bg=STYLE["secondary"], padx=16, pady=10)
        header.pack(side=TOP, fill=X)
        Button(header, text="Назад", font=("Times New Roman", 12), command=self.show_products).pack(side=LEFT)
        Label(header, text="Заказы", font=("Times New Roman", 22, "bold"), bg=STYLE["secondary"]).pack(side=LEFT, padx=16)
        Button(header, text="Выйти", font=("Times New Roman", 12), command=self.show_login).pack(side=RIGHT)

        toolbar = Frame(self.root, bg=STYLE["bg"], padx=14, pady=10)
        toolbar.pack(fill=X)
        if self.current_role == "Администратор":
            Button(toolbar, text="Добавить заказ", font=("Times New Roman", 12, "bold"), bg=STYLE["accent"], command=self.open_order_form).pack(side=LEFT)

        columns = ("id", "items", "status", "point", "order_date", "delivery_date", "client", "code")
        self.orders_table = ttk.Treeview(self.root, columns=columns, show="headings")
        headings = {
            "id": "№",
            "items": "Артикулы",
            "status": "Статус",
            "point": "Пункт выдачи",
            "order_date": "Дата заказа",
            "delivery_date": "Дата выдачи",
            "client": "Клиент",
            "code": "Код",
        }
        widths = {"id": 50, "items": 220, "status": 90, "point": 260, "order_date": 110, "delivery_date": 110, "client": 220, "code": 70}
        for column in columns:
            self.orders_table.heading(column, text=headings[column])
            self.orders_table.column(column, width=widths[column], anchor="w")
        self.orders_table.pack(fill=BOTH, expand=True, padx=12, pady=8)
        self.orders_table.bind("<Double-1>", self.edit_selected_order)
        self.refresh_orders()

    def refresh_orders(self) -> None:
        for item in self.orders_table.get_children():
            self.orders_table.delete(item)
        for row in order_rows(self.conn):
            self.orders_table.insert(
                "",
                END,
                iid=str(row["id"]),
                values=(
                    row["id"],
                    row["items"] or "",
                    row["status"],
                    row["address"],
                    row["order_date"] or "",
                    row["delivery_date"] or "",
                    row["full_name"] or "",
                    row["receive_code"],
                ),
            )

    def edit_selected_order(self, _event=None) -> None:
        if self.current_role != "Администратор":
            messagebox.showinfo("Просмотр заказов", "Редактирование заказов доступно только администратору.")
            return
        selected = self.orders_table.selection()
        if selected:
            order = self.conn.execute("SELECT * FROM orders WHERE id = ?", (int(selected[0]),)).fetchone()
            self.open_order_form(order)

    def open_order_form(self, order: sqlite3.Row | None = None) -> None:
        if self.edit_order_window and self.edit_order_window.winfo_exists():
            self.edit_order_window.lift()
            return
        win = Toplevel(self.root)
        self.edit_order_window = win
        win.title("Редактирование заказа" if order else "Добавление заказа")
        win.geometry("620x520")
        win.configure(bg=STYLE["bg"])
        win.protocol("WM_DELETE_WINDOW", lambda: self.close_order_form(win))

        frame = Frame(win, bg=STYLE["bg"], padx=16, pady=14)
        frame.pack(fill=BOTH, expand=True)
        current_items = ""
        if order:
            current_items = ", ".join(
                f"{r['article']}, {r['quantity']}"
                for r in self.conn.execute(
                    """
                    SELECT p.article, oi.quantity
                    FROM order_items oi JOIN products p ON p.id = oi.product_id
                    WHERE oi.order_id = ?
                    """,
                    (order["id"],),
                )
            )
        next_id = self.conn.execute("SELECT COALESCE(MAX(id), 0) + 1 AS next_id FROM orders").fetchone()["next_id"]
        vars_ = {
            "id": StringVar(value=str(order["id"] if order else next_id)),
            "items": StringVar(value=current_items),
            "status": StringVar(value=order["status"] if order else "Новый"),
            "point": StringVar(),
            "order_date": StringVar(value=order["order_date"] if order else ""),
            "delivery_date": StringVar(value=order["delivery_date"] if order else ""),
            "code": StringVar(value=order["receive_code"] if order else str(900 + int(next_id))),
            "client": StringVar(),
        }
        points = [f"{r['id']}: {r['address']}" for r in self.conn.execute("SELECT id, address FROM pickup_points ORDER BY id")]
        clients = [f"{r['id']}: {r['full_name']}" for r in self.conn.execute("SELECT id, full_name FROM users ORDER BY full_name")]
        if order:
            point = self.conn.execute("SELECT id, address FROM pickup_points WHERE id = ?", (order["pickup_point_id"],)).fetchone()
            vars_["point"].set(f"{point['id']}: {point['address']}")
            if order["user_id"]:
                client = self.conn.execute("SELECT id, full_name FROM users WHERE id = ?", (order["user_id"],)).fetchone()
                vars_["client"].set(f"{client['id']}: {client['full_name']}")
        elif points:
            vars_["point"].set(points[0])
        if not order and clients:
            vars_["client"].set(clients[0])

        def add_labeled(label: str, widget) -> None:
            Label(frame, text=label, bg=STYLE["bg"], font=("Times New Roman", 12), anchor="w").pack(fill=X, pady=(6, 1))
            widget.pack(fill=X, ipady=3)

        add_labeled("Номер заказа", Entry(frame, textvariable=vars_["id"], state="readonly", font=("Times New Roman", 12)))
        add_labeled("Артикулы и количество (пример: А112Т4, 2, F635R4, 2)", Entry(frame, textvariable=vars_["items"], font=("Times New Roman", 12)))
        add_labeled("Статус заказа", ttk.Combobox(frame, textvariable=vars_["status"], values=["Новый", "Завершен"], state="readonly"))
        add_labeled("Адрес пункта выдачи", ttk.Combobox(frame, textvariable=vars_["point"], values=points, state="readonly"))
        add_labeled("Дата заказа (ГГГГ-ММ-ДД)", Entry(frame, textvariable=vars_["order_date"], font=("Times New Roman", 12)))
        add_labeled("Дата выдачи (ГГГГ-ММ-ДД)", Entry(frame, textvariable=vars_["delivery_date"], font=("Times New Roman", 12)))
        add_labeled("Клиент", ttk.Combobox(frame, textvariable=vars_["client"], values=clients, state="readonly"))
        add_labeled("Код получения", Entry(frame, textvariable=vars_["code"], font=("Times New Roman", 12)))

        actions = Frame(frame, bg=STYLE["bg"])
        actions.pack(fill=X, pady=12)
        Button(actions, text="Сохранить", font=("Times New Roman", 12, "bold"), bg=STYLE["accent"], command=lambda: self.save_order(order, vars_, win)).pack(side=LEFT, padx=(0, 8))
        if order:
            Button(actions, text="Удалить", font=("Times New Roman", 12), command=lambda: self.delete_order(order, win)).pack(side=LEFT)
        Button(actions, text="Отмена", font=("Times New Roman", 12), command=lambda: self.close_order_form(win)).pack(side=RIGHT)

    def save_order(self, order: sqlite3.Row | None, vars_: dict[str, StringVar], win: Toplevel) -> None:
        try:
            point_id = int(vars_["point"].get().split(":", 1)[0])
            user_id = int(vars_["client"].get().split(":", 1)[0]) if vars_["client"].get() else None
            order_id = int(vars_["id"].get())
        except ValueError:
            messagebox.showerror("Ошибка заказа", "Проверьте номер заказа, клиента и пункт выдачи.")
            return

        items = []
        parts = [p.strip() for p in vars_["items"].get().split(",") if p.strip()]
        try:
            for index in range(0, len(parts), 2):
                article = parts[index]
                qty = int(parts[index + 1])
                product = self.conn.execute("SELECT id FROM products WHERE article = ?", (article,)).fetchone()
                if not product:
                    raise ValueError(f"Товар {article} не найден")
                items.append((product["id"], qty))
        except Exception as exc:
            messagebox.showerror("Ошибка состава заказа", f"Проверьте артикулы и количество. {exc}")
            return
        if not items:
            messagebox.showwarning("Пустой заказ", "Добавьте хотя бы один товар в заказ.")
            return

        if order:
            self.conn.execute(
                "UPDATE orders SET order_date=?, delivery_date=?, pickup_point_id=?, user_id=?, receive_code=?, status=? WHERE id=?",
                (
                    vars_["order_date"].get().strip() or None,
                    vars_["delivery_date"].get().strip() or None,
                    point_id,
                    user_id,
                    vars_["code"].get().strip(),
                    vars_["status"].get(),
                    order["id"],
                ),
            )
            self.conn.execute("DELETE FROM order_items WHERE order_id = ?", (order["id"],))
        else:
            self.conn.execute(
                "INSERT INTO orders(id, order_date, delivery_date, pickup_point_id, user_id, receive_code, status) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (
                    order_id,
                    vars_["order_date"].get().strip() or None,
                    vars_["delivery_date"].get().strip() or None,
                    point_id,
                    user_id,
                    vars_["code"].get().strip(),
                    vars_["status"].get(),
                ),
            )
        for product_id, qty in items:
            self.conn.execute("INSERT INTO order_items(order_id, product_id, quantity) VALUES (?, ?, ?)", (order_id, product_id, qty))
        self.conn.commit()
        self.refresh_orders()
        self.close_order_form(win)

    def delete_order(self, order: sqlite3.Row, win: Toplevel) -> None:
        if not messagebox.askyesno("Подтверждение удаления", "Удалить выбранный заказ?"):
            return
        self.conn.execute("DELETE FROM orders WHERE id = ?", (order["id"],))
        self.conn.commit()
        self.refresh_orders()
        self.close_order_form(win)

    def close_order_form(self, win: Toplevel) -> None:
        win.destroy()
        self.edit_order_window = None


def main() -> None:
    root = Tk()
    app = ShoeStoreApp(root)
    root.mainloop()
    app.conn.close()


if __name__ == "__main__":
    main()
