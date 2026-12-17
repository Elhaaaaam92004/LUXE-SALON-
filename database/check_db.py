
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "salon.db"

connection = sqlite3.connect(DB_PATH)
cursor = connection.cursor()

# 1. Display all database tables
cursor.execute("""
SELECT name FROM sqlite_master
WHERE type = 'table'
ORDER BY name
""")

tables = cursor.fetchall()

print("\n========== SALON DATABASE TABLES ==========")

for table in tables:
    print("-", table[0])


# 2. Display available salon services
cursor.execute("SELECT * FROM services")
services = cursor.fetchall()

print("\n========== SALON SERVICES ==========")

for service in services:
    print(service)


# 3. Display registered stylists
cursor.execute("SELECT * FROM stylists")
stylists = cursor.fetchall()

print("\n========== SALON STYLISTS ==========")

for stylist in stylists:
    print(stylist)


# 4. Display saved customers
cursor.execute("""
SELECT customer_id, full_name, email, phone
FROM customers
""")

customers = cursor.fetchall()

print("\n========== SALON CUSTOMERS ==========")

if customers:
    for customer in customers:
        print(
            f"ID: {customer[0]} | "
            f"Name: {customer[1]} | "
            f"Email: {customer[2]} | "
            f"Phone: {customer[3]}"
        )
else:
    print("No customers found.")


# 5. Display saved appointments
cursor.execute("""
SELECT
    a.appointment_id,
    c.full_name,
    c.email,
    s.service_name,
    st.full_name,
    a.appointment_date,
    a.appointment_time,
    a.status
FROM appointments a
JOIN customers c
    ON a.customer_id = c.customer_id
JOIN services s
    ON a.service_id = s.service_id
LEFT JOIN stylists st
    ON a.stylist_id = st.stylist_id
ORDER BY a.appointment_id
""")

appointments = cursor.fetchall()

print("\n========== SALON APPOINTMENTS ==========")

if appointments:
    for appointment in appointments:
        print(f"""
Appointment Reference: #{appointment[0]}
Customer: {appointment[1]}
Email: {appointment[2]}
Service: {appointment[3]}
Stylist: {appointment[4] or 'Not assigned'}
Date: {appointment[5]}
Time: {appointment[6]}
Status: {appointment[7]}
------------------------------------------
""")
else:
    print("No appointments found.")


connection.close()

print("\nDatabase check completed.")
