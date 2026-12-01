"""Графический интерфейс каталога товаров на Tkinter."""
import tkinter as tk
from tkinter import messagebox, ttk

import database


class ProductDialog(tk.Toplevel):
    """Окно добавления или редактирования одной товарной позиции."""
    def __init__(self, parent, on_save, product=None):
        super().__init__(parent)
        self.on_save = on_save
        self.product = product
        self.title("Редактировать товар" if product else "Добавить товар")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        fields = ["Название", "Категория", "Автор", "Цена (руб.)", "Количество"]
        vals = [product[1], product[2], product[3] or "", str(product[4]), str(product[5])] if product else ["", database.CATEGORIES[0], "", "", ""]
        self.vars = [tk.StringVar(value=v) for v in vals]
        for row, (label, var) in enumerate(zip(fields, self.vars)):
            ttk.Label(self, text=label).grid(row=row, column=0, sticky="w", padx=16, pady=7)
            if row == 1:
                ttk.Combobox(self, textvariable=var, values=database.CATEGORIES, state="readonly", width=30).grid(row=row, column=1, padx=16, pady=7)
            else:
                ttk.Entry(self, textvariable=var, width=33).grid(row=row, column=1, padx=16, pady=7)
        buttons = ttk.Frame(self)
        buttons.grid(row=5, column=0, columnspan=2, sticky="e", padx=16, pady=14)
        ttk.Button(buttons, text="Отмена", command=self.destroy).pack(side="right", padx=(8, 0))
        ttk.Button(buttons, text="Сохранить" if product else "Добавить", command=self.save).pack(side="right")
        self.bind("<Return>", lambda _event: self.save())

    def save(self):
        name, category, author, price, quantity = (v.get() for v in self.vars)
        try:
            if self.product:
                database.update_product(self.product[0], name, category, author, price, quantity)
            else:
                database.add_product(name, category, author, price, quantity)
        except (ValueError, database.sqlite3.Error) as exc:
            messagebox.showerror("Проверьте данные", str(exc), parent=self)
            return
        self.destroy()
        self.on_save()


class InventoryApp(tk.Tk):
    """Главное окно: статистика, поиск, фильтр и таблица каталога."""
    def __init__(self):
        super().__init__()
        self.title("Графит — учёт товаров")
        self.geometry("1050x650")
        self.minsize(850, 520)
        self.configure(bg="#f3f4f6")
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Treeview", rowheight=30, font=("Arial", 10), background="white", fieldbackground="white")
        style.configure("Treeview.Heading", font=("Arial", 10, "bold"), background="#e5e7eb")
        style.configure("TButton", padding=(11, 7))
        self._build()
        self.refresh()

    def _build(self):
        header = tk.Frame(self, bg="#374151", padx=24, pady=18)
        header.pack(fill="x")
        tk.Label(header, text="Графит", font=("Arial", 23, "bold"), fg="white", bg="#374151").pack(anchor="w")
        tk.Label(header, text="Система учёта книжной и канцелярской продукции", font=("Arial", 11), fg="#e5e7eb", bg="#374151").pack(anchor="w", pady=(4, 0))
        body = ttk.Frame(self, padding=20)
        body.pack(fill="both", expand=True)
        stats = ttk.Frame(body)
        stats.pack(fill="x", pady=(0, 18))
        self.stat_labels = {}
        for key, title in (("items", "Позиций в каталоге"), ("units", "Всего на складе"), ("low_stock", "Низкий остаток")):
            card = tk.Frame(stats, bg="white", padx=16, pady=12, highlightbackground="#e5e7eb", highlightthickness=1)
            card.pack(side="left", fill="x", expand=True, padx=(0, 10))
            tk.Label(card, text=title, bg="white", fg="#6b7280", font=("Arial", 10)).pack(anchor="w")
            value = tk.Label(card, text="0", bg="white", fg="#374151", font=("Arial", 20, "bold"))
            value.pack(anchor="w", pady=(4, 0))
            self.stat_labels[key] = value
        toolbar = ttk.Frame(body)
        toolbar.pack(fill="x", pady=(0, 10))
        self.search_var = tk.StringVar()
        self.category_var = tk.StringVar(value="Все категории")
        ttk.Label(toolbar, text="Поиск:").pack(side="left", padx=(0, 6))
        search = ttk.Entry(toolbar, textvariable=self.search_var, width=30)
        search.pack(side="left", padx=(0, 16))
        ttk.Label(toolbar, text="Категория:").pack(side="left", padx=(0, 6))
        ttk.Combobox(toolbar, textvariable=self.category_var, values=("Все категории", *database.CATEGORIES), state="readonly", width=28).pack(side="left")
        self.search_var.trace_add("write", lambda *_: self.refresh())
        self.category_var.trace_add("write", lambda *_: self.refresh())
        columns = ("id", "name", "category", "author", "price", "quantity", "status")
        self.tree = ttk.Treeview(body, columns=columns, show="headings", selectmode="browse")
        heads = (("id", "ID", 55), ("name", "Название", 230), ("category", "Категория", 175), ("author", "Автор", 190), ("price", "Цена (руб.)", 100), ("quantity", "Количество", 90), ("status", "Статус остатка", 130))
        for key, title, width in heads:
            self.tree.heading(key, text=title)
            self.tree.column(key, width=width, anchor="w" if key in ("name", "category", "author", "status") else "center")
        self.tree.tag_configure("low", foreground="#b45309")
        self.tree.tag_configure("empty", foreground="#b91c1c")
        scrollbar = ttk.Scrollbar(body, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="left", fill="y")
        self.empty_label = ttk.Label(body, text="По заданным условиям товары не найдены.")
        actions = ttk.Frame(body)
        actions.pack(fill="x", pady=(12, 0))
        ttk.Button(actions, text="Добавить товар", command=self.add).pack(side="left")
        ttk.Button(actions, text="Редактировать", command=self.edit).pack(side="left", padx=8)
        ttk.Button(actions, text="Удалить", command=self.delete).pack(side="left")
        self.tree.bind("<Double-1>", lambda _event: self.edit())

    def refresh(self):
        try:
            products = database.get_products(self.search_var.get(), self.category_var.get())
            stats = database.get_statistics()
        except database.sqlite3.Error as exc:
            messagebox.showerror("Ошибка базы данных", f"Не удалось загрузить товары:\n{exc}", parent=self)
            return
        for key, label in self.stat_labels.items():
            label.configure(text=str(stats[key]))
        self.tree.delete(*self.tree.get_children())
        for product in products:
            pid, name, category, author, price, quantity = product
            status = database.stock_status(quantity)
            tag = "empty" if quantity == 0 else "low" if quantity <= 5 else ""
            self.tree.insert("", "end", values=(pid, name, category, author or "—", f"{price:.2f}", quantity, status), tags=(tag,))
        if products:
            self.empty_label.pack_forget()
        else:
            self.empty_label.pack(anchor="center", pady=8)

    def _selected(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showinfo("Выберите товар", "Сначала выберите товар в таблице.", parent=self)
            return None
        product_id = self.tree.item(selection[0], "values")[0]
        return next((p for p in database.get_products() if str(p[0]) == str(product_id)), None)

    def add(self):
        ProductDialog(self, self.refresh)

    def edit(self):
        product = self._selected()
        if product:
            ProductDialog(self, self.refresh, product)

    def delete(self):
        product = self._selected()
        if not product:
            return
        if messagebox.askyesno("Удалить товар", f"Удалить «{product[1]}»?", parent=self):
            try:
                database.delete_product(product[0])
            except (ValueError, database.sqlite3.Error) as exc:
                messagebox.showerror("Ошибка удаления", str(exc), parent=self)
            else:
                self.refresh()
