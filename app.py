from flask import Flask
from flask import render_template
from flask import request
from flask import redirect

from db import get_connection
from db_init import initialize_database


app = Flask(__name__)

initialize_database()


@app.route("/about")
def about():
    return render_template("about.html")

@app.route("/")
def home():

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT COUNT(*) FROM clients")
    client_count = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM vendors")
    vendor_count = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM orders")
    order_count = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM invoices")
    invoice_count = cur.fetchone()[0]

    cur.close()
    conn.close()

    return render_template(
        "index.html",
        client_count=client_count,
        vendor_count=vendor_count,
        order_count=order_count,
        invoice_count=invoice_count
    )

# =====================================================
# ADD CLIENT
# =====================================================

@app.route("/add-client", methods=["GET", "POST"])
def add_client():

    if request.method == "POST":

        name = request.form["name"]
        phone = request.form["phone"]
        email = request.form["email"]
        address = request.form["address"]

        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            INSERT INTO clients(
                name,
                phone,
                email,
                address
            )
            VALUES (%s, %s, %s, %s)
        """, (
            name,
            phone,
            email,
            address
        ))

        conn.commit()

        cur.close()
        conn.close()

        return redirect("/")

    return render_template("add_client.html")


# =====================================================
# ADD VENDOR
# =====================================================

@app.route("/add-vendor", methods=["GET", "POST"])
def add_vendor():

    if request.method == "POST":

        name = request.form["name"]
        phone = request.form["phone"]
        email = request.form["email"]
        address = request.form["address"]

        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            INSERT INTO vendors(
                name,
                phone,
                email,
                address
            )
            VALUES (%s, %s, %s, %s)
        """, (
            name,
            phone,
            email,
            address
        ))

        conn.commit()

        cur.close()
        conn.close()

        return redirect("/")

    return render_template("add_vendor.html")


# =====================================================
# MASTER REPORT
# =====================================================

# =====================================================
# MASTER REPORT
# =====================================================

# =====================================================
# MASTER REPORT
# =====================================================

@app.route("/master-report", methods=["GET", "POST"])
def master_report():

    conn = get_connection()
    cur = conn.cursor()

    # =========================================
    # FETCH CLIENTS FOR DROPDOWN
    # =========================================

    cur.execute("""
        SELECT
            id,
            name
        FROM clients
        ORDER BY name
    """)

    clients = cur.fetchall()

    rows = []

    selected_client_id = None

    # =========================================
    # GENERATE REPORT
    # =========================================

    if request.method == "POST":

        selected_client_id = request.form["client_id"]

        cur.execute("""
            SELECT

                v.name AS vendor_name,

                COALESCE(
                    SUM(DISTINCT o.total_amount),
                    0
                ) AS total_order_amount,

                COALESCE(
                    SUM(i.invoice_amount),
                    0
                ) AS total_invoice_amount,

                COALESCE(
                    SUM(cop.approved_amount),
                    0
                ) AS total_cop_amount

            FROM orders o

            JOIN vendors v
                ON o.vendor_id = v.id

            LEFT JOIN invoices i
                ON o.id = i.order_id

            LEFT JOIN certificates_of_payment cop
                ON i.id = cop.invoice_id

            WHERE o.client_id = %s

            GROUP BY v.name

            ORDER BY v.name
        """, (selected_client_id,))

        rows = cur.fetchall()

    cur.close()
    conn.close()

    return render_template(
        "master_report.html",
        clients=clients,
        rows=rows,
        selected_client_id=selected_client_id
    )


# =====================================================
# CLEAR DATABASE
# =====================================================

@app.route("/clear-data")
def clear_data():

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        TRUNCATE TABLE
            certificates_of_payment,
            invoices,
            orders,
            vendors,
            clients,
            consultants
        RESTART IDENTITY CASCADE
    """)

    conn.commit()

    cur.close()
    conn.close()

    return redirect("/")

# =====================================================
# ADD ORDER
# =====================================================

@app.route("/add-order", methods=["GET", "POST"])
def add_order():

    conn = get_connection()
    cur = conn.cursor()

    # Get clients
    cur.execute("""
        SELECT id, name
        FROM clients
        ORDER BY name
    """)

    clients = cur.fetchall()

    # Get vendors
    cur.execute("""
        SELECT id, name
        FROM vendors
        ORDER BY name
    """)

    vendors = cur.fetchall()

    if request.method == "POST":

        client_id = request.form["client_id"]

        vendor_id = request.form["vendor_id"]

        order_name = request.form["order_name"]

        description = request.form["description"]

        total_amount = request.form["total_amount"]

        cur.execute("""
            INSERT INTO orders(
                client_id,
                vendor_id,
                order_name,
                description,
                total_amount
            )
            VALUES (%s, %s, %s, %s, %s)
        """, (
            client_id,
            vendor_id,
            order_name,
            description,
            total_amount
        ))

        conn.commit()

        cur.close()
        conn.close()

        return redirect("/")

    cur.close()
    conn.close()

    return render_template(
        "add_order.html",
        clients=clients,
        vendors=vendors
    )

# =====================================================
# ADD INVOICE
# =====================================================

# =====================================================
# VIEW CLIENTS
# =====================================================

# =====================================================
# VIEW VENDORS
# =====================================================

@app.route("/vendors")
def view_vendors():

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT
            id,
            name,
            phone,
            email
        FROM vendors
        ORDER BY id
    """)

    rows = cur.fetchall()

    cur.close()
    conn.close()

    return render_template(
        "vendors.html",
        rows=rows
    )

# =====================================================
# VIEW ORDERS
# =====================================================

@app.route("/orders")
def view_orders():

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT
            o.id,
            c.name,
            v.name,
            o.order_name,
            o.total_amount,
            o.status

        FROM orders o

        JOIN clients c
            ON o.client_id = c.id

        JOIN vendors v
            ON o.vendor_id = v.id

        ORDER BY o.id
    """)

    rows = cur.fetchall()

    cur.close()
    conn.close()

    return render_template(
        "orders.html",
        rows=rows
    )

# =====================================================
# VIEW COPS
# =====================================================

# =====================================================
# VIEW COPS
# =====================================================

# =====================================================
# VIEW COPS PER ORDER
# =====================================================

@app.route("/cops")
def view_cops():

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT
            v.name AS vendor_name,

            o.order_name,

            COUNT(DISTINCT i.id) AS invoice_count,

            COALESCE(SUM(i.invoice_amount), 0)
                AS total_invoice_amount,

            COALESCE(SUM(cop.approved_amount), 0)
                AS total_cop_amount

        FROM orders o

        JOIN vendors v
            ON o.vendor_id = v.id

        LEFT JOIN invoices i
            ON o.id = i.order_id

        LEFT JOIN certificates_of_payment cop
            ON i.id = cop.invoice_id

        GROUP BY
            v.name,
            o.order_name

        ORDER BY
            v.name,
            o.order_name
    """)

    rows = cur.fetchall()

    cur.close()
    conn.close()

    return render_template(
        "cops.html",
        rows=rows
    )

# =====================================================
# CLIENT REPORT
# =====================================================
# =====================================================
# VIEW INVOICES
# =====================================================

@app.route("/invoices")
def view_invoices():

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT
            i.id,

            v.name AS vendor_name,

            o.order_name,

            i.invoice_number,

            i.invoice_amount,

            i.invoice_date,

            i.status

        FROM invoices i

        JOIN orders o
            ON i.order_id = o.id

        JOIN vendors v
            ON o.vendor_id = v.id

        ORDER BY i.id
    """)

    rows = cur.fetchall()

    cur.close()
    conn.close()

    return render_template(
        "invoices.html",
        rows=rows
    )
@app.route("/client-report/<int:client_id>")
def client_report(client_id):

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT
            c.name,
            v.name,
            o.order_name,
            o.total_amount,
            i.invoice_number,
            i.invoice_amount,
            cop.approved_amount,
            cop.approval_date

        FROM orders o

        JOIN clients c
            ON o.client_id = c.id

        JOIN vendors v
            ON o.vendor_id = v.id

        LEFT JOIN invoices i
            ON o.id = i.order_id

        LEFT JOIN certificates_of_payment cop
            ON i.id = cop.invoice_id

        WHERE c.id = %s

        ORDER BY o.id
    """, (client_id,))

    rows = cur.fetchall()

    cur.close()
    conn.close()

    return render_template(
        "client_report.html",
        rows=rows
    )
@app.route("/clients")
def view_clients():

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT
            id,
            name,
            phone,
            email
        FROM clients
        ORDER BY id
    """)

    rows = cur.fetchall()

    cur.close()
    conn.close()

    return render_template(
        "clients.html",
        rows=rows
    )

@app.route("/add-invoice", methods=["GET", "POST"])
def add_invoice():

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
                SELECT o.id,
                       o.order_name,
                       c.name AS client_name,
                       v.name AS vendor_name
                FROM orders o

                         JOIN clients c
                              ON o.client_id = c.id

                         JOIN vendors v
                              ON o.vendor_id = v.id

                ORDER BY o.id
                """)

    orders = cur.fetchall()

    if request.method == "POST":

        order_id = request.form["order_id"]

        invoice_number = request.form["invoice_number"]

        invoice_amount = request.form["invoice_amount"]

        due_date = request.form["due_date"]

        cur.execute("""
            INSERT INTO invoices(
                order_id,
                invoice_number,
                invoice_amount,
                due_date
            )
            VALUES (%s, %s, %s, %s)
        """, (
            order_id,
            invoice_number,
            invoice_amount,
            due_date
        ))

        conn.commit()

        cur.close()
        conn.close()

        return redirect("/")

    cur.close()
    conn.close()

    return render_template(
        "add_invoice.html",
        orders=orders
    )

# =====================================================
# CREATE CERTIFICATE OF PAYMENT
# =====================================================

@app.route("/create-cop", methods=["GET", "POST"])
def create_cop():

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
                SELECT i.id,
                       i.invoice_number,
                       o.order_name,
                       v.name AS vendor_name

                FROM invoices i

                         JOIN orders o
                              ON i.order_id = o.id

                         JOIN vendors v
                              ON o.vendor_id = v.id

                ORDER BY i.id
                """)

    invoices = cur.fetchall()

    if request.method == "POST":

        invoice_id = request.form["invoice_id"]

        consultant_id = 1

        approved_amount = request.form["approved_amount"]

        remarks = request.form["remarks"]

        cur.execute("""
            INSERT INTO certificates_of_payment(
                invoice_id,
                consultant_id,
                approved_amount,
                remarks
            )
            VALUES (%s, %s, %s, %s)
        """, (
            invoice_id,
            consultant_id,
            approved_amount,
            remarks
        ))

        conn.commit()

        cur.close()
        conn.close()

        return redirect("/")

    cur.close()
    conn.close()

    return render_template(
        "create_cop.html",
        invoices=invoices
    )

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )