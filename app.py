import os
import json
from flask import Flask, render_template, request, jsonify
import urllib.parse
from shapez_parser import decode_savegame, encode_savegame

app = Flask(__name__)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/decode", methods=["POST"])
def api_decode():
    try:
        file = request.files.get("file")
        if not file:
            return jsonify({"error": "No file uploaded"}), 400
        content = file.read().decode('utf-8')
        decoded = decode_savegame(content)
        return jsonify({"success": True, "data": decoded})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/encode", methods=["POST"])
def api_encode():
    try:
        data = request.json
        if not data:
            return jsonify({"error": "No JSON payload provided"}), 400
        encoded = encode_savegame(data)
        return jsonify({"success": True, "encoded": encoded})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True, port=8000)
