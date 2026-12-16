
import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

# DATABASE CONFIGURATION
app.instance_path = os.path.abspath(app.instance_path)
os.makedirs(app.instance_path, exist_ok=True)

DATABASE = os.environ.get(
    "DATABASE_PATH",
    os.path.join(app.instance_path, "production.db")
)


# DATABASE CONNECTION
def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# CREATE DATABASE AND TABLE
def init_db():
    conn = get_db_connection()

    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS production_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                production_date TEXT NOT NULL,
                product_name TEXT NOT NULL,
                total INTEGER NOT NULL,
                defective INTEGER NOT NULL,
                good INTEGER NOT NULL,
                achievement REAL NOT NULL,
                remarks TEXT
            )
        """)

        conn.commit()
    finally:
        conn.close()


# GET PRODUCTION HISTORY
def get_records():
    conn = get_db_connection()

    try:
        records = conn.execute("""
            SELECT * FROM production_records
            ORDER BY id DESC
        """).fetchall()

        return records
    finally:
        conn.close()


# GET LATEST PRODUCTION RECORD
def get_latest_record():
    conn = get_db_connection()

    try:
        latest = conn.execute("""
            SELECT * FROM production_records
            ORDER BY id DESC
            LIMIT 1
        """).fetchone()

        return latest
    finally:
        conn.close()


# MAIN PRODUCTION PAGE
@app.route("/", methods=["GET", "POST"])
def production():

    if request.method == "POST":

        name = request.form.get("productName", "").strip()
        production_date = request.form.get("productionDate", "").strip()
        remarks = request.form.get("remarks", "").strip()

        try:
            total = int(request.form.get("totalProduced", ""))
            defective = int(request.form.get("defective", ""))

            # INPUT VALIDATION
            if (
                not name
                or not production_date
                or total < 0
                or defective < 0
                or defective > total
            ):
                raise ValueError

        except ValueError:

            return render_template(
                "index.html",
                error="Please enter valid production information.",
                name=name,
                total=request.form.get("totalProduced", ""),
                defective=request.form.get("defective", ""),
                good=0,
                achievement=0,
                production_date=production_date,
                remarks=remarks,
                records=get_records()
            ), 400

        # CALCULATIONS
        good = total - defective

        if total > 0:
            achievement = round((good / total) * 100, 2)
        else:
            achievement = 0

        # SAVE PRODUCTION RECORD
        conn = get_db_connection()

        try:
            conn.execute("""
                INSERT INTO production_records
                (
                    production_date,
                    product_name,
                    total,
                    defective,
                    good,
                    achievement,
                    remarks
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                production_date,
                name,
                total,
                defective,
                good,
                achievement,
                remarks
            ))

            conn.commit()
        finally:
            conn.close()

        # REDIRECT AFTER SAVING
        return redirect(url_for("production"))

    # DISPLAY LATEST PRODUCTION RECORD
    latest = get_latest_record()

    if latest:
        name = latest["product_name"]
        total = latest["total"]
        defective = latest["defective"]
        production_date = latest["production_date"]
        remarks = latest["remarks"] or ""
        good = latest["good"]
        achievement = latest["achievement"]

    else:
        name = ""
        total = 0
        defective = 0
        production_date = ""
        remarks = ""
        good = 0
        achievement = 0

    # DISPLAY PAGE
    return render_template(
        "index.html",
        name=name,
        total=total,
        defective=defective,
        good=good,
        achievement=achievement,
        production_date=production_date,
        remarks=remarks,
        records=get_records(),
        error=None
    )


# INITIALIZE DATABASE
init_db()


# RUN APPLICATION LOCALLY
if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=False
    )
