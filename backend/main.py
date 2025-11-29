from flask import Flask, request, jsonify, send_from_directory
from python_aternos import Client
from flask_cors import CORS
import os

app = Flask(__name__)
CORS(app)  # allows cross-origin requests if needed

# Load credentials
USER = os.getenv("aAternossetup")
PASS = os.getenv("********")
SECRET = os.getenv("SECRET")

# Cache server object
server = None

def get_server():
    global server
    if server is None:
        client = Client.from_credentials(USER, PASS)
        servers = client.list_servers()
        if not servers:
            raise Exception("No Aternos server found")
        server = servers[0]
    return server

# Serve HTML
@app.route("/")
def index():
    return send_from_directory("static", "panel.html")

# Command API
@app.route("/command", methods=["POST"])
def command():
    data = request.get_json(force=True)
    cmd = data.get("cmd","").strip().lower()
    token = data.get("token","")

    if token != SECRET:
        return jsonify({"ok": False, "msg": "unauthorized"}), 403

    try:
        serv = get_server()
        if cmd == "!start":
            serv.start()
            return jsonify({"ok": True, "msg": "Server started"})
        elif cmd == "!stop":
            serv.stop()
            return jsonify({"ok": True, "msg": "Server stopped"})
        elif cmd == "!status":
            serv.fetch()
            return jsonify({"ok": True, "status": serv.status, "address": serv.address})
        else:
            return jsonify({"ok": False, "msg": "Unknown command"})
    except Exception as e:
        return jsonify({"ok": False, "msg": str(e)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
