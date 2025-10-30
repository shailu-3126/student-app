from flask import Flask, jsonify, request
import psycopg2
import os
import time

app = Flask(__name__)

DB_HOST = os.getenv("DB_HOST", "postgres")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "students")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "postgres")

def get_db_connection():
    return psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD
    )

def init_db():
    for _ in range(10):  # retry until postgres is ready
        try:
            conn = get_db_connection()
            cur = conn.cursor()
            cur.execute("""
                CREATE TABLE IF NOT EXISTS students (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(100),
                    age INT
                );
            """)
            conn.commit()
            cur.close()
            conn.close()
            print("✅ Database initialized successfully.")
            return
        except Exception as e:
            print("⏳ Waiting for database...", e)
            time.sleep(3)
    raise Exception("❌ Database connection failed after several retries.")

@app.route("/students", methods=["GET"])
def get_students():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM students;")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return jsonify(rows)

@app.route("/students", methods=["POST"])
def add_student():
    data = request.get_json()
    name = data.get("name")
    age = data.get("age")
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO students (name, age) VALUES (%s, %s);", (name, age))
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({"message": "Student added successfully!"})

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=8000)
