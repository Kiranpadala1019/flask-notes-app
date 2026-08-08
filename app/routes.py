from flask import render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash

from .models import db, User, Task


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

            hashed_password = generate_password_hash(password)

            user = User(
                username=username,
                email=email,
                password=hashed_password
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
        tasks = Task.query.filter_by(user_id=current_user.id).order_by(
            Task.created_at.desc()
        ).all()

        return render_template("dashboard.html", tasks=tasks)


    @app.route("/task/add", methods=["GET", "POST"])
    @login_required
    def add_task():
        if request.method == "POST":
            title = request.form["title"]
            description = request.form["description"]
            status = request.form["status"]

            task = Task(
                title=title,
                description=description,
                status=status,
                user_id=current_user.id
            )

            db.session.add(task)
            db.session.commit()

            flash("Task added successfully.")
            return redirect(url_for("dashboard"))

        return render_template("add_task.html")


    @app.route("/task/edit/<int:task_id>", methods=["GET", "POST"])
    @login_required
    def edit_task(task_id):
        task = Task.query.get_or_404(task_id)

        if task.user_id != current_user.id:
            flash("You are not allowed to edit this task.")
            return redirect(url_for("dashboard"))

        if request.method == "POST":
            task.title = request.form["title"]
            task.description = request.form["description"]
            task.status = request.form["status"]

            db.session.commit()

            flash("Task updated successfully.")
            return redirect(url_for("dashboard"))

        return render_template("edit_task.html", task=task)


    @app.route("/task/delete/<int:task_id>", methods=["POST"])
    @login_required
    def delete_task(task_id):
        task = Task.query.get_or_404(task_id)

        if task.user_id != current_user.id:
            flash("You are not allowed to delete this task.")
            return redirect(url_for("dashboard"))

        db.session.delete(task)
        db.session.commit()

        flash("Task deleted successfully.")
        return redirect(url_for("dashboard"))