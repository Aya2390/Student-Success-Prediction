
import os
import pandas as pd
import psycopg2
import joblib

from flask import Flask, render_template, request, jsonify
from psycopg2.extras import Json, RealDictCursor
from contextlib import closing
from course_analysis import calculate_course_analysis

app = Flask(__name__)

model = joblib.load("model.pkl")


# Veritabani baglantisi
def get_connection():
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5433"),
        database="studentdb",
        user="student",
        password=os.environ["DB_PASSWORD"]
    )


# Ana sayfa
@app.route("/")
def home():
    return render_template("index.html")


# Ogrenci basari tahmini
@app.route("/predict", methods=["POST"])
def predict():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Gecersiz veri"}), 400

    try:
        student_id = int(data["student_id"])
    except (KeyError, ValueError, TypeError):
        return jsonify({"error": "Gecersiz ogrenci numarasi"}), 400

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT study_time, absences, grade1, grade2
        FROM students
        WHERE id = %s
    """, (student_id,))

    student = cursor.fetchone()

    if student is None:
        cursor.close()
        conn.close()
        return jsonify({"error": "Ogrenci bulunamadi"}), 404

    features = pd.DataFrame(
        [student],
        columns=["study_time", "absences", "grade1", "grade2"]
    )

    prediction = int(model.predict(features)[0])

    cursor.execute("""
        INSERT INTO predictions (student_id, prediction)
        VALUES (%s, %s)
    """, (student_id, prediction))

    conn.commit()
    cursor.close()
    conn.close()

    result = "Basarili" if prediction == 1 else "Basarisiz"

    return jsonify({
        "student_id": student_id,
        "prediction": prediction,
        "result": result
    })


# Kaydedilen tahminleri listele
@app.route("/predictions")
def get_predictions():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, student_id, prediction, created_at
        FROM predictions
        ORDER BY id DESC
    """)

    rows = cursor.fetchall()

    results = []

    for row in rows:
        results.append({
            "id": row[0],
            "student_id": row[1],
            "prediction": row[2],
            "created_at": str(row[3])
        })

    cursor.close()
    conn.close()

    return jsonify(results)


# Ders analizi sayfasi
@app.route("/course-analysis")
def course_analysis_page():
    return render_template("course_analysis.html")


# Ders analizi hesaplama ve kaydetme
@app.route("/course-analysis", methods=["POST"])
def course_analysis():
    data = request.get_json(silent=True)

    try:
        result = calculate_course_analysis(data)
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    try:
        with closing(get_connection()) as conn:
            with conn:
                with conn.cursor() as cursor:
                    cursor.execute("""
                        INSERT INTO course_analyses (
                            course_name,
                            midterm_grade,
                            final_grade,
                            quiz_grade,
                            project_grade,
                            lab_grade,
                            midterm_weight,
                            final_weight,
                            quiz_weight,
                            project_weight,
                            lab_weight,
                            passing_grade,
                            minimum_final_grade,
                            absences,
                            maximum_absences,
                            letter_grade_scale,
                            average_grade,
                            required_final_grade,
                            letter_grade,
                            result
                        )
                        VALUES (
                            %s, %s, %s, %s, %s,
                            %s, %s, %s, %s, %s,
                            %s, %s, %s, %s, %s,
                            %s, %s, %s, %s, %s
                        )
                        RETURNING id
                    """, (
                        result["course_name"],
                        result["midterm_grade"],
                        result["final_grade"],
                        result["quiz_grade"],
                        result["project_grade"],
                        result["lab_grade"],
                        result["midterm_weight"],
                        result["final_weight"],
                        result["quiz_weight"],
                        result["project_weight"],
                        result["lab_weight"],
                        result["passing_grade"],
                        result["minimum_final_grade"],
                        result["absences"],
                        result["maximum_absences"],
                        Json(result["letter_grade_scale"]),
                        result["average_grade"],
                        result["required_final_grade"],
                        result["letter_grade"],
                        result["result"]
                    ))

                    result["id"] = cursor.fetchone()[0]

    except psycopg2.Error:
        app.logger.exception("Ders analizi kaydedilemedi")
        return jsonify({
            "error": "Veritabani kayit hatasi"
        }), 500

    return jsonify(result), 201


# Kaydedilen ders analizlerini listele
@app.route("/course-analyses")
def get_course_analyses():
    try:
        with closing(get_connection()) as conn:
            with conn.cursor(
                cursor_factory=RealDictCursor
            ) as cursor:
                cursor.execute("""
                    SELECT
                        id,
                        course_name,
                        midterm_grade,
                        final_grade,
                        average_grade,
                        required_final_grade,
                        letter_grade,
                        result,
                        created_at
                    FROM course_analyses
                    ORDER BY id DESC
                    LIMIT 100
                """)

                rows = cursor.fetchall()

        results = []

        for row in rows:
            item = dict(row)

            for field in [
                "midterm_grade",
                "final_grade",
                "average_grade",
                "required_final_grade"
            ]:
                if item[field] is not None:
                    item[field] = float(item[field])

            item["created_at"] = str(item["created_at"])
            results.append(item)

        return jsonify(results)

    except psycopg2.Error:
        app.logger.exception("Ders analizleri listelenemedi")
        return jsonify({
            "error": "Veritabani okuma hatasi"
        }), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
