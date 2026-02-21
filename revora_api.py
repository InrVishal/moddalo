print("1")
import os
print("2")
import sys
print("3")
import time
print("4")
import threading
print("5")
from flask import Flask, request, jsonify
print("6")
from flask_cors import CORS
print("7")

app = Flask(__name__)
CORS(app)
print("8")

if __name__ == "__main__":
    print("9")
    app.run(host="127.0.0.1", port=5000)
