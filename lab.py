from flask import Flask, jsonify, request, session
import os

dic = {"user_a" : {"role" : "member", "password" : "passwd1", "user_id" : 1, "note" : "user notes here"}, "user_b" : {"role" : "member", "password" : "passwd2", "user_id" : 2, "note" : "user not here"}, "user_c" : {"role" : "admin", "password" : "passwd3","user_id" : 3, "note" : "user note here"}}

app = Flask(__name__)
app.secret_key = os.getenv("LAB_SECRET", "dev-secret")


def current_user():
    global dic
    
    if not dic :
        return None
    logged_user = session.get("user")
    if not logged_user:
        return None
    user = dic.get(logged_user)
    return user

@app.route("/login", methods=["POST"])
def check_login():
    data = request.get_json(silent=True) or {}
    username = data.get("username")
    user = dic.get(username)
    passwd = data.get("password")
    if user and user["password"] == passwd:
        session["user"] = username
        return jsonify({"ok" : True, "user" : username}), 200
    else: 
        return jsonify({"error" : "invalid credentials"}), 401

@app.route("/logout", methods=["POST"])
def check_logout():
    session.clear()
    return jsonify({"ok" : True}), 200

@app.route("/api/me", methods = ["GET"])
def check_apime():
    user = current_user()
    if not user:
        return jsonify({"error" : "unauthorized"}), 401
    return jsonify({"user" : session.get("user"), "role" : user["role"], "user_id" : user["user_id"]}), 200

@app.route("/api/notes/<int:user_id>", methods=["GET"])
def check_apinotes(user_id):
    user = current_user()
    if not user:
        return jsonify({"error" : "unauthorized"}), 401
    vuln = os.getenv("LAB_VULN_IDOR", "1") == "1"
    
    if not vuln :
        if user["user_id"] != user_id and user["role"] != "admin":
            return jsonify({"error" : "forbidden"}), 403
        
    for v in dic.values():
        if user_id == v["user_id"]:
            return jsonify({"user_id" : user_id, "note" : v["note"]}), 200
    return jsonify({"error" : "not found here"}), 404


@app.route("/api/admin/overview")
def check_apiadmin():
    user = current_user()
    if not user:
        return jsonify({"error" : "unauthorized"}), 401
    vuln = os.getenv("LAB_VULN_ADMIN", "1") == "1"
    if not vuln:
        if user["role"] != "admin":
            return jsonify({"error" : "forbidden"}), 403
    return jsonify({"ok" : True, "secret_users" : len(dic)}), 200


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5001)





    