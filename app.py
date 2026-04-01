 from flask import Flask, render_template, request, redirect, session
import json
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "admin123"

UPLOAD_FOLDER = "static/upload"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

data_siswa = []


# Load Data
def load_data():
    global data_siswa
    if os.path.exists("siswa.json"):
        with open("siswa.json", "r") as file:
            data_siswa = json.load(file)


# Simpan Data
def simpan_data():
    with open("siswa.json", "w") as file:
        json.dump(data_siswa, file, indent=4)


# LOGIN
@app.route("/", methods=["GET", "POST"])
def login():

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if username == "admin" and password == "123":
            session["login"] = True
            return redirect("/dashboard")

    return render_template("login.html")


# DASHBOARD
@app.route("/dashboard")
def dashboard():

    if "login" not in session:
        return redirect("/")

    load_data()
    return render_template("index.html", data=data_siswa)


# TAMBAH DATA
@app.route("/tambah", methods=["POST"])
def tambah():

    load_data()

    nama = request.form["nama"]
    nim = request.form["nim"]
    jurusan = request.form["jurusan"]
    nilai = request.form["nilai"]

    foto = request.files["foto"]
    nama_file = ""

    if foto:
        filename = secure_filename(foto.filename)
        path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
        foto.save(path)
        nama_file = filename

    data_siswa.append({
        "nama": nama,
        "nim": nim,
        "jurusan": jurusan,
        "nilai": nilai,
        "foto": nama_file
    })

    simpan_data()

    return redirect("/dashboard")


# EDIT DATA
@app.route("/edit/<int:id>")
def edit(id):

    load_data()
    siswa = data_siswa[id]

    return render_template("edit.html", siswa=siswa, id=id)


# UPDATE DATA
@app.route("/update/<int:id>", methods=["POST"])
def update(id):

    load_data()

    data_siswa[id]["nama"] = request.form["nama"]
    data_siswa[id]["nim"] = request.form["nim"]
    data_siswa[id]["jurusan"] = request.form["jurusan"]
    data_siswa[id]["nilai"] = request.form["nilai"]

    foto = request.files["foto"]

    if foto:
        filename = secure_filename(foto.filename)
        path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
        foto.save(path)
        data_siswa[id]["foto"] = filename

    simpan_data()

    return redirect("/dashboard")


# HAPUS DATA
@app.route("/hapus/<int:id>")
def hapus(id):

    load_data()
    data_siswa.pop(id)
    simpan_data()

    return redirect("/dashboard")


# LOGOUT
@app.route("/logout")
def logout():

    session.pop("login", None)
    return redirect("/")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)