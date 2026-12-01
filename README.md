# Grafit — Inventory Management

Grafit is a simple desktop application for managing books and stationery inventory in a small store. Product records are stored locally in SQLite and remain available between application launches.

## Screenshots

The following screenshots show the application interface and its main workflows:

![Grafit application screenshot 1](screenshots/screenshot_01.png)

![Grafit application screenshot 2](screenshots/screenshot_02.png)

![Grafit application screenshot 3](screenshots/screenshot_03.png)

![Grafit application screenshot 4](screenshots/screenshot_04.png)

![Grafit application screenshot 5](screenshots/screenshot_05.png)

## Technology stack

- **Language:** Python 3.11+
- **GUI:** Tkinter and ttk
- **Database:** SQLite via Python's built-in `sqlite3` module
- **Tests:** `unittest`
- **Dependencies:** Python standard library only; no third-party packages are required

## Features

- Browse, add, edit, and delete products.
- Search product names without case sensitivity and filter by category.
- View catalog count, total stock, and low-stock count.
- Automatically assign stock labels: “Out of stock” (0), “Low” (1–5), and “In stock” (more than 5).
- Create the database automatically and add 12 sample products when the database is empty.
- Validate product names, prices, and quantities before saving.

## Project structure

```text
grafit_inventory/
├── main.py
├── database.py
├── interface.py
├── requirements.txt
├── README.md
├── README_RUS.md
├── screenshots/
│   ├── screenshot_01.png
│   ├── screenshot_02.png
│   ├── screenshot_03.png
│   ├── screenshot_04.png
│   └── screenshot_05.png
└── tests/
    └── test_database.py
```

The `grafit.db` SQLite database is created automatically next to the application files on first launch. Its `products` table contains `id`, `name`, `category`, `author`, `price`, and `quantity` fields.

## Requirements

- Python 3.11 or newer.
- Tkinter available in the Python installation. Some Linux distributions package Tkinter separately.

No internet connection or third-party Python packages are required.

## Run the application

From the project directory, run:

```bash
python3 main.py
```

On Windows, you can use:

```powershell
py main.py
```

## Run tests

Run the database tests from the project directory:

```bash
python3 -m unittest discover -s tests -v
```

Tests use a temporary database and do not modify the application's `grafit.db` file.

## Basic usage

Use the search field and category selector together to find products. Select a row to edit or delete it; double-clicking a row also opens the edit dialog. Use **Add product** to create an inventory entry. Deletion asks for confirmation, and invalid values are reported with an error message.
