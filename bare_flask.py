from flask import Flask, jsonify
from flask_cors import CORS
app = Flask(__name__)
CORS(app)
@app.route("/")
def h(): return jsonify({"msg": "bare_flask_ok"})
if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
