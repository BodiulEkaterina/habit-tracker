from datetime import date, timedelta
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from db import get_db

habits_bp = Blueprint("habits", __name__)


def login_required():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))
    return None


@habits_bp.route("/")
def index():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    conn = get_db()
    habits = conn.execute(
        "SELECT * FROM habits WHERE user_id = ? ORDER BY created_at DESC",
        (session["user_id"],),
    ).fetchall()

    today = date.today().isoformat()
    done_today = {
        row["habit_id"]
        for row in conn.execute(
            """SELECT hl.habit_id FROM habit_logs hl
               JOIN habits h ON h.id = hl.habit_id
               WHERE h.user_id = ? AND hl.date = ?""",
            (session["user_id"], today),
        ).fetchall()
    }
    conn.close()

    return render_template(
        "habits.html",
        habits=habits,
        done_today=done_today,
        today=today,
    )


@habits_bp.route("/habits/add", methods=["POST"])
def add_habit():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    name = request.form.get("name", "").strip()
    if not name:
        flash("Название привычки не может быть пустым")
        return redirect(url_for("habits.index"))

    if len(name) > 100:
        flash("Слишком длинное название (макс. 100 символов)")
        return redirect(url_for("habits.index"))

    conn = get_db()
    conn.execute(
        "INSERT INTO habits (user_id, name) VALUES (?, ?)",
        (session["user_id"], name),
    )
    conn.commit()
    conn.close()
    return redirect(url_for("habits.index"))


@habits_bp.route("/habits/<int:habit_id>/toggle", methods=["POST"])
def toggle_habit(habit_id):
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    today = date.today().isoformat()
    conn = get_db()

    habit = conn.execute(
        "SELECT id FROM habits WHERE id = ? AND user_id = ?",
        (habit_id, session["user_id"]),
    ).fetchone()
    if not habit:
        conn.close()
        flash("Привычка не найдена")
        return redirect(url_for("habits.index"))

    existing = conn.execute(
        "SELECT id FROM habit_logs WHERE habit_id = ? AND date = ?",
        (habit_id, today),
    ).fetchone()

    if existing:
        conn.execute("DELETE FROM habit_logs WHERE id = ?", (existing["id"],))
    else:
        conn.execute(
            "INSERT INTO habit_logs (habit_id, date) VALUES (?, ?)",
            (habit_id, today),
        )

    conn.commit()
    conn.close()
    return redirect(url_for("habits.index"))


@habits_bp.route("/habits/<int:habit_id>/delete", methods=["POST"])
def delete_habit(habit_id):
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    conn = get_db()
    conn.execute(
        "DELETE FROM habits WHERE id = ? AND user_id = ?",
        (habit_id, session["user_id"]),
    )
    conn.commit()
    conn.close()
    return redirect(url_for("habits.index"))


@habits_bp.route("/habits/<int:habit_id>/stats")
def habit_stats(habit_id):
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    conn = get_db()
    habit = conn.execute(
        "SELECT * FROM habits WHERE id = ? AND user_id = ?",
        (habit_id, session["user_id"]),
    ).fetchone()
    if not habit:
        conn.close()
        flash("Привычка не найдена")
        return redirect(url_for("habits.index"))

    today = date.today()
    dates = [(today - timedelta(days=i)).isoformat() for i in range(6, -1, -1)]

    logs = conn.execute(
        "SELECT date FROM habit_logs WHERE habit_id = ? AND date >= ?",
        (habit_id, dates[0]),
    ).fetchall()
    conn.close()

    done_dates = {row["date"] for row in logs}
    week = [{"date": d, "done": d in done_dates} for d in dates]
    completed = sum(1 for d in week if d["done"])

    return render_template(
        "stats.html",
        habit=habit,
        week=week,
        completed=completed,
    )