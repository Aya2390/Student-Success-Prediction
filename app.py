import os
import pandas as pd
import psycopg2
import joblib

from flask import Flask, render_template, request, jsonify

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


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)