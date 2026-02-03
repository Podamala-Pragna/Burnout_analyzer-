import sqlite3

def analyze_data():
    conn = sqlite3.connect("burnout.db")
    cursor = conn.cursor()

    cursor.execute("SELECT screen_time, study_minutes, energy_level FROM logs")
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        return None

    screen_times = [r[0] for r in rows]
    study_minutes = [r[1] for r in rows]
    energy_levels = [r[2] for r in rows]

    avg_screen = round(sum(screen_times) / len(screen_times), 2)
    avg_study = round(sum(study_minutes) / len(study_minutes), 2)
    avg_energy = round(sum(energy_levels) / len(energy_levels), 2)

    burnout_score = (
        (avg_screen * 8) +
        ((5 - avg_energy) * 15) +
        ((avg_study / 60) * 6)
    )
    burnout_score = min(100, round(burnout_score))

    if burnout_score >= 70:
        burnout_risk = "High"
    elif burnout_score >= 40:
        burnout_risk = "Moderate"
    else:
        burnout_risk = "Low"

    return {
        "screen_time": screen_times,
        "study_minutes": study_minutes,
        "energy_levels": energy_levels,
        "avg_screen": avg_screen,
        "avg_study": avg_study,
        "avg_energy": avg_energy,
        "burnout_risk": burnout_risk,
        "burnout_score": burnout_score
    }
