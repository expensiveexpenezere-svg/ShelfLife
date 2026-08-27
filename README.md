# 📚 ShelfLife - Library Management System

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![Django](https://img.shields.io/badge/Django-4.x+-092E20.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

**ShelfLife** is a comprehensive, web-based Library Management System built with Django. It streamlines library operations by providing an intuitive interface for managing book inventories, registering members, and tracking book loans with automated, timezone-aware late fee calculations.

---

## ✨ Key Features

- **📖 Inventory Management:** Track books by title, author, category, ISBN, and real-time availability.
- **👥 Member Management:** Automatically generates unique, sequential membership IDs (e.g., `SL0001`) upon registration.
- **🔄 Smart Loan Tracking:** Manages loan statuses (`requested`, `approved`, `returned`, `rejected`, `overdue`, `lost`) with precise due dates and times.
- **💰 Automated Late Fees:** Calculates overdue days and applies a configurable late fee (default: 50.00/day) using timezone-aware logic.
- **🛡️ Custom Authentication:** Dedicated registration, login, and logout workflows with session security controls.
- **🎨 Enhanced Admin Panel:** Integrated with `django-jazzmin` for a modern, responsive, and user-friendly administrative dashboard.
- **📥 Data Import/Export:** Built-in support for importing and exporting library data (CSV/Excel) via `django-import-export`.

---

## 🛠️ Tech Stack

- **Backend:** Python, Django
- **Database:** SQLite (default, easily swappable to PostgreSQL/MySQL)
- **Frontend:** HTML5, CSS3, JavaScript
- **Utilities:** `django-jazzmin`, `django-import-export`

---

## 📂 Project Structure

```text
ShelfLife/
├── core/               # Main project settings, URLs, and custom middleware
├── Library/            # Core app: Models (Book, Member, Loan, Category), Views, Forms
├── accounts/           # Custom authentication views (login/logout)
├── accounts_app/       # User registration and profile management
├── static/             # Project-wide static assets (CSS, JS, images)
├── staticfiles/        # Collected static files for production
├── scripts/            # Utility scripts for debugging static files and templates
├── manage.py           # Django command-line utility
└── db.sqlite3          # Local development database (⚠️ See Security Note)
