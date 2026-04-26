from flask import Flask, render_template, request, jsonify
import requests
import sqlite3
from datetime import datetime

app = Flask(__name__)

# ---------------- DATABASE ----------------
def init_db():
    conn = sqlite3.connect("chat.db")
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS chats (
            user TEXT,
            bot TEXT
        )
    """)
    conn.commit()
    conn.close()

init_db()

def save_chat(user, bot):
    conn = sqlite3.connect("chat.db")
    c = conn.cursor()
    c.execute("INSERT INTO chats VALUES (?, ?)", (user, bot))
    conn.commit()
    conn.close()

def get_history():
    conn = sqlite3.connect("chat.db")
    c = conn.cursor()
    c.execute("SELECT * FROM chats ORDER BY rowid DESC LIMIT 6")
    rows = c.fetchall()
    conn.close()
    return rows


# ---------------- HOME ----------------
@app.route("/")
def home():
    return render_template("index.html")


# ---------------- CHAT ----------------
@app.route("/chat", methods=["POST"])
def chat():
    user_message = request.json["message"]

    today = datetime.now().strftime("%Y-%m-%d")

    history = get_history()
    context = ""

    for h in history:
        context += f"User: {h[0]}\nBot: {h[1]}\n"

    # 🌟 LUMEN PERSONALITY PROMPT
    prompt = f"""
You are LUMEN, a friendly AI assistant.

Personality:
- Speak like ChatGPT but more friendly and human
- Be calm, smart, and slightly casual
- Use simple English with light Tamil words sometimes (ok, hmm, seri)
- Keep answers short and clean (max 2–3 lines)
- Do not sound robotic
- reply shortly
- behave like a human
- be friendly
- Your founder name is Lavanya
-dont frequently use the word macha
-whenever the user starts th convo keep it interactive with interesting messages not a monotonous message
Current date: {today}

Conversation:
{context}

User: {user_message}
LUMEN:
"""

    response = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": "llama3:8b",
            "prompt": prompt,
            "stream": False
        }
    )

    data = response.json()
    bot_reply = data.get("response", "").strip()

    if not bot_reply:
        bot_reply = "Hmm... I didn’t get that properly 😅"

    if len(bot_reply) > 220:
        bot_reply = bot_reply[:220] + "..."

    save_chat(user_message, bot_reply)

    return jsonify({"reply": bot_reply})


if __name__ == "__main__":
   app.run(host="0.0.0.0", port=10000)