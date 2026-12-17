<<<<<<< HEAD

import sqlite3
from pathlib import Path

# Locate the main project folder
BASE_DIR = Path(__file__).resolve().parent.parent

# Database file location
DB_PATH = BASE_DIR / "salon.db"

# Connect to the database
connection = sqlite3.connect(DB_PATH)

# Enable foreign key relationships
connection.execute("PRAGMA foreign_keys = ON")

cursor = connection.cursor()


# =====================================
# 1. CUSTOMERS TABLE
# =====================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS customers (
    customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    phone TEXT NOT NULL,
    password_hash TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")


# =====================================
# 2. SERVICES TABLE
# =====================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS services (
    service_id INTEGER PRIMARY KEY AUTOINCREMENT,
    service_name TEXT UNIQUE NOT NULL,
    description TEXT,
    price REAL NOT NULL,
    duration_minutes INTEGER NOT NULL,
    is_active INTEGER DEFAULT 1
)
""")


# =====================================
# 3. STYLISTS TABLE
# =====================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS stylists (
    stylist_id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    specialization TEXT,
    phone TEXT,
    is_active INTEGER DEFAULT 1
)
""")


# =====================================
# 4. APPOINTMENTS TABLE
# =====================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS appointments (
    appointment_id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL,
    service_id INTEGER NOT NULL,
    stylist_id INTEGER,
    appointment_date TEXT NOT NULL,
    appointment_time TEXT NOT NULL,
    notes TEXT,
    status TEXT DEFAULT 'Pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (customer_id)
        REFERENCES customers(customer_id),

    FOREIGN KEY (service_id)
        REFERENCES services(service_id),

    FOREIGN KEY (stylist_id)
        REFERENCES stylists(stylist_id)
)
""")


# Prevent two appointments for the same stylist
# at the same date and time.
cursor.execute("""
CREATE UNIQUE INDEX IF NOT EXISTS unique_stylist_booking
ON appointments (stylist_id, appointment_date, appointment_time)
WHERE stylist_id IS NOT NULL
""")


# =====================================
# 5. REVIEWS TABLE
# =====================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS reviews (
    review_id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL,
    appointment_id INTEGER UNIQUE,
    rating INTEGER NOT NULL CHECK (rating BETWEEN 1 AND 5),
    comment TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (customer_id)
        REFERENCES customers(customer_id),

    FOREIGN KEY (appointment_id)
        REFERENCES appointments(appointment_id)
)
""")


# =====================================
# 6. ENQUIRIES TABLE
# =====================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS enquiries (
    enquiry_id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER,
    customer_name TEXT NOT NULL,
    email TEXT NOT NULL,
    subject TEXT NOT NULL,
    message TEXT NOT NULL,
    status TEXT DEFAULT 'Unanswered',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (customer_id)
        REFERENCES customers(customer_id)
)
""")


# =====================================
# INSERT INITIAL SALON SERVICES
# =====================================

services = [
    ("Hair Styling", "Professional hair styling", 2000, 60),
    ("Hair Treatment", "Hair care and treatment", 3500, 90),
    ("Manicure", "Nail care and manicure", 1000, 45),
    ("Pedicure", "Professional pedicure", 1500, 60),
    ("Facial Treatment", "Facial and skincare treatment", 2500, 60),
    ("Makeup", "Professional makeup application", 3000, 90)
]

cursor.executemany("""
INSERT OR IGNORE INTO services
(service_name, description, price, duration_minutes)
VALUES (?, ?, ?, ?)
""", services)


# =====================================
# INSERT INITIAL STYLISTS
# =====================================

stylists = [
    ("Stylist 1", "Hair Styling", None),
    ("Stylist 2", "Nail Care", None),
    ("Stylist 3", "Beauty Treatments", None)
]

cursor.executemany("""
INSERT INTO stylists (full_name, specialization, phone)
SELECT ?, ?, ?
WHERE NOT EXISTS (
    SELECT 1 FROM stylists WHERE full_name = ?
)
""", [(*stylist, stylist[0]) for stylist in stylists])


# Save changes
connection.commit()

print("Salon database setup completed successfully!")
print("Six database tables have been created.")
print("Initial services and stylists have been added.")

connection.close()
=======

import sqlite3
from pathlib import Path

# Locate the main project folder
BASE_DIR = Path(__file__).resolve().parent.parent

# Database file location
DB_PATH = BASE_DIR / "salon.db"

# Connect to the database
connection = sqlite3.connect(DB_PATH)

# Enable foreign key relationships
connection.execute("PRAGMA foreign_keys = ON")

cursor = connection.cursor()


# =====================================
# 1. CUSTOMERS TABLE
# =====================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS customers (
    customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    phone TEXT NOT NULL,
    password_hash TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")


# =====================================
# 2. SERVICES TABLE
# =====================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS services (
    service_id INTEGER PRIMARY KEY AUTOINCREMENT,
    service_name TEXT UNIQUE NOT NULL,
    description TEXT,
    price REAL NOT NULL,
    duration_minutes INTEGER NOT NULL,
    is_active INTEGER DEFAULT 1
)
""")


# =====================================
# 3. STYLISTS TABLE
# =====================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS stylists (
    stylist_id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    specialization TEXT,
    phone TEXT,
    is_active INTEGER DEFAULT 1
)
""")


# =====================================
# 4. APPOINTMENTS TABLE
# =====================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS appointments (
    appointment_id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL,
    service_id INTEGER NOT NULL,
    stylist_id INTEGER,
    appointment_date TEXT NOT NULL,
    appointment_time TEXT NOT NULL,
    notes TEXT,
    status TEXT DEFAULT 'Pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (customer_id)
        REFERENCES customers(customer_id),

    FOREIGN KEY (service_id)
        REFERENCES services(service_id),

    FOREIGN KEY (stylist_id)
        REFERENCES stylists(stylist_id)
)
""")


# Prevent two appointments for the same stylist
# at the same date and time.
cursor.execute("""
CREATE UNIQUE INDEX IF NOT EXISTS unique_stylist_booking
ON appointments (stylist_id, appointment_date, appointment_time)
WHERE stylist_id IS NOT NULL
""")


# =====================================
# 5. REVIEWS TABLE
# =====================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS reviews (
    review_id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL,
    appointment_id INTEGER UNIQUE,
    rating INTEGER NOT NULL CHECK (rating BETWEEN 1 AND 5),
    comment TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (customer_id)
        REFERENCES customers(customer_id),

    FOREIGN KEY (appointment_id)
        REFERENCES appointments(appointment_id)
)
""")


# =====================================
# 6. ENQUIRIES TABLE
# =====================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS enquiries (
    enquiry_id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER,
    customer_name TEXT NOT NULL,
    email TEXT NOT NULL,
    subject TEXT NOT NULL,
    message TEXT NOT NULL,
    status TEXT DEFAULT 'Unanswered',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (customer_id)
        REFERENCES customers(customer_id)
)
""")


# =====================================
# INSERT INITIAL SALON SERVICES
# =====================================

services = [
    ("Hair Styling", "Professional hair styling", 2000, 60),
    ("Hair Treatment", "Hair care and treatment", 3500, 90),
    ("Manicure", "Nail care and manicure", 1000, 45),
    ("Pedicure", "Professional pedicure", 1500, 60),
    ("Facial Treatment", "Facial and skincare treatment", 2500, 60),
    ("Makeup", "Professional makeup application", 3000, 90)
]

cursor.executemany("""
INSERT OR IGNORE INTO services
(service_name, description, price, duration_minutes)
VALUES (?, ?, ?, ?)
""", services)


# =====================================
# INSERT INITIAL STYLISTS
# =====================================

stylists = [
    ("Stylist 1", "Hair Styling", None),
    ("Stylist 2", "Nail Care", None),
    ("Stylist 3", "Beauty Treatments", None)
]

cursor.executemany("""
INSERT INTO stylists (full_name, specialization, phone)
SELECT ?, ?, ?
WHERE NOT EXISTS (
    SELECT 1 FROM stylists WHERE full_name = ?
)
""", [(*stylist, stylist[0]) for stylist in stylists])


# Save changes
connection.commit()

print("Salon database setup completed successfully!")
print("Six database tables have been created.")
print("Initial services and stylists have been added.")

connection.close()
>>>>>>> 2fbb05431f211f3d7f7ae556b029885fe84eae94
