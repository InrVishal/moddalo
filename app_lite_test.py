from flask import Flask, jsonify
import os

app = Flask(__name__)

@app.route("/")
def index():
    return jsonify({"status": "lite_online"})

if __name__ == "__main__":
    print("Starting server...")
    app.run(host="127.0.0.1", port=5000)
