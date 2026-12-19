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

CREATE TABLE IF NOT EXISTS course_analyses (
    id SERIAL PRIMARY KEY,
    course_name VARCHAR(150) NOT NULL,
    midterm_grade NUMERIC(5,2) NOT NULL,
    final_grade NUMERIC(5,2),
    quiz_grade NUMERIC(5,2),
    project_grade NUMERIC(5,2),
    lab_grade NUMERIC(5,2),

    midterm_weight NUMERIC(5,2) NOT NULL,
    final_weight NUMERIC(5,2) NOT NULL,
    quiz_weight NUMERIC(5,2) DEFAULT 0,
    project_weight NUMERIC(5,2) DEFAULT 0,
    lab_weight NUMERIC(5,2) DEFAULT 0,

    passing_grade NUMERIC(5,2) NOT NULL,
    minimum_final_grade NUMERIC(5,2),
    absences INTEGER,
    maximum_absences INTEGER,

    letter_grade_scale JSONB NOT NULL,
    average_grade NUMERIC(5,2),
    required_final_grade NUMERIC(10,2),
    letter_grade VARCHAR(5),
    result VARCHAR(30) NOT NULL,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);