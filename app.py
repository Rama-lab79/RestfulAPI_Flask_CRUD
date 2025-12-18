from flask import Flask, request, jsonify
import sqlite3
from flask_cors import CORS  # Tambahkan ini

app = Flask(__name__)
CORS(app)  # Aktifkan CORS agar bisa diakses dari web

def db_connection():
    conn = None
    try:
        conn = sqlite3.connect("database.db")
    except sqlite3.Error as e:
        print(e)
    return conn

@app.route('/items', methods=['GET'])
def get_items():
    conn = db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM items")
    rows = cursor.fetchall()
    items = [{"id": row[0], "name": row[1], "description": row[2]} for row in rows]
    conn.close()
    return jsonify(items)

@app.route('/items', methods=['POST'])
def create_item():
    data = request.get_json()
    name = data['name']
    description = data['description']

    conn = db_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO items (name, description) VALUES (?, ?)", (name, description))
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()

    return jsonify({"id": new_id, "name": name, "description": description}), 201

@app.route('/items/<int:id>', methods=['GET'])
def get_item(id):
    conn = db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM items WHERE id=?", (id,))
    row = cursor.fetchone()
    if not row:
        return jsonify({"error": "Item not found"}), 404
    item = {"id": row[0], "name": row[1], "description": row[2]}
    conn.close()
    return jsonify(item)

@app.route('/items/<int:id>', methods=['PUT'])
def update_item(id):
    data = request.get_json()
    name = data['name']
    description = data['description']

    conn = db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE items SET name=?, description=? WHERE id=?", (name, description, id))
    conn.commit()
    conn.close()

    return jsonify({"id": id, "name": name, "description": description})

@app.route('/items/<int:id>', methods=['DELETE'])
def delete_item(id):
    conn = db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM items WHERE id=?", (id,))
    conn.commit()
    conn.close()

    return jsonify({"message": "Item deleted successfully"})

if __name__ == '__main__':
    conn = db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT
        )
    """)
    conn.commit()
    conn.close()
    app.run(host='127.0.0.1', port=5000, debug=True)  # Jalankan di localhost