from flask import Flask, render_template, jsonify, request

app = Flask(__name__)

# In-memory data (for demo / free Render tier)
users_data = {}  # { username: { "friends": [], "groups": ["Main"], "friendRequests": [] } }
chats = {}       # { chat_name: { "messages": [{"sender": ..., "content": ...}], "members": [] } }

# Ensure "Main" group exists
def ensure_user(username):
    if username not in users_data:
        users_data[username] = {
            "friends": [],
            "groups": ["Main"],  # Everyone joins Main automatically
            "friendRequests": []
        }
        # Add to Main chat if it exists, else create
        if "Main" not in chats:
            chats["Main"] = {"messages": [], "members": [username]}
        elif username not in chats["Main"]["members"]:
            chats["Main"]["members"].append(username)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/get_user_data/<username>')
def get_user_data(username):
    ensure_user(username)
    all_users = list(users_data.keys())
    data = users_data[username]
    return jsonify({
        "allUsers": all_users,
        "friends": data["friends"],
        "groups": data["groups"],
        "friendRequests": data["friendRequests"]
    })

@app.route('/send_friend_request', methods=['POST'])
def send_friend_request():
    data = request.json
    sender = data['sender']
    receiver = data['receiver']
    ensure_user(sender)
    ensure_user(receiver)
    # Add to receiver's friendRequests if not already sent
    if not any(req['sender'] == sender for req in users_data[receiver]["friendRequests"]):
        users_data[receiver]["friendRequests"].append({"sender": sender})
    return jsonify({"status": "ok"})

@app.route('/accept_friend_request', methods=['POST'])
def accept_friend_request():
    data = request.json
    sender = data['sender']
    receiver = data['receiver']
    ensure_user(sender)
    ensure_user(receiver)

    # Remove the request
    users_data[receiver]["friendRequests"] = [
        req for req in users_data[receiver]["friendRequests"] if req["sender"] != sender
    ]

    # Add each other as friends
    if sender not in users_data[receiver]["friends"]:
        users_data[receiver]["friends"].append(sender)
    if receiver not in users_data[sender]["friends"]:
        users_data[sender]["friends"].append(receiver)

    # Create a private chat between them if it doesn't exist
    chat_name = f"{sender}_{receiver}"
    if chat_name not in chats and f"{receiver}_{sender}" not in chats:
        chats[chat_name] = {"messages": [], "members": [sender, receiver]}

    return jsonify({"status": "ok"})

@app.route('/get_chat/<chat_name>')
def get_chat(chat_name):
    chat = chats.get(chat_name)
    if not chat:
        # Maybe check reversed name (for private chats)
        chat = chats.get("_".join(chat_name.split("_")[::-1]))
    if not chat:
        return jsonify({"messages": [], "members": []})
    return jsonify(chat)

@app.route('/send_message', methods=['POST'])
def send_message():
    data = request.json
    sender = data['sender']
    chat_name = data['chat']
    content = data['content']
    ensure_user(sender)
    if chat_name not in chats:
        chats[chat_name] = {"messages": [], "members": [sender]}
    chats[chat_name]["messages"].append({"sender": sender, "content": content})
    # Ensure sender is a member
    if sender not in chats[chat_name]["members"]:
        chats[chat_name]["members"].append(sender)
    return jsonify({"status": "ok"})

if __name__ == "__main__":
    app.run(debug=True)