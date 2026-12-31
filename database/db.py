import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATABASE_PATH = os.path.join(
    BASE_DIR,
    "data",
    "prepnexa.db"
)


def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def create_tables():

    connection = get_connection()
    cursor = connection.cursor()

    # ==========================================
    # 1. OFFICIAL CONTENT
    # ==========================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS official_materials (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            material_type TEXT NOT NULL,
            board TEXT,
            class_level TEXT,
            subject TEXT,
            academic_year TEXT,
            title TEXT NOT NULL,
            file_path TEXT,
            uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # ==========================================
    # 2. SYLLABUS VERSIONS
    # ==========================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS syllabi (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            board TEXT,
            class_level TEXT,
            subject TEXT,
            academic_year TEXT,
            title TEXT NOT NULL,
            file_path TEXT,
            uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # ==========================================
    # 3. PREVIOUS YEAR QUESTION PAPERS
    # ==========================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS question_papers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            board TEXT,
            class_level TEXT,
            subject TEXT,
            academic_year TEXT,
            exam_year TEXT,
            title TEXT NOT NULL,
            file_path TEXT,
            uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # ==========================================
    # 4. STUDENT EXTRA MATERIAL
    # ==========================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS student_materials (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT,
            material_type TEXT,
            subject TEXT,
            title TEXT,
            file_path TEXT,
            uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    connection.close()


if __name__ == "__main__":
    create_tables()
    print("PrepNexa database created successfully!")