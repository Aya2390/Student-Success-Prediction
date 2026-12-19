CREATE TABLE IF NOT EXISTS students (
    id SERIAL PRIMARY KEY,
    study_time INTEGER NOT NULL,
    absences INTEGER NOT NULL,
    grade1 INTEGER NOT NULL,
    grade2 INTEGER NOT NULL,
    final_grade INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS predictions (
    id SERIAL PRIMARY KEY,
    student_id INTEGER NOT NULL REFERENCES students(id),
    prediction INTEGER NOT NULL CHECK (prediction IN (0, 1)),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);