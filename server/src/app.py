from flask import Flask, request

app = Flask(__name__)

USERS = {"admin": "password123"}

@app.route("/")
def home():
    return {"message": "Server is up!"}

@app.route("/data")
def data():
    return {"data": "Some info"}

@app.route("/login", methods=["POST"])
def login():
    username = request.form.get("username")
    password = request.form.get("password")

    # Attempt login
    if USERS.get(username) == password:
        return "success", 200
    return "fail", 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)