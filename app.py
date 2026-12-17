import sqlite3
from datetime import date, timedelta
from flask import Flask, render_template, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = "dev-secret-key-change-later"
DB_NAME = "carbon.db"

# Approximate emission factors (kg CO2 per unit)
EMISSION_FACTORS = {
    "Travel": [
        {"activity": "Walking / cycling", "factor": 0.0, "unit": "km"},
        {"activity": "Train / metro", "factor": 0.04, "unit": "km"},
        {"activity": "Bus", "factor": 0.09, "unit": "km"},
        {"activity": "Motorbike", "factor": 0.08, "unit": "km"},
        {"activity": "Car (petrol)", "factor": 0.17, "unit": "km"},
    ],
    "Electricity": [
        {"activity": "Home usage", "factor": 0.8, "unit": "kWh"},
    ],
    "Food": [
        {"activity": "Vegetarian meal", "factor": 0.7, "unit": "meal"},
        {"activity": "Chicken / egg / fish meal", "factor": 1.8, "unit": "meal"},
        {"activity": "Red meat meal", "factor": 5.0, "unit": "meal"},
    ],
}

# Flat lookup dictionary for calculation
FACTOR_MAP = {
    item["activity"]: (cat, item["factor"], item["unit"])
    for cat, items in EMISSION_FACTORS.items()
    for item in items
}

BADGE_DEFINITIONS = [
    ("First Step", "Log your first activity", "🌱"),
    ("On a Roll", "Reach a 3-day streak", "🔥"),
    ("Week Warrior", "Reach a 7-day streak", "🏆"),
    ("Green Day", "Today's CO₂ is lower than yesterday's", "🍃"),
    ("Low-Carbon Week", "This week's total is lower than last week's", "🌍"),
    ("Bike Hero", "Log 5 walking or cycling trips", "🚲"),
]


def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS activities (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT NOT NULL,
            activity TEXT NOT NULL,
            amount REAL NOT NULL,
            unit TEXT NOT NULL,
            co2 REAL NOT NULL,
            log_date TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS streak (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            current_streak INTEGER DEFAULT 0,
            best_streak INTEGER DEFAULT 0,
            last_log_date TEXT
        )
    """)
    cur.execute("""
        INSERT OR IGNORE INTO streak (id, current_streak, best_streak, last_log_date)
        VALUES (1, 0, 0, NULL)
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS badges (
            name TEXT PRIMARY KEY,
            description TEXT NOT NULL,
            icon TEXT NOT NULL,
            earned INTEGER DEFAULT 0,
            earned_date TEXT
        )
    """)
    for name, desc, icon in BADGE_DEFINITIONS:
        cur.execute("""
            INSERT OR IGNORE INTO badges (name, description, icon, earned, earned_date)
            VALUES (?, ?, ?, 0, NULL)
        """, (name, desc, icon))

    conn.commit()
    conn.close()


def get_total_for_date(conn, target_date: str) -> float:
    row = conn.execute(
        "SELECT COALESCE(SUM(co2), 0) AS total FROM activities WHERE log_date = ?",
        (target_date,),
    ).fetchone()
    return round(float(row["total"]), 2)


def get_total_for_range(conn, start_date: str, end_date: str) -> float:
    row = conn.execute(
        "SELECT COALESCE(SUM(co2), 0) AS total FROM activities WHERE log_date BETWEEN ? AND ?",
        (start_date, end_date),
    ).fetchone()
    return round(float(row["total"]), 2)


def update_streak(conn, today_str: str):
    row = conn.execute("SELECT * FROM streak WHERE id = 1").fetchone()
    last_date = row["last_log_date"]
    current = row["current_streak"]
    best = row["best_streak"]

    yesterday_str = (date.fromisoformat(today_str) - timedelta(days=1)).isoformat()

    if last_date == today_str:
        pass  # Already logged today
    elif last_date == yesterday_str:
        current += 1
    else:
        current = 1

    if current > best:
        best = current

    conn.execute(
        "UPDATE streak SET current_streak = ?, best_streak = ?, last_log_date = ? WHERE id = 1",
        (current, best, today_str),
    )


def unlock_badge(conn, name: str, today_str: str):
    conn.execute(
        "UPDATE badges SET earned = 1, earned_date = ? WHERE name = ? AND earned = 0",
        (today_str, name),
    )


def check_badges(conn, today_str: str):
    # 1. First Step
    total_logs = conn.execute("SELECT COUNT(*) AS cnt FROM activities").fetchone()["cnt"]
    if total_logs >= 1:
        unlock_badge(conn, "First Step", today_str)

    # 2 & 3. Streak badges
    streak_row = conn.execute("SELECT current_streak FROM streak WHERE id = 1").fetchone()
    if streak_row["current_streak"] >= 3:
        unlock_badge(conn, "On a Roll", today_str)
    if streak_row["current_streak"] >= 7:
        unlock_badge(conn, "Week Warrior", today_str)

    # 4. Green Day (today < yesterday, and yesterday had activity)
    today_dt = date.fromisoformat(today_str)
    yesterday_str = (today_dt - timedelta(days=1)).isoformat()
    today_total = get_total_for_date(conn, today_str)
    yesterday_total = get_total_for_date(conn, yesterday_str)
    if yesterday_total > 0 and today_total < yesterday_total:
        unlock_badge(conn, "Green Day", today_str)

    # 5. Low-Carbon Week (this week < last week, and last week had activity)
    this_week_start = (today_dt - timedelta(days=6)).isoformat()
    last_week_end = (today_dt - timedelta(days=7)).isoformat()
    last_week_start = (today_dt - timedelta(days=13)).isoformat()
    this_week_total = get_total_for_range(conn, this_week_start, today_str)
    last_week_total = get_total_for_range(conn, last_week_start, last_week_end)
    if last_week_total > 0 and this_week_total < last_week_total:
        unlock_badge(conn, "Low-Carbon Week", today_str)

    # 6. Bike Hero (5 walking or cycling trips)
    bike_trips = conn.execute(
        "SELECT COUNT(*) AS cnt FROM activities WHERE activity = 'Walking / cycling'"
    ).fetchone()["cnt"]
    if bike_trips >= 5:
        unlock_badge(conn, "Bike Hero", today_str)


def get_eco_tip(conn, today_str: str) -> str:
    row = conn.execute(
        """
        SELECT category, SUM(co2) AS total
        FROM activities
        WHERE log_date = ?
        GROUP BY category
        ORDER BY total DESC
        LIMIT 1
        """,
        (today_str,),
    ).fetchone()

    if not row:
        return "Log your first activity today to start tracking your footprint and earn the First Step badge!"

    top_cat = row["category"]
    tips = {
        "Travel": "Travel is your top emission source today. Swapping one short car or motorbike trip for walking, cycling, or metro can cut emissions sharply.",
        "Electricity": "Electricity is your biggest source today. Turning off unused fans, AC, and standby chargers can lower your kWh usage.",
        "Food": "Food is your highest source today. Choosing a vegetarian meal over meat saves roughly 1.1 to 4.3 kg of CO₂ per meal.",
    }
    return tips.get(top_cat, "Keep logging daily to spot your biggest emission habits!")


@app.route("/")
def dashboard():
    conn = get_db()
    today_dt = date.today()
    today_str = today_dt.isoformat()
    yesterday_str = (today_dt - timedelta(days=1)).isoformat()

    today_total = get_total_for_date(conn, today_str)
    yesterday_total = get_total_for_date(conn, yesterday_str)

    pct_change = None
    if yesterday_total > 0:
        pct_change = round(((today_total - yesterday_total) / yesterday_total) * 100, 1)

    streak_row = conn.execute("SELECT * FROM streak WHERE id = 1").fetchone()
    eco_tip = get_eco_tip(conn, today_str)
    today_entries = conn.execute(
        "SELECT * FROM activities WHERE log_date = ? ORDER BY id DESC", (today_str,)
    ).fetchall()
    conn.close()

    return render_template(
        "dashboard.html",
        today_total=today_total,
        yesterday_total=yesterday_total,
        pct_change=pct_change,
        streak=streak_row,
        eco_tip=eco_tip,
        today_entries=today_entries,
    )


@app.route("/log", methods=["GET", "POST"])
def log_activity():
    if request.method == "POST":
        activity = request.form.get("activity")
        amount_str = request.form.get("amount", "0")

        try:
            amount = float(amount_str)
            if amount <= 0:
                raise ValueError
        except ValueError:
            flash("Please enter a valid positive number.", "error")
            return redirect(url_for("log_activity"))

        if activity not in FACTOR_MAP:
            flash("Please select a valid activity.", "error")
            return redirect(url_for("log_activity"))

        category, factor, unit = FACTOR_MAP[activity]
        co2 = round(amount * factor, 2)
        today_str = date.today().isoformat()

        conn = get_db()
        conn.execute(
            """
            INSERT INTO activities (category, activity, amount, unit, co2, log_date)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (category, activity, amount, unit, co2, today_str),
        )
        update_streak(conn, today_str)
        check_badges(conn, today_str)
        conn.commit()
        conn.close()

        flash(f"Logged {activity} ({co2} kg CO₂)!", "success")
        return redirect(url_for("dashboard"))

    return render_template("log.html", emission_factors=EMISSION_FACTORS)


@app.route("/history")
def history():
    conn = get_db()
    today_dt = date.today()

    labels = []
    values = []
    for i in range(6, -1, -1):
        d = today_dt - timedelta(days=i)
        labels.append(d.strftime("%a %d"))
        values.append(get_total_for_date(conn, d.isoformat()))

    this_week_start = (today_dt - timedelta(days=6)).isoformat()
    last_week_end = (today_dt - timedelta(days=7)).isoformat()
    last_week_start = (today_dt - timedelta(days=13)).isoformat()

    this_week_total = get_total_for_range(conn, this_week_start, today_dt.isoformat())
    last_week_total = get_total_for_range(conn, last_week_start, last_week_end)

    week_pct_change = None
    if last_week_total > 0:
        week_pct_change = round(
            ((this_week_total - last_week_total) / last_week_total) * 100, 1
        )

    conn.close()
    return render_template(
        "history.html",
        labels=labels,
        values=values,
        this_week_total=this_week_total,
        last_week_total=last_week_total,
        week_pct_change=week_pct_change,
    )


@app.route("/badges")
def badges():
    conn = get_db()
    all_badges = conn.execute("SELECT * FROM badges").fetchall()
    conn.close()
    return render_template("badges.html", badges=all_badges)


@app.route("/factors")
def factors():
    return render_template("factors.html", emission_factors=EMISSION_FACTORS)


if __name__ == "__main__":
    init_db()
    app.run(debug=True)