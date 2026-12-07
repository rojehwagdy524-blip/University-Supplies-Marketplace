# 🎓 University Supplies Marketplace (UniMarket)

A complete web marketplace where university students **buy and sell university supplies** — textbooks, notebooks and stationery, calculators, laptops and accessories, lab coats and lab equipment, engineering tools, art and design supplies, graduation supplies and more.

Built with **Flask + SQLite + SQLAlchemy** on the back end and **HTML, CSS, JavaScript, Bootstrap 5 and Font Awesome** on the front end. Bootstrap and Font Awesome are included in the project, so it **runs fully offline** on a laptop.

![Homepage](docs/screenshots/01_homepage.png)

---

## ✨ Features

**Students**
- Register, log in and log out (passwords are hashed, sessions are secure)
- Browse all products, search by name, filter by category, price and condition, sort by price or newest
- Product details page with images, price, condition and seller information
- Sell items: add name, description, price, category, condition, quantity and an image
- Edit and delete your own listings
- Shopping cart: add, remove, change quantity, automatic total
- Checkout with delivery/contact info, **Cash on Delivery** or **Campus Meet-up** (no real payment)
- Order confirmation page, order history and order status tracking (Pending → Confirmed → Completed / Cancelled)
- Cancel your own order while it is still Pending
- Student dashboard: personal info, edit profile, change password, my listings, purchased items, my sales

**Admin**
- Dashboard with totals (students, products, orders, completed sales) and orders by status
- Manage users (activate/deactivate, change role)
- Manage products (feature, edit, remove inappropriate listings, restore)
- Manage categories (add, edit, delete)
- View and update orders

**Security**
- Password hashing (Werkzeug)
- CSRF token on every form
- Server-side validation of every input
- Role-based permissions (student / admin) and ownership checks — students cannot change other students' products, carts or orders
- Secure image uploads (extension + file signature check, 3 MB limit, random file names)
- SQL-injection protection through SQLAlchemy parameterised queries
- Friendly error pages (400, 403, 404, 413, 500)

---

## 🧰 Technologies

| Layer | Technology |
|---|---|
| Back end | Python 3, Flask |
| Database | SQLite (`database/marketplace.db`) |
| ORM | SQLAlchemy via Flask-SQLAlchemy |
| Front end | HTML5, CSS3, JavaScript, Bootstrap 5 |
| Icons | Font Awesome |

---

## ✅ Prerequisites

- **Python 3.9 or newer** — check with `python --version` (or `python3 --version`)
- **pip** (comes with Python)

---

## 🚀 Installation & running

### 1. Get the project
Unzip `TeamID_UniversitySuppliesMarketplace.zip` **or** clone the repository:
```bash
git clone https://github.com/<your-account>/<repo-name>.git
cd <repo-name>
```

### 2. (Recommended) Create a virtual environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Initialise the database and insert sample data
The project already includes `database/marketplace.db` with sample data, so this step is optional.
To reset the database to the original sample data at any time:
```bash
python seed.py
```
This drops all tables, recreates them and inserts 1 admin, 6 students, 9 categories, 26 products, 7 orders and 2 carts.
(If the database file is deleted, tables are also created automatically on start-up — then run `python seed.py` to add the sample data.)

### 5. Run the application
```bash
python run.py
```

### 6. Open the website
👉 **http://127.0.0.1:5000**

Stop the server with `Ctrl + C`.

---

## 🔑 Test accounts

| Role | Email | Password |
|---|---|---|
| **Admin** | `admin@unimarket.edu` | `Admin@123` |
| Student | `sara.ahmed@student.edu` | `Student@123` |
| Student | `omar.hassan@student.edu` | `Student@123` |
| Student | `mariam.youssef@student.edu` | `Student@123` |
| Student | `youssef.ibrahim@student.edu` | `Student@123` |
| Student | `nour.khaled@student.edu` | `Student@123` |
| Student | `laila.mostafa@student.edu` | `Student@123` |

Tip for a live demo: log in as **Sara** (she already has items in her cart), place an order, then log in as **admin** and move the order from Pending → Confirmed → Completed.

---

## 📁 Project structure

```
UniversitySuppliesMarketplace/
├── run.py                  # Start the web server
├── seed.py                 # Reset database + insert sample data
├── config.py               # Settings (database path, uploads, sessions)
├── requirements.txt        # Python dependencies
├── README.md
├── app/                    # Flask application
│   ├── __init__.py         # App factory, security hooks, error pages
│   ├── extensions.py       # SQLAlchemy instance
│   ├── models.py           # Database models (7 tables)
│   ├── utils.py            # Auth decorators, CSRF, validation, uploads
│   ├── routes/             # Blueprints (controllers)
│   │   ├── main.py         # Homepage
│   │   ├── auth.py         # Register / login / logout
│   │   ├── products.py     # Marketplace, details, sell, edit, delete
│   │   ├── cart.py         # Shopping cart
│   │   ├── orders.py       # Checkout, confirmation, tracking, cancel
│   │   ├── dashboard.py    # Student dashboard + profile
│   │   └── admin.py        # Admin dashboard and management
│   ├── templates/          # Jinja2 HTML pages
│   │   ├── base.html, index.html, cart.html, checkout.html, error.html
│   │   ├── auth/ products/ orders/ dashboard/ admin/ partials/
│   └── static/
│       ├── css/style.css   # Custom design
│       ├── js/main.js      # Front-end behaviour
│       ├── img/            # Favicon, placeholder
│       ├── uploads/        # Product images (uploaded files go here)
│       └── vendor/         # Bootstrap 5 + Font Awesome (offline)
├── database/
│   └── marketplace.db      # SQLite database with sample data
└── docs/
    ├── University_Supplies_Marketplace_Report.pdf
    ├── ERD.png  (+ erd.dot source)
    ├── Flowchart.png  (+ flowchart.dot source)
    └── screenshots/        # Screenshots of every main page
```

---

## 🗄️ Database

Tables: `users`, `categories`, `products`, `carts`, `cart_items`, `orders`, `order_items` — with primary keys, foreign keys, unique and check constraints and timestamps. See `docs/ERD.png`.

## 🛠️ Troubleshooting

- **`python` not found** → try `python3` (macOS/Linux) or `py` (Windows).
- **Port 5000 already in use** (common on macOS) → `PORT=5050 python run.py` (Windows PowerShell: `$env:PORT=5050; python run.py`) and open http://127.0.0.1:5050
- **Want a clean database** → `python seed.py`

## 👥 Team

Team number, members and student IDs: _to be completed by the team_ (see the report cover page and Contribution section).
