# 📦 StockFlow – Inventory Management System

A modern, web-based Inventory Management System built with Django to simplify inventory operations, manage stock, track purchases and sales, and monitor business activities.

---

## 🌟 Project Overview

StockFlow is a web-based application designed to help businesses manage their inventory efficiently. It provides a centralized platform to manage products, warehouses, suppliers, customers, purchases, sales, and stock movements.

## ✨ Key Features

### 📊 Dashboard
- Business overview and summary cards.
- Purchase, sales, and available stock value chart.
- Recent stock movements.
- Low-stock alerts and notifications.

### 📦 Product Management
- Add, view, update, and delete products.
- Manage product categories.
- Track product quantities and minimum stock levels.

### 🏢 Warehouse Management
- Manage multiple warehouses.
- Track warehouse-wise stock.
- Monitor stock movements.

### 🛒 Purchase Management
- Create and manage purchase records.
- Track purchase items and amounts.
- Automatically update stock quantities.

### 💰 Sales Management
- Create and manage sales records.
- Generate invoices.
- Automatically update available stock.

### 👥 Business Management
- Supplier management.
- Customer management.
- User authentication and account management.

### 📈 Reports & Monitoring
- Sales reports.
- Purchase reports.
- Stock reports.
- Low-stock reports.
- Activity logs and notifications.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend Programming |
| Django | Web Framework |
| Django REST Framework | API Development |
| HTML5 | Frontend Structure |
| CSS3 | Styling |
| JavaScript | Frontend Functionality |
| Bootstrap 5 | Responsive UI |
| SQLite / PostgreSQL | Database |
| Chart.js | Dashboard Charts |

## 📁 Project Structure

```text
Inventory-management-system/
│
├── accounts/
├── customers/
├── inventory_management/
├── products/
├── reports/
├── suppliers/
├── transactions/
├── warehouses/
├── templates/
├── static/
├── tests/
│
├── manage.py
├── requirements.txt
├── Procfile
├── .env.example
├── .gitignore
└── README.md
```

## ⚙️ Installation & Setup

### 1. Clone the Repository

```text
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Open Project Directory

```text
cd Inventory-management-system
```

### 3. Create Virtual Environment

```text
python -m venv venv
```

### 4. Activate Virtual Environment

**Windows:**

```text
venv\Scripts\activate
```

### 5. Install Dependencies

```text
pip install -r requirements.txt
```

### 6. Configure Environment Variables

Create a `.env` file using `.env.example` as a reference.

Configure your Django secret key, database, and other environment settings.

### 7. Apply Migrations

```text
python manage.py migrate
```

### 8. Create Superuser

```text
python manage.py createsuperuser
```

### 9. Run Development Server

```text
python manage.py runserver
```

Open your browser:

```text
http://127.0.0.1:8000/
```

## 🧪 Run Tests

```text
python manage.py test
```

## 🔐 Security

- Environment-based configuration.
- Django authentication.
- CSRF protection.
- Sensitive files excluded through `.gitignore`.
- Admin login details shared separately for project evaluation.

## 🔑 Admin Login Credentials

For project evaluation, use the following admin account:

- **Username:** ==>> admin
- **Password:** ===>> admin@123

**Admin Login:** Available through the application's login page.

## 🎯 Project Objective

The main objective of StockFlow is to simplify inventory operations, improve stock tracking, reduce manual work, and provide better visibility into business transactions.

## 👨‍💻 Developer

Developed as a learning and practical software development project.

---

⭐ If you find this project interesting, consider giving it a star😊!