from flask import Flask, request, jsonify
import psycopg2
from psycopg2.extras import RealDictCursor
import time

app = Flask(__name__)

# -----------------------
# DATABASE CONNECTION
# -----------------------
def get_db_connection():
    return psycopg2.connect(
        host="db",
        database="postgres",
        user="postgres",
        password="1234",  # must match docker-compose.yml
        port="5432"
    )

# -----------------------
# INIT DATABASE
# -----------------------
def init_db():
    for i in range(10):  # retry up to 10 times
        try:
            conn = get_db_connection()
            cur = conn.cursor()
            cur.execute("""
                CREATE TABLE IF NOT EXISTS students (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(100),
                    age INT,
                    grade VARCHAR(10)
                );
            """)
            conn.commit()
            cur.close()
            conn.close()
            print("✅ Database initialized successfully.")
            return
        except Exception as e:
            print(f"⏳ Database not ready, retrying... ({i+1}/10)")
            time.sleep(3)
    print("❌ Could not connect to database.")

init_db()

# -----------------------
# API ROUTES
# -----------------------

@app.route("/students", methods=["GET"])
def get_students():
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute("SELECT * FROM students ORDER BY id;")
    students = cur.fetchall()
    cur.close()
    conn.close()
    return jsonify(students)

@app.route("/students", methods=["POST"])
def add_student():
    data = request.get_json()
    name = data.get("name")
    age = data.get("age")
    grade = data.get("grade")
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO students (name, age, grade) VALUES (%s, %s, %s);", (name, age, grade))
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({"message": "Student added"}), 201

@app.route("/students/<int:id>", methods=["PUT"])
def update_student(id):
    data = request.get_json()
    name = data.get("name")
    age = data.get("age")
    grade = data.get("grade")
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("UPDATE students SET name=%s, a
