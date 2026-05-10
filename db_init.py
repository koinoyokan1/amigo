from db import get_connection


def initialize_database():

    conn = get_connection()

    cur = conn.cursor()

    # =========================================
    # CLIENTS
    # =========================================

    cur.execute("""
    CREATE TABLE IF NOT EXISTS clients (
        id SERIAL PRIMARY KEY,
        name VARCHAR(255) NOT NULL,
        phone VARCHAR(50),
        email VARCHAR(255),
        address TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # =========================================
    # CONSULTANTS
    # =========================================

    cur.execute("""
    CREATE TABLE IF NOT EXISTS consultants (
        id SERIAL PRIMARY KEY,
        name VARCHAR(255) NOT NULL,
        phone VARCHAR(50),
        email VARCHAR(255),
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # =========================================
    # VENDORS
    # =========================================

    cur.execute("""
    CREATE TABLE IF NOT EXISTS vendors (
        id SERIAL PRIMARY KEY,
        name VARCHAR(255) NOT NULL,
        phone VARCHAR(50),
        email VARCHAR(255),
        address TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # =========================================
    # ORDERS
    # =========================================

    cur.execute("""
    CREATE TABLE IF NOT EXISTS orders (
        id SERIAL PRIMARY KEY,

        client_id INTEGER REFERENCES clients(id),

        vendor_id INTEGER REFERENCES vendors(id),

        order_name VARCHAR(255) NOT NULL,

        description TEXT,

        total_amount NUMERIC(12,2) NOT NULL,

        order_date DATE DEFAULT CURRENT_DATE,

        status VARCHAR(50) DEFAULT 'ACTIVE'
    )
    """)

    # =========================================
    # INVOICES
    # =========================================

    cur.execute("""
    CREATE TABLE IF NOT EXISTS invoices (
        id SERIAL PRIMARY KEY,

        order_id INTEGER REFERENCES orders(id),

        invoice_number VARCHAR(100) UNIQUE NOT NULL,

        invoice_amount NUMERIC(12,2) NOT NULL,

        invoice_date DATE DEFAULT CURRENT_DATE,

        due_date DATE,

        status VARCHAR(50) DEFAULT 'PENDING'
    )
    """)

    # =========================================
    # CERTIFICATE OF PAYMENT
    # =========================================

    cur.execute("""
    CREATE TABLE IF NOT EXISTS certificates_of_payment (
        id SERIAL PRIMARY KEY,

        invoice_id INTEGER REFERENCES invoices(id),

        consultant_id INTEGER REFERENCES consultants(id),

        approval_date DATE DEFAULT CURRENT_DATE,

        approved_amount NUMERIC(12,2),

        remarks TEXT
    )
    """)

    conn.commit()

    # =========================================
    # DEFAULT CONSULTANT
    # =========================================

    cur.execute("""
        SELECT id
        FROM consultants
        WHERE id = 1
    """)

    consultant_exists = cur.fetchone()

    if not consultant_exists:

        cur.execute("""
            INSERT INTO consultants(
                id,
                name,
                phone,
                email
            )
            VALUES (
                1,
                'Default Consultant',
                '',
                'consultant@example.com'
            )
        """)

    conn.commit()

    cur.close()
    conn.close()

    print("Tables created successfully")