import os
import pandas as pd
import psycopg2
import joblib

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score
from sklearn.metrics import recall_score, f1_score

conn = psycopg2.connect(
    host=os.getenv("DB_HOST", "localhost"),
    port=os.getenv("DB_PORT", "5433"),
    database="studentdb",
    user="student",
    password=os.environ["DB_PASSWORD"]
)

cursor = conn.cursor()

cursor.execute("""
    SELECT id, study_time, absences, grade1, grade2, final_grade
    FROM students
    ORDER BY id
""")

data = pd.DataFrame(
    cursor.fetchall(),
    columns=[
        "id", "study_time", "absences",
        "grade1", "grade2", "final_grade"
    ]
)

data["passed"] = (data["final_grade"] >= 10).astype(int)

X = data[["study_time", "absences", "grade1", "grade2"]]
y = data["passed"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

model = RandomForestClassifier(
    n_estimators=100,
    random_state=42
)

model.fit(X_train, y_train)

predictions = model.predict(X_test)

print("Accuracy:", accuracy_score(y_test, predictions))
print("Precision:", precision_score(y_test, predictions))
print("Recall:", recall_score(y_test, predictions))
print("F1 Score:", f1_score(y_test, predictions))

for index, prediction in zip(X_test.index, predictions):
    cursor.execute("""
        INSERT INTO predictions (student_id, prediction)
        VALUES (%s, %s)
    """, (
        int(data.loc[index, "id"]),
        int(prediction)
    ))

conn.commit()

joblib.dump(model, "model.pkl")

print("Model basariyla egitildi.")
print("Tahminler veritabanina kaydedildi.")

cursor.close()
conn.close()