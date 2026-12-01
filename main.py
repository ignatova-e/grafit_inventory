"""Точка входа в приложение «Графит»."""
import tkinter as tk
from tkinter import messagebox

import database
from interface import InventoryApp


def main():
    try:
        database.init_db()
    except Exception as exc:
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("Ошибка базы данных", f"Не удалось открыть базу данных:\n{exc}")
        root.destroy()
        return
    app = InventoryApp()
    app.mainloop()


if __name__ == "__main__":
    main()
