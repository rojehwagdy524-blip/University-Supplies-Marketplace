"""Reset the database and insert realistic sample data.

    python seed.py

Creates: 1 admin, 6 students, 9 categories, 26 products, 7 orders and 2 carts.
WARNING: this deletes all existing data in database/marketplace.db.
"""
from datetime import timedelta

from app import create_app
from app.extensions import db
from app.models import utcnow, Cart, CartItem, Category, Order, OrderItem, Product, User

NOW = utcnow()


def ago(days, hours=0):
    return NOW - timedelta(days=days, hours=hours)


CATEGORIES = [
    ("Textbooks", "fa-book", "Course books, reference guides and study manuals."),
    ("Notebooks & Stationery", "fa-pen", "Notebooks, pens, highlighters and desk essentials."),
    ("Calculators", "fa-calculator", "Scientific and graphing calculators for exams."),
    ("Laptops & Accessories", "fa-laptop", "Laptops, chargers, mice, bags and more."),
    ("Lab Coats & Equipment", "fa-flask", "Lab coats, goggles, kits and medical tools."),
    ("Engineering Tools", "fa-compass-drafting", "Drawing sets, multimeters and drafting tools."),
    ("Art & Design Supplies", "fa-palette", "Paints, sketchbooks and model-making kits."),
    ("Graduation Supplies", "fa-graduation-cap", "Gowns, caps, tassels and stoles."),
    ("Other Supplies", "fa-box-open", "Everything else you need for campus life."),
]

USERS = [
    # full_name, email, student_id, university, phone, days_ago
    ("Sara Ahmed", "sara.ahmed@student.edu", "20221045", "Cairo University", "+20 100 123 4567", 60),
    ("Omar Hassan", "omar.hassan@student.edu", "20210387", "Ain Shams University", "+20 111 234 5678", 55),
    ("Mariam Youssef", "mariam.youssef@student.edu", "20230512", "Alexandria University", "+20 122 345 6789", 48),
    ("Youssef Ibrahim", "youssef.ibrahim@student.edu", "20200921", "Helwan University", "+20 101 456 7890", 40),
    ("Nour Khaled", "nour.khaled@student.edu", "20221777", "Mansoura University", "+20 127 567 8901", 30),
    ("Laila Mostafa", "laila.mostafa@student.edu", "20231290", "Cairo University", "+20 106 678 9012", 12),
]

# name, category index, seller index, price, condition, qty, featured, days_ago, image, description
PRODUCTS = [
    ("Calculus: Early Transcendentals, 8th Edition (Stewart)", 0, 0, 450, "Good", 1, True, 20, "p01.png",
     "Used for Calculus I and II. Some pencil notes in chapters 2-4, otherwise clean pages and a solid binding. Includes the student solutions index at the back."),
    ("Campbell Biology, 12th Edition", 0, 2, 520, "Like New", 1, True, 18, "p02.png",
     "Hardcover, bought last semester for General Biology. No highlighting, no torn pages. Perfect for pre-med and science students."),
    ("Principles of Economics, 9th Edition (Mankiw)", 0, 1, 380, "Good", 1, False, 16, "p03.png",
     "Covers micro and macro. Light highlighting in the first five chapters. Great for Faculty of Commerce first-year students."),
    ("Engineering Mechanics: Statics (Hibbeler)", 0, 3, 400, "Fair", 1, False, 14, "p04.png",
     "Some wear on the cover and notes in the margins, but all pages are there. Very helpful worked examples for Statics."),
    ("A4 Spiral Notebooks - Pack of 5 (100 sheets)", 1, 4, 120, "New", 6, False, 3, "p05.png",
     "Brand new, still sealed. Ruled pages with margin, 80 gsm paper. Bought too many for the semester."),
    ("Gel Pens Set - 12 Colours, 0.7 mm", 1, 5, 95, "New", 4, False, 2, "p06.png",
     "Smooth, quick-drying gel pens in 12 colours. Great for colour-coded notes and mind maps."),
    ("Highlighters & Sticky Notes Study Kit", 1, 0, 75, "New", 5, False, 1, "p07.png",
     "6 pastel highlighters, 4 pads of sticky notes and page flags. Everything you need for exam revision."),
    ("Casio fx-991ES Plus Scientific Calculator", 2, 1, 650, "Like New", 1, True, 9, "p08.png",
     "Allowed in most university exams. 417 functions, solar + battery. Comes with the original hard cover."),
    ("TI-84 Plus Graphing Calculator", 2, 3, 2800, "Good", 1, False, 22, "p09.png",
     "Works perfectly, minor scratches on the screen cover. Ideal for statistics, engineering and calculus courses."),
    ("Lenovo IdeaPad 5 - Ryzen 5, 16 GB RAM, 512 GB SSD", 3, 3, 21500, "Good", 1, True, 7, "p10.png",
     "14-inch FHD screen, battery lasts around 7 hours. Used for two years of programming coursework. Includes original charger. Freshly reset."),
    ("Wireless Mouse with USB Receiver", 3, 4, 250, "Like New", 2, False, 5, "p11.png",
     "Compact and quiet wireless mouse, 12-month battery life. Works with Windows, macOS and Linux."),
    ("65 W USB-C Laptop Charger", 3, 5, 450, "New", 1, False, 4, "p12.png",
     "Universal USB-C PD charger, compatible with most modern laptops and phones. Unused spare."),
    ("Laptop Backpack 15.6\" - Water-resistant", 3, 2, 600, "Like New", 1, True, 11, "p13.png",
     "Padded laptop compartment, USB charging port and plenty of pockets for books. Used for one semester."),
    ("White Lab Coat - Size M (100% Cotton)", 4, 2, 280, "Like New", 2, True, 13, "p14.png",
     "Long-sleeve lab coat with three pockets. Washed and ironed. Required for chemistry and biology labs."),
    ("Anti-fog Safety Goggles", 4, 5, 90, "New", 5, False, 6, "p15.png",
     "Clear polycarbonate goggles with adjustable strap. Meets lab safety requirements."),
    ("Dissection Kit - 12 pcs Stainless Steel", 4, 0, 350, "Good", 1, False, 25, "p16.png",
     "Complete kit for anatomy and zoology labs: scalpels, scissors, forceps and probes in a zip case."),
    ("Stethoscope - Classic Dual Head", 4, 4, 3200, "Like New", 1, True, 8, "p17.png",
     "Excellent acoustic quality, used during one clinical rotation. Includes spare ear tips and diaphragm."),
    ("Technical Drawing Set with Compass", 5, 1, 320, "Good", 1, False, 19, "p18.png",
     "Precision compass, dividers, lead holder and accessories in a hard case. Great for engineering drawing courses."),
    ("Digital Multimeter UT33D", 5, 3, 380, "Like New", 1, False, 10, "p19.png",
     "Measures voltage, current, resistance and continuity. Used in Circuits I lab. Test leads included."),
    ("T-Square & Set Squares (60 cm)", 5, 1, 210, "Good", 2, False, 15, "p20.png",
     "Acrylic T-square with 45 and 30/60 set squares. Perfect for architecture and engineering drafting."),
    ("Watercolour Paint Set - 24 Half Pans", 6, 5, 540, "Like New", 1, True, 3, "p21.png",
     "Professional student-grade watercolours with a travel brush. Most pans barely used."),
    ("A3 Sketchbook + Graphite Pencils Set", 6, 2, 160, "New", 3, False, 2, "p22.png",
     "A3 150 gsm sketchbook and 12 graphite pencils (6H-8B). Ideal for design foundation courses."),
    ("Architecture Model Kit - Foam Boards & Cutter", 6, 4, 300, "New", 2, False, 1, "p23.png",
     "5 foam boards, precision cutter, cutting mat and glue. Everything for your first model submission."),
    ("Graduation Gown & Cap - Black, Size L", 7, 0, 750, "Like New", 1, True, 6, "p24.png",
     "Worn once for the graduation ceremony. Dry cleaned. Cap fits most head sizes."),
    ("Graduation Tassel & Stole Set", 7, 5, 180, "New", 4, False, 4, "p25.png",
     "Gold tassel with year charm and a satin stole. Great for graduation photos."),
    ("LED Desk Lamp with USB Port", 8, 1, 330, "Like New", 1, False, 12, "p26.png",
     "Three brightness levels and adjustable arm, perfect for late-night studying. USB port for charging your phone."),
]

# buyer index, status, days_ago, [(product index, qty)], payment, city, address
ORDERS = [
    (1, "Completed", 17, [(1, 1)], 0, "Cairo", "Ain Shams University, Faculty of Science main gate"),
    (0, "Completed", 15, [(8, 1), (19, 1)], 1, "Giza", "Cairo University, Faculty of Engineering, Building A"),
    (4, "Confirmed", 9, [(15, 1), (2, 1)], 0, "Mansoura", "12 El-Gomhoria St., Mansoura"),
    (2, "Pending", 4, [(9, 1)], 0, "Alexandria", "Alexandria University, Faculty of Medicine"),
    (3, "Pending", 2, [(4, 2), (6, 1)], 1, "Cairo", "Helwan University library entrance"),
    (5, "Cancelled", 6, [(23, 1)], 0, "Giza", "Cairo University main gate"),
    (0, "Confirmed", 1, [(10, 1), (20, 1)], 0, "Giza", "Cairo University, Faculty of Engineering, Building A"),
]

CARTS = [
    (0, [(13, 1), (11, 1)]),  # Sara has items waiting in her cart
    (2, [(4, 1)]),
]


def seed():
    app = create_app()
    with app.app_context():
        db.drop_all()
        db.create_all()

        admin = User(full_name="Marketplace Admin", email="admin@unimarket.edu", role="admin",
                     university="UniMarket Administration", phone="+20 100 000 0000",
                     created_at=ago(90), updated_at=ago(90))
        admin.set_password("Admin@123")
        db.session.add(admin)

        users = []
        for name, email, sid, uni, phone, days in USERS:
            u = User(full_name=name, email=email, student_id=sid, university=uni, phone=phone,
                     role="student", created_at=ago(days), updated_at=ago(days))
            u.set_password("Student@123")
            db.session.add(u)
            users.append(u)

        cats = []
        for name, icon, desc in CATEGORIES:
            c = Category(name=name, slug=name.lower().replace(" & ", "-").replace(" ", "-"),
                         icon=icon, description=desc, created_at=ago(90))
            db.session.add(c)
            cats.append(c)
        db.session.commit()

        products = []
        for i, (name, ci, si, price, cond, qty, feat, days, img, desc) in enumerate(PRODUCTS):
            p = Product(name=name, description=desc, price=price, condition=cond, quantity=qty,
                        is_featured=feat, image=img, seller_id=users[si].id, category_id=cats[ci].id,
                        created_at=ago(days, i), updated_at=ago(days, i))
            db.session.add(p)
            products.append(p)
        db.session.commit()

        payments = ["Cash on Delivery", "Campus Meet-up (Pay in Person)"]
        for bi, status, days, lines, pay, city, address in ORDERS:
            buyer = users[bi]
            total = sum(products[pi].price * q for pi, q in lines)
            order = Order(buyer_id=buyer.id, full_name=buyer.full_name, phone=buyer.phone,
                          address=address, city=city, payment_method=payments[pay],
                          total_amount=total, status=status, created_at=ago(days), updated_at=ago(max(days - 1, 0)))
            db.session.add(order)
            db.session.flush()
            for pi, q in lines:
                p = products[pi]
                db.session.add(OrderItem(order_id=order.id, product_id=p.id, product_name=p.name,
                                         unit_price=p.price, quantity=q))
                if status != "Cancelled":
                    p.quantity -= q
        db.session.commit()

        for ui, lines in CARTS:
            cart = Cart(user_id=users[ui].id)
            db.session.add(cart)
            db.session.flush()
            for pi, q in lines:
                db.session.add(CartItem(cart_id=cart.id, product_id=products[pi].id, quantity=q))
        db.session.commit()

        print("Database seeded:")
        print(f"  users      : {User.query.count()} (1 admin + {len(users)} students)")
        print(f"  categories : {Category.query.count()}")
        print(f"  products   : {Product.query.count()}")
        print(f"  orders     : {Order.query.count()}")
        print("Admin login  : admin@unimarket.edu / Admin@123")
        print("Student login: sara.ahmed@student.edu / Student@123")


if __name__ == "__main__":
    seed()
