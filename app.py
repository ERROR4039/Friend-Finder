from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import sqlite3

app = Flask(__name__)
app.secret_key = "your_secret_key"

DATABASE = "friendfinder.db"

# ---------- DB helpers ----------
def init_db():
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    # Users table
    c.execute('''CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE
                )''')
    # Messages table
    c.execute('''CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    chat TEXT,
                    username TEXT,
                    message TEXT
                )''')
    conn.commit()
    conn.close()

def add_user(username):
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    try:
        c.execute("INSERT INTO users (username) VALUES (?)", (username,))
        conn.commit()
    except:
        pass
    conn.close()

def add_message(chat, username, message):
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    c.execute("INSERT INTO messages (chat, username, message) VALUES (?, ?, ?)",
              (chat, username, message))
    conn.commit()
    conn.close()

def get_messages(chat):
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    c.execute("SELECT username, message FROM messages WHERE chat = ?", (chat,))
    msgs = [{"username": row[0], "message": row[1]} for row in c.fetchall()]
    conn.close()
    return msgs

# ---------- Routes ----------
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        if username:
            session["username"] = username
            add_user(username)
            return redirect(url_for("chat"))
    return render_template("index.html")

@app.route("/chat")
def chat():
    if "username" not in session:
        return redirect(url_for("login"))
    return render_template("index.html", username=session["username"])

@app.route("/get_chat/<chat_name>")
def get_chat(chat_name):
    msgs = get_messages(chat_name)
    return jsonify({"messages": [f"{m['username']}: {m['message']}" for m in msgs],
                    "members": ["Alice","Bob","Charlie"]})

@app.route("/send_message", methods=["POST"])
def send_message():
    data = request.get_json()
    chat = data["chat"]
    message = data["message"]
    username = session.get("username", "Anonymous")
    add_message(chat, username, message)
    return jsonify({"status": "ok"})

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)