from flask import render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash

from .models import db, User, Note


def register_routes(app):

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if request.method == "POST":
            username = request.form["username"]
            email = request.form["email"]
            password = request.form["password"]

            existing_user = User.query.filter(
                (User.username == username) | (User.email == email)
            ).first()

            if existing_user:
                flash("Username or email already exists.")
                return redirect(url_for("register"))

            user = User(
                username=username,
                email=email,
                password=generate_password_hash(password)
            )

            db.session.add(user)
            db.session.commit()

            flash("Registration successful. Please login.")
            return redirect(url_for("login"))

        return render_template("register.html")


    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            email = request.form["email"]
            password = request.form["password"]

            user = User.query.filter_by(email=email).first()

            if user and check_password_hash(user.password, password):
                login_user(user)
                return redirect(url_for("dashboard"))

            flash("Invalid email or password.")

        return render_template("login.html")


    @app.route("/logout")
    @login_required
    def logout():
        logout_user()
        return redirect(url_for("login"))


    @app.route("/dashboard")
    @login_required
    def dashboard():
        notes = Note.query.filter_by(
            user_id=current_user.id
        ).order_by(Note.created_at.desc()).all()

        return render_template("dashboard.html", notes=notes)


    @app.route("/note/add", methods=["GET", "POST"])
    @login_required
    def add_note():
        if request.method == "POST":
            title = request.form["title"]
            content = request.form["content"]

            note = Note(
                title=title,
                content=content,
                user_id=current_user.id
            )

            db.session.add(note)
            db.session.commit()

            flash("Note added successfully.")
            return redirect(url_for("dashboard"))

        return render_template("add_note.html")


    @app.route("/note/edit/<int:note_id>", methods=["GET", "POST"])
    @login_required
    def edit_note(note_id):
        note = Note.query.get_or_404(note_id)

        if note.user_id != current_user.id:
            flash("You are not allowed to edit this note.")
            return redirect(url_for("dashboard"))

        if request.method == "POST":
            note.title = request.form["title"]
            note.content = request.form["content"]

            db.session.commit()

            flash("Note updated successfully.")
            return redirect(url_for("dashboard"))

        return render_template("edit_note.html", note=note)


    @app.route("/note/delete/<int:note_id>", methods=["POST"])
    @login_required
    def delete_note(note_id):
        note = Note.query.get_or_404(note_id)

        if note.user_id != current_user.id:
            flash("You are not allowed to delete this note.")
            return redirect(url_for("dashboard"))

        db.session.delete(note)
        db.session.commit()

        flash("Note deleted successfully.")
        return redirect(url_for("dashboard"))