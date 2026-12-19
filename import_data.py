import os
import pandas as pd
import psycopg2

data = pd.read_csv("student-mat.csv", sep=";")

conn = psycopg2.connect(
    host=os.getenv("DB_HOST", "localhost"),
    port=os.getenv("DB_PORT", "5433"),
    database="studentdb",
    user="student",
    password=os.environ["DB_PASSWORD"]
)

cursor = conn.cursor()

cursor.execute("SELECT COUNT(*) FROM students")

if cursor.fetchone()[0] == 0:
    for index, row in data.iterrows():
        cursor.execute("""
            INSERT INTO students
            (study_time, absences, grade1, grade2, final_grade)
            VALUES (%s, %s, %s, %s, %s)
        """, (
            int(row["studytime"]),
            int(row["absences"]),
            int(row["G1"]),
            int(row["G2"]),
            int(row["G3"])
        ))

    conn.commit()

    print("Veriler basariyla aktarildi.")
    print("Toplam ogrenci sayisi:", len(data))

else:
    print("Veriler daha once aktarilmis.")

cursor.close()
conn.close()