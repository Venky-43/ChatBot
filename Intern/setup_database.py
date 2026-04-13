"""
setup_database.py
-----------------
This script creates the SQLite database for the clinic management system
and fills it with dummy/realistic data.

I tried to make data as realistic as possible - added some NULL values
in optional fields just like real world data looks like.
"""

import sqlite3
import random
from datetime import datetime, timedelta
import os

DB_PATH = "clinic.db"

# ── helpers ──────────────────────────────────────────────────────────────────

def random_date(start_days_ago: int, end_days_ago: int = 0) -> str:
    """Returns a random date between start_days_ago and end_days_ago from today."""
    today = datetime.today()
    start = today - timedelta(days=start_days_ago)
    end   = today - timedelta(days=end_days_ago)
    delta = (end - start).days
    random_offset = random.randint(0, max(delta, 0))
    return (start + timedelta(days=random_offset)).strftime("%Y-%m-%d")


def random_datetime(start_days_ago: int, end_days_ago: int = 0) -> str:
    """Same as random_date but also includes a random hour:minute."""
    date_part = random_date(start_days_ago, end_days_ago)
    hour   = random.randint(8, 18)
    minute = random.choice([0, 15, 30, 45])
    return f"{date_part} {hour:02d}:{minute:02d}:00"


# ── seed data ─────────────────────────────────────────────────────────────────

FIRST_NAMES = [
    "Aarav", "Priya", "Rahul", "Sneha", "Vikram", "Ananya", "Rohan", "Divya",
    "Arjun", "Meera", "Karan", "Pooja", "Siddharth", "Kavya", "Nikhil",
    "Riya", "Amit", "Simran", "Rajesh", "Nisha", "Suresh", "Anjali",
    "Deepak", "Swati", "Harish", "Preeti", "Mohan", "Shruti", "Tarun",
    "Ritika", "Gaurav", "Pallavi", "Manish", "Geeta", "Ravi", "Sunita",
    "Prakash", "Komal", "Aditya", "Madhuri"
]

LAST_NAMES = [
    "Sharma", "Verma", "Singh", "Patel", "Kumar", "Joshi", "Mehta",
    "Gupta", "Reddy", "Nair", "Iyer", "Pillai", "Das", "Roy",
    "Chopra", "Malhotra", "Kapoor", "Shah", "Mishra", "Trivedi"
]

CITIES = [
    "Hyderabad", "Mumbai", "Bangalore", "Chennai", "Delhi",
    "Pune", "Kolkata", "Ahmedabad", "Jaipur", "Lucknow"
]

SPECIALIZATIONS = ["Dermatology", "Cardiology", "Orthopedics", "General", "Pediatrics"]

DEPARTMENTS = {
    "Dermatology": "Skin & Cosmetic",
    "Cardiology":  "Heart & Vascular",
    "Orthopedics": "Bone & Joint",
    "General":     "General Medicine",
    "Pediatrics":  "Child Health",
}

DOCTOR_NAMES = [
    "Dr. Ramesh Agarwal", "Dr. Priya Kapoor", "Dr. Suresh Reddy",
    "Dr. Anita Sharma",   "Dr. Vijay Mehta",  "Dr. Sunita Joshi",
    "Dr. Manoj Kumar",    "Dr. Kavitha Nair", "Dr. Arjun Singh",
    "Dr. Deepa Iyer",     "Dr. Rakesh Verma", "Dr. Smita Pillai",
    "Dr. Harish Gupta",   "Dr. Meena Roy",    "Dr. Anil Das"
]

TREATMENT_NAMES = {
    "Dermatology": ["Skin Biopsy", "Acne Treatment", "Laser Therapy",  "Patch Test",       "Chemical Peel"],
    "Cardiology":  ["ECG",         "Echocardiogram", "Angiography",    "Stress Test",      "BP Monitoring"],
    "Orthopedics": ["X-Ray",       "Physiotherapy",  "Plaster Casting","Knee Replacement",  "Spine Adjustment"],
    "General":     ["Blood Test",  "Vaccination",    "General Checkup","Urine Analysis",   "Diabetes Screening"],
    "Pediatrics":  ["Growth Check","Immunisation",   "Nutrition Plan", "Hearing Test",     "Vision Screening"],
}

APPOINTMENT_STATUSES = ["Scheduled", "Completed", "Cancelled", "No-Show"]
INVOICE_STATUSES      = ["Paid",      "Pending",   "Overdue"]


# ── database builder ──────────────────────────────────────────────────────────

def create_schema(conn: sqlite3.Connection) -> None:
    cur = conn.cursor()

    cur.executescript("""
        DROP TABLE IF EXISTS invoices;
        DROP TABLE IF EXISTS treatments;
        DROP TABLE IF EXISTS appointments;
        DROP TABLE IF EXISTS doctors;
        DROP TABLE IF EXISTS patients;

        CREATE TABLE patients (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            first_name      TEXT    NOT NULL,
            last_name       TEXT    NOT NULL,
            email           TEXT,
            phone           TEXT,
            date_of_birth   DATE,
            gender          TEXT,
            city            TEXT,
            registered_date DATE
        );

        CREATE TABLE doctors (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            name            TEXT NOT NULL,
            specialization  TEXT,
            department      TEXT,
            phone           TEXT
        );

        CREATE TABLE appointments (
            id               INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id       INTEGER,
            doctor_id        INTEGER,
            appointment_date DATETIME,
            status           TEXT,
            notes            TEXT,
            FOREIGN KEY (patient_id) REFERENCES patients(id),
            FOREIGN KEY (doctor_id)  REFERENCES doctors(id)
        );

        CREATE TABLE treatments (
            id                 INTEGER PRIMARY KEY AUTOINCREMENT,
            appointment_id     INTEGER,
            treatment_name     TEXT,
            cost               REAL,
            duration_minutes   INTEGER,
            FOREIGN KEY (appointment_id) REFERENCES appointments(id)
        );

        CREATE TABLE invoices (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id   INTEGER,
            invoice_date DATE,
            total_amount REAL,
            paid_amount  REAL,
            status       TEXT,
            FOREIGN KEY (patient_id) REFERENCES patients(id)
        );
    """)
    conn.commit()
    print("Schema created successfully.")


def insert_doctors(conn: sqlite3.Connection) -> list:
    cur  = conn.cursor()
    rows = []

    for i, dname in enumerate(DOCTOR_NAMES):
        spec  = SPECIALIZATIONS[i % len(SPECIALIZATIONS)]
        dept  = DEPARTMENTS[spec]
        phone = f"9{random.randint(100000000, 999999999)}"
        rows.append((dname, spec, dept, phone))

    cur.executemany(
        "INSERT INTO doctors (name, specialization, department, phone) VALUES (?,?,?,?)",
        rows
    )
    conn.commit()

    # return ids + specialization for later use
    cur.execute("SELECT id, specialization FROM doctors")
    return cur.fetchall()   # list of (id, specialization)


def insert_patients(conn: sqlite3.Connection, count: int = 200) -> list:
    cur  = conn.cursor()
    rows = []

    for _ in range(count):
        fname = random.choice(FIRST_NAMES)
        lname = random.choice(LAST_NAMES)

        # some patients won't have email / phone (real world)
        email = f"{fname.lower()}.{lname.lower()}{random.randint(1,99)}@gmail.com" \
                if random.random() > 0.15 else None
        phone = f"9{random.randint(100000000, 999999999)}" \
                if random.random() > 0.10 else None

        dob  = random_date(365 * 70, 365 * 5)   # 5-70 years old
        gender = random.choice(["M", "F"])
        city   = random.choice(CITIES)
        reg_dt = random_date(400, 1)

        rows.append((fname, lname, email, phone, dob, gender, city, reg_dt))

    cur.executemany(
        """INSERT INTO patients
           (first_name, last_name, email, phone, date_of_birth, gender, city, registered_date)
           VALUES (?,?,?,?,?,?,?,?)""",
        rows
    )
    conn.commit()

    cur.execute("SELECT id FROM patients")
    return [r[0] for r in cur.fetchall()]


def insert_appointments(
    conn: sqlite3.Connection,
    patient_ids: list,
    doctor_data: list,   # list of (doctor_id, specialization)
    count: int = 500
) -> list:
    """
    Some patients should appear multiple times (repeat visitors).
    I'm using random.choices with weights so a few patient ids get picked more.
    """
    cur = conn.cursor()

    # skew distribution - 20% of patients get ~60% of appointments
    heavy_users   = random.sample(patient_ids, k=int(len(patient_ids) * 0.20))
    weights       = [5 if pid in heavy_users else 1 for pid in patient_ids]

    rows = []
    for _ in range(count):
        pid      = random.choices(patient_ids, weights=weights, k=1)[0]
        doc      = random.choice(doctor_data)
        doc_id   = doc[0]
        appt_dt  = random_datetime(365, 0)
        status   = random.choices(
            APPOINTMENT_STATUSES,
            weights=[15, 55, 20, 10],   # mostly completed, some cancelled
            k=1
        )[0]
        notes = f"Follow-up needed." if random.random() > 0.6 else None
        rows.append((pid, doc_id, appt_dt, status, notes))

    cur.executemany(
        """INSERT INTO appointments
           (patient_id, doctor_id, appointment_date, status, notes)
           VALUES (?,?,?,?,?)""",
        rows
    )
    conn.commit()

    # only return completed appointment ids (treatments only link to completed ones)
    cur.execute("SELECT id, doctor_id FROM appointments WHERE status='Completed'")
    return cur.fetchall()   # list of (appt_id, doctor_id)


def insert_treatments(
    conn: sqlite3.Connection,
    completed_appts: list,   # list of (appt_id, doctor_id)
    doctor_data: list,       # list of (doc_id, specialization)
    count: int = 350
) -> None:
    cur = conn.cursor()

    # build a quick lookup: doctor_id -> specialization
    spec_map = {d[0]: d[1] for d in doctor_data}

    # pick a subset of completed appointments for treatments
    sample = random.sample(completed_appts, k=min(count, len(completed_appts)))

    rows = []
    for appt_id, doc_id in sample:
        spec  = spec_map.get(doc_id, "General")
        tname = random.choice(TREATMENT_NAMES.get(spec, TREATMENT_NAMES["General"]))
        cost  = round(random.uniform(50, 5000), 2)
        dur   = random.choice([15, 20, 30, 45, 60, 90, 120])
        rows.append((appt_id, tname, cost, dur))

    cur.executemany(
        """INSERT INTO treatments
           (appointment_id, treatment_name, cost, duration_minutes)
           VALUES (?,?,?,?)""",
        rows
    )
    conn.commit()


def insert_invoices(
    conn: sqlite3.Connection,
    patient_ids: list,
    count: int = 300
) -> None:
    cur = conn.cursor()

    rows = []
    for _ in range(count):
        pid          = random.choice(patient_ids)
        inv_date     = random_date(365, 0)
        total_amount = round(random.uniform(100, 8000), 2)

        inv_status = random.choices(
            INVOICE_STATUSES,
            weights=[55, 30, 15],
            k=1
        )[0]

        if inv_status == "Paid":
            paid_amount = total_amount
        elif inv_status == "Pending":
            paid_amount = round(random.uniform(0, total_amount * 0.5), 2)
        else:  # Overdue
            paid_amount = round(random.uniform(0, total_amount * 0.3), 2)

        rows.append((pid, inv_date, total_amount, paid_amount, inv_status))

    cur.executemany(
        """INSERT INTO invoices
           (patient_id, invoice_date, total_amount, paid_amount, status)
           VALUES (?,?,?,?,?)""",
        rows
    )
    conn.commit()


# ── main ──────────────────────────────────────────────────────────────────────

def main():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
        print(f"Old {DB_PATH} removed.")

    conn = sqlite3.connect(DB_PATH)

    print("Setting up schema...")
    create_schema(conn)

    print("Inserting doctors...")
    doctor_data = insert_doctors(conn)

    print("Inserting patients...")
    patient_ids = insert_patients(conn, count=200)

    print("Inserting appointments...")
    completed_appts = insert_appointments(conn, patient_ids, doctor_data, count=500)

    print("Inserting treatments...")
    insert_treatments(conn, completed_appts, doctor_data, count=350)

    print("Inserting invoices...")
    insert_invoices(conn, patient_ids, count=300)

    # ── summary ───────────────────────────────────────────────────────────────
    cur = conn.cursor()
    counts = {}
    for table in ["patients", "doctors", "appointments", "treatments", "invoices"]:
        cur.execute(f"SELECT COUNT(*) FROM {table}")
        counts[table] = cur.fetchone()[0]

    conn.close()

    print("\n" + "="*50)
    print("Database setup complete!")
    print(f"  Patients     : {counts['patients']}")
    print(f"  Doctors      : {counts['doctors']}")
    print(f"  Appointments : {counts['appointments']}")
    print(f"  Treatments   : {counts['treatments']}")
    print(f"  Invoices     : {counts['invoices']}")
    print(f"\nDatabase saved to: {DB_PATH}")
    print("="*50)


if __name__ == "__main__":
    main()