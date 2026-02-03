from flask import Flask, render_template, request, redirect, url_for, session

app = Flask(__name__)
app.secret_key = "burnout_secret_key"

# ---------- HOME ----------
@app.route("/")
def index():
    return render_template("index.html")

# ---------- QUIZ START ----------
@app.route("/quiz/start", methods=["GET", "POST"])
def quiz_start():
    if request.method == "POST":
        session.clear()
        session["gender"] = request.form["gender"]
        session["answers"] = {}
        return redirect(url_for("quiz", qno=1))
    return render_template("quiz_start.html")

# ---------- QUESTIONS ----------
quiz_questions = [
    "Do you feel tired even after sleeping or resting?",
    "Do you experience frequent body pain or headaches?",
    "Do you feel low physical energy during the day?",
    "Do you feel physically drained by the end of the day?",
    "Do you feel mentally exhausted or foggy?",
    "Do you feel overwhelmed by small tasks?",
    "Do you feel emotionally numb or detached?",
    "Do you find it hard to concentrate or think clearly?",
    "Do you procrastinate more than usual?",
    "Do you avoid tasks you normally handle easily?",
    "Do you feel irritable or impatient often?",
    "Do you feel unmotivated even for important work?"
]

# ---------- BURNOUT CALCULATION ----------
def calculate_burnout(answers):
    physical = sum(answers.get(str(i), 0) for i in range(1, 5))
    mental = sum(answers.get(str(i), 0) for i in range(5, 9))
    behavioral = sum(answers.get(str(i), 0) for i in range(9, 13))

    total = physical + mental + behavioral
    burnout_percent = round((total / 36) * 100)

    if burnout_percent >= 65:
        level = "High"
    elif burnout_percent >= 35:
        level = "Moderate"
    else:
        level = "Low"

    dominant_map = {
        "Physical": "Physical Energy",
        "Mental": "Mind & Focus",
        "Behavioral": "Daily Habits"
    }

    raw_dominant = max(
        [("Physical", physical), ("Mental", mental), ("Behavioral", behavioral)],
        key=lambda x: x[1]
    )[0]

    dominant = dominant_map[raw_dominant]

    return burnout_percent, level, dominant

# ---------- QUIZ FLOW ----------
@app.route("/quiz/<int:qno>", methods=["GET", "POST"])
def quiz(qno):
    if "answers" not in session:
        return redirect(url_for("quiz_start"))

    if request.method == "POST":
        session["answers"][str(qno)] = int(request.form["answer"])
        session.modified = True

        # ---------- LAST QUESTION → RESULT ----------
        if qno == len(quiz_questions):
            answers = session["answers"]
            gender = session.get("gender", "unspecified")

            burnout_percent, level, dominant = calculate_burnout(answers)

            # ----- BODY EFFECT -----
            if dominant == "Physical Energy":
                body_effect = (
                    "Stress appears to be affecting your physical energy. "
                    "This can feel like constant tiredness or slow recovery."
                )
                suggestions = [
                    "Prioritize consistent sleep.",
                    "Take short rest breaks during the day.",
                    "Avoid excessive screen time at night."
                ]

            elif dominant == "Mind & Focus":
                body_effect = (
                    "Stress appears to be affecting your thinking and focus. "
                    "This can show up as overthinking or mental overload."
                )
                suggestions = [
                    "Write tasks down to reduce mental load.",
                    "Focus on one task at a time.",
                    "Take short screen-free breaks."
                ]

            else:
                body_effect = (
                    "Stress appears to be affecting your daily habits. "
                    "This can show up as procrastination or low motivation."
                )
                suggestions = [
                    "Start with very small tasks.",
                    "Create simple routines, not strict schedules.",
                    "Avoid self-criticism."
                ]

            # ----- GENDER NOTE (ONLY FOR WOMEN) -----
            gender_note = None
            if gender == "female":
                if dominant == "Physical Energy":
                    gender_note = (
                        "In women, physical stress can feel stronger due to hormonal "
                        "fluctuations affecting energy and sleep. This is not a diagnosis."
                    )
                elif dominant == "Mind & Focus":
                    gender_note = (
                        "In women, prolonged mental stress can influence mood and "
                        "emotional sensitivity due to hormonal regulation. This is not a diagnosis."
                    )
                else:
                    gender_note = (
                        "In women, stress affecting habits may disrupt routine balance. "
                        "This is not a diagnosis."
                    )

            return render_template(
                "quiz_result.html",
                burnout_percent=burnout_percent,
                level=level,
                dominant=dominant,
                body_effect=body_effect,
                gender_note=gender_note,
                suggestions=suggestions
            )

        return redirect(url_for("quiz", qno=qno + 1))

    return render_template(
    "quiz.html",
    question=quiz_questions[qno - 1],
    qno=qno,
    total=len(quiz_questions),
    answers=session.get("answers", {})
)


# ---------- RUN ----------
if __name__ == "__main__":
    app.run(debug=True, port=5001)
