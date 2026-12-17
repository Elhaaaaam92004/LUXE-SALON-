
from datetime import datetime, date, time, timedelta
import sqlite3
from pathlib import Path
import re

from flask import Flask, render_template, jsonify, request

app = Flask(
    __name__,
    template_folder="TEMPLATES",
    static_folder="STATIC",
    static_url_path="/static"
)
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "salon.db"

OPENING_TIME = time(9, 0)
CLOSING_TIME = time(17, 0)


# 1. DATABASE CONNECTION

def get_db_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


# 2. CHECK AVAILABLE STYLISTS

def get_available_stylists(connection, appointment_date, start, duration, stylist_id=None):
    """Return stylists who have no overlapping active appointments."""

    if isinstance(appointment_date, str):
        appointment_date = datetime.strptime(
            appointment_date, "%Y-%m-%d"
        ).date()

    if isinstance(start, str):
        start = datetime.strptime(start, "%H:%M").time()

    candidate_start = datetime.combine(appointment_date, start)
    candidate_end = candidate_start + timedelta(minutes=duration)

    if stylist_id is None:
        stylists = connection.execute(
            "SELECT stylist_id FROM stylists WHERE is_active = 1"
        ).fetchall()
    else:
        stylists = connection.execute(
            """
            SELECT stylist_id FROM stylists
            WHERE stylist_id = ? AND is_active = 1
            """,
            (stylist_id,)
        ).fetchall()

    available = []

    for stylist in stylists:

        existing_appointments = connection.execute(
            """
            SELECT a.appointment_time, s.duration_minutes
            FROM appointments a
            JOIN services s ON a.service_id = s.service_id
            WHERE a.stylist_id = ?
              AND a.appointment_date = ?
              AND a.status NOT IN ('Cancelled', 'Rejected')
            """,
            (
                stylist["stylist_id"],
                appointment_date.strftime("%Y-%m-%d")
            )
        ).fetchall()

        conflict = False

        for appointment in existing_appointments:

            existing_start_time = datetime.strptime(
                appointment["appointment_time"], "%H:%M"
            ).time()

            existing_start = datetime.combine(
                appointment_date, existing_start_time
            )

            existing_end = existing_start + timedelta(
                minutes=appointment["duration_minutes"]
            )

            if candidate_start < existing_end and candidate_end > existing_start:
                conflict = True
                break

        if not conflict:
            available.append(stylist["stylist_id"])

    return available


# 3. HOMEPAGE ROUTE

@app.route("/")
def home():
    return render_template("home.html")


# 4. BOOKING PAGE ROUTE

@app.route("/booking")
def booking():

    connection = get_db_connection()

    services = connection.execute(
        """
        SELECT * FROM services
        WHERE is_active = 1
        ORDER BY service_name
        """
    ).fetchall()

    stylists = connection.execute(
        """
        SELECT * FROM stylists
        WHERE is_active = 1
        ORDER BY full_name
        """
    ).fetchall()

    connection.close()

    return render_template(
        "booking.html",
        services=services,
        stylists=stylists
    )


# 5. DATABASE TEST ROUTE

@app.route("/api/test-db")
def test_db():

    try:
        connection = get_db_connection()

        result = connection.execute(
            "SELECT COUNT(*) AS total FROM services"
        ).fetchone()

        connection.close()

        return jsonify({
            "message": "Database connected successfully.",
            "services_count": result["total"]
        })

    except sqlite3.Error as error:
        return jsonify({"error": str(error)}), 500


# 6. CHECK AVAILABLE APPOINTMENT TIMES

@app.route("/api/availability")
def check_availability():

    appointment_date = request.args.get("date")
    service_id = request.args.get("service_id")
    stylist_id = request.args.get("stylist_id")

    if not appointment_date or not service_id:
        return jsonify({
            "error": "Please select a date and service."
        }), 400

    try:
        selected_date = datetime.strptime(
            appointment_date, "%Y-%m-%d"
        ).date()

        service_id = int(service_id)

        if stylist_id and stylist_id.lower() not in ("any", "all"):
            stylist_id = int(stylist_id)
        else:
            stylist_id = None

    except (ValueError, AttributeError):
        return jsonify({
            "error": "Invalid date, service or stylist selection."
        }), 400

    if selected_date < date.today():
        return jsonify({
            "error": "Please select a future date."
        }), 400

    connection = get_db_connection()

    try:
        service = connection.execute(
            """
            SELECT duration_minutes
            FROM services
            WHERE service_id = ? AND is_active = 1
            """,
            (service_id,)
        ).fetchone()

        if service is None:
            return jsonify({"error": "Service not found."}), 404

        duration = service["duration_minutes"]
        available_times = []

        current_time = datetime.combine(selected_date, OPENING_TIME)
        closing_datetime = datetime.combine(selected_date, CLOSING_TIME)

        while current_time + timedelta(minutes=duration) <= closing_datetime:

            slot_time = current_time.time()

            if selected_date == date.today() and current_time <= datetime.now():
                current_time += timedelta(minutes=30)
                continue

            available_stylists = get_available_stylists(
                connection,
                selected_date,
                slot_time,
                duration,
                stylist_id
            )

            if available_stylists:
                available_times.append({
                    "value": slot_time.strftime("%H:%M"),
                    "label": slot_time.strftime("%I:%M %p")
                })

            current_time += timedelta(minutes=30)

        return jsonify({
            "available_times": available_times,
            "message": (
                "Available appointment times found."
                if available_times
                else "No available appointment times for this selection."
            )
        })

    except sqlite3.Error as error:
        return jsonify({"error": str(error)}), 500

    finally:
        connection.close()


# 7. RECEIVE AND SAVE BOOKINGS

@app.route("/api/bookings", methods=["POST"])
def create_booking():

    data = request.get_json(silent=True) or {}

    customer_name = data.get("customerName", "").strip()
    customer_email = data.get("customerEmail", "").strip().lower()
    customer_phone = data.get("customerPhone", "").strip()
    service_id = data.get("service_id", data.get("service"))
    stylist_id = data.get("stylist_id", data.get("stylist"))
    appointment_date = data.get("appointmentDate")
    appointment_time = data.get("appointmentTime")
    notes = data.get("notes", "").strip()

    # Validate required information.

    if not all([
        customer_name,
        customer_email,
        customer_phone,
        service_id,
        appointment_date,
        appointment_time
    ]):
        return jsonify({
            "error": "Please fill in all required fields."
        }), 400

    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", customer_email):
        return jsonify({
            "error": "Please enter a valid email address."
        }), 400

    try:
        service_id = int(service_id)

        if stylist_id and str(stylist_id).lower() not in ("any", "all"):
            stylist_id = int(stylist_id)
        else:
            stylist_id = None

        selected_date = datetime.strptime(
            appointment_date, "%Y-%m-%d"
        ).date()

        selected_time = datetime.strptime(
            appointment_time, "%H:%M"
        ).time()

    except (ValueError, TypeError, AttributeError):
        return jsonify({
            "error": "Invalid service, stylist, date or time."
        }), 400

    appointment_start = datetime.combine(selected_date, selected_time)

    if appointment_start <= datetime.now():
        return jsonify({
            "error": "Please choose a future appointment time."
        }), 400

    if selected_time < OPENING_TIME:
        return jsonify({
            "error": "Appointments start at 9:00 AM."
        }), 400

    connection = get_db_connection()

    try:
        service = connection.execute(
            """
            SELECT service_id, duration_minutes
            FROM services
            WHERE service_id = ? AND is_active = 1
            """,
            (service_id,)
        ).fetchone()

        if service is None:
            return jsonify({"error": "Selected service does not exist."}), 404

        duration = service["duration_minutes"]

        appointment_end = appointment_start + timedelta(minutes=duration)

        if appointment_end.time() > CLOSING_TIME:
            return jsonify({
                "error": "This service would finish after closing time."
            }), 400

        available_stylists = get_available_stylists(
            connection,
            selected_date,
            selected_time,
            duration,
            stylist_id
        )

        if not available_stylists:
            return jsonify({
                "error": "This appointment time is no longer available. Please choose another."
            }), 409

        # Assign the first available stylist.
        assigned_stylist = available_stylists[0]

        # Find an existing customer using their email.
        customer = connection.execute(
            """
            SELECT customer_id
            FROM customers
            WHERE email = ?
            """,
            (customer_email,)
        ).fetchone()

        if customer:
            customer_id = customer["customer_id"]

            connection.execute(
                """
                UPDATE customers
                SET full_name = ?, phone = ?
                WHERE customer_id = ?
                """,
                (customer_name, customer_phone, customer_id)
            )

        else:
            cursor = connection.execute(
                """
                INSERT INTO customers (full_name, email, phone)
                VALUES (?, ?, ?)
                """,
                (customer_name, customer_email, customer_phone)
            )

            customer_id = cursor.lastrowid

        # Save the appointment.
        cursor = connection.execute(
            """
            INSERT INTO appointments (
                customer_id,
                service_id,
                stylist_id,
                appointment_date,
                appointment_time,
                notes
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                customer_id,
                service_id,
                assigned_stylist,
                appointment_date,
                appointment_time,
                notes
            )
        )

        appointment_id = cursor.lastrowid

        connection.commit()

        return jsonify({
            "message": "Your LUXE SALON booking has been saved.",
            "appointment_id": appointment_id,
            "customer_id": customer_id,
            "stylist_id": assigned_stylist
        }), 201

    except sqlite3.Error as error:
        connection.rollback()

        return jsonify({
            "error": "Unable to save your booking. " + str(error)
        }), 500

    finally:
        connection.close()


# 8. START THE FLASK SERVER

if __name__ == "__main__":
    app.run(debug=True)
