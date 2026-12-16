
from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)

DATABASE = "production.db"


# CREATE DATABASE AND TABLE
def init_db():
    conn = sqlite3.connect(DATABASE)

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
    conn.close()


# GET PRODUCTION HISTORY
def get_records():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row

    records = conn.execute("""
        SELECT * FROM production_records
        ORDER BY id DESC
    """).fetchall()

    conn.close()
    return records


# MAIN PRODUCTION PAGE
@app.route("/", methods=["GET", "POST"])
def production():

    name = ""
    total = 0
    defective = 0
    production_date = ""
    remarks = ""

    if request.method == "POST":

        name = request.form.get("productName", "").strip()
        production_date = request.form.get("productionDate", "")
        remarks = request.form.get("remarks", "").strip()

        try:
            total = int(request.form.get("totalProduced", ""))
            defective = int(request.form.get("defective", ""))

            # INPUT VALIDATION
            if (
                name == ""
                or production_date == ""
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
                total=total,
                defective=defective,
                good=0,
                achievement=0,
                production_date=production_date,
                remarks=remarks,
                records=get_records()
            )

        # CALCULATIONS
        good = total - defective

        if total > 0:
            achievement = (good / total) * 100
        else:
            achievement = 0

        # SAVE PRODUCTION RECORD
        conn = sqlite3.connect(DATABASE)

        conn.execute("""
            INSERT INTO production_records
            (production_date, product_name, total,
             defective, good, achievement, remarks)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            production_date,
            name,
            total,
            defective,
            good,
            round(achievement, 2),
            remarks
        ))

        conn.commit()
        conn.close()

        # REDIRECT AFTER SAVING
        return redirect(url_for("production"))

    # DISPLAY LATEST PRODUCTION RECORD
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row

    latest = conn.execute("""
        SELECT * FROM production_records
        ORDER BY id DESC
        LIMIT 1
    """).fetchone()

    conn.close()

    if latest:
        name = latest["product_name"]
        total = latest["total"]
        defective = latest["defective"]
        production_date = latest["production_date"]
        remarks = latest["remarks"] or ""

    good = total - defective

    if total > 0:
        achievement = (good / total) * 100
    else:
        achievement = 0

    return render_template(
        "index.html",
        name=name,
        total=total,
        defective=defective,
        good=good,
        achievement=round(achievement, 2),
        production_date=production_date,
        remarks=remarks,
        records=get_records(),
        error=None
    )


# Initialize database
init_db()

# Run locally
if __name__ == "__main__":
    app.run(debug=True)
