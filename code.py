config.py
import os

class Config:
    SECRET_KEY = os.environ.get(
        "SECRET_KEY",
        "change-this-secret-key-in-production"
    )

    SQLALCHEMY_DATABASE_URI = "sqlite:///users.db"
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"

    # Enable only when using HTTPS
    SESSION_COOKIE_SECURE = False

models.py
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin

db = SQLAlchemy()


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)

    username = db.Column(
        db.String(50),
        unique=True,
        nullable=False
    )

    email = db.Column(
        db.String(120),
        unique=True,
        nullable=False
    )

    password_hash = db.Column(
        db.String(255),
        nullable=False
    )

    two_factor_enabled = db.Column(
        db.Boolean,
        default=False
    )

    totp_secret = db.Column(
        db.String(32),
        nullable=True
    )

forms.py
from flask_wtf import FlaskForm
from wtforms import (
    StringField,
    PasswordField,
    SubmitField
)
from wtforms.validators import (
    DataRequired,
    Email,
    EqualTo,
    Length,
    Regexp
)


class RegisterForm(FlaskForm):
    username = StringField(
        "Username",
        validators=[
            DataRequired(),
            Length(min=3, max=50)
        ]
    )

    email = StringField(
        "Email",
        validators=[
            DataRequired(),
            Email()
        ]
    )

    password = PasswordField(
        "Password",
        validators=[
            DataRequired(),
            Length(min=8),
            Regexp(
                r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&]).+$",
                message=(
                    "Password must contain uppercase, lowercase, "
                    "number, and special character."
                )
            )
        ]
    )

    confirm_password = PasswordField(
        "Confirm Password",
        validators=[
            DataRequired(),
            EqualTo("password")
        ]
    )

    submit = SubmitField("Register")


class LoginForm(FlaskForm):
    email = StringField(
        "Email",
        validators=[
            DataRequired(),
            Email()
        ]
    )

    password = PasswordField(
        "Password",
        validators=[DataRequired()]
    )

    otp = StringField("OTP")

    submit = SubmitField("Login")

app.py
import io
import pyotp
import qrcode

from flask import (
    Flask,
    render_template,
    redirect,
    url_for,
    flash,
    request,
    send_file
)

from flask_login import (
    LoginManager,
    login_user,
    login_required,
    logout_user,
    current_user
)

from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

from config import Config
from models import db, User
from forms import RegisterForm, LoginForm

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)

ph = PasswordHasher()

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"

limiter = Limiter(
    key_func=get_remote_address,
    app=app,
    default_limits=["200 per day", "50 per hour"]
)


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


with app.app_context():
    db.create_all()


@app.route("/")
def home():
    return redirect(url_for("login"))


@app.route("/register", methods=["GET", "POST"])
def register():

    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    form = RegisterForm()

    if form.validate_on_submit():

        existing_user = User.query.filter_by(
            email=form.email.data.lower()
        ).first()

        if existing_user:
            flash("Email already registered.")
            return redirect(url_for("register"))

        existing_username = User.query.filter_by(
            username=form.username.data
        ).first()

        if existing_username:
            flash("Username already exists.")
            return redirect(url_for("register"))

        password_hash = ph.hash(form.password.data)

        user = User(
            username=form.username.data,
            email=form.email.data.lower(),
            password_hash=password_hash
        )

        db.session.add(user)
        db.session.commit()

        flash("Registration successful. Please log in.")
        return redirect(url_for("login"))

    return render_template("register.html", form=form)


@app.route("/login", methods=["GET", "POST"])
@limiter.limit("5 per minute")
def login():

    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    form = LoginForm()

    if form.validate_on_submit():

        user = User.query.filter_by(
            email=form.email.data.lower()
        ).first()

        if user:

            try:
                ph.verify(
                    user.password_hash,
                    form.password.data
                )

                if user.two_factor_enabled:

                    if not form.otp.data:
                        flash("Enter your OTP code.")
                        return render_template(
                            "login.html",
                            form=form
                        )

                    totp = pyotp.TOTP(user.totp_secret)

                    if not totp.verify(form.otp.data):
                        flash("Invalid OTP.")
                        return render_template(
                            "login.html",
                            form=form
                        )

                login_user(user)

                flash("Login successful.")
                return redirect(url_for("dashboard"))

            except VerifyMismatchError:
                pass

        flash("Invalid email or password.")

    return render_template("login.html", form=form)


@app.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html")


@app.route("/logout")
@login_required
def logout():

    logout_user()

    flash("Logged out successfully.")
    return redirect(url_for("login"))


@app.route("/setup-2fa")
@login_required
def setup_2fa():

    if not current_user.totp_secret:
        current_user.totp_secret = pyotp.random_base32()
        db.session.commit()

    return render_template("setup_2fa.html")


@app.route("/qr-code")
@login_required
def qr_code():

    totp = pyotp.TOTP(current_user.totp_secret)

    uri = totp.provisioning_uri(
        name=current_user.email,
        issuer_name="Secure Login System"
    )

    img = qrcode.make(uri)

    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    buffer.seek(0)

    return send_file(
        buffer,
        mimetype="image/png"
    )


@app.route("/enable-2fa")
@login_required
def enable_2fa():

    current_user.two_factor_enabled = True
    db.session.commit()

    flash("Two-factor authentication enabled.")
    return redirect(url_for("dashboard"))


if __name__ == "__main__":
    app.run(debug=True)

register.html
{% extends "base.html" %}

{% block content %}
<h2>Register</h2>

<form method="POST">
    {{ form.hidden_tag() }}

    {{ form.username.label }}
    {{ form.username() }}

    <br><br>

    {{ form.email.label }}
    {{ form.email() }}

    <br><br>

    {{ form.password.label }}
    {{ form.password() }}

    <br><br>

    {{ form.confirm_password.label }}
    {{ form.confirm_password() }}

    <br><br>

    {{ form.submit() }}
</form>

<p>
    Already have an account?
    <a href="{{ url_for('login') }}">Login</a>
</p>
{% endblock %}

login.html
{% extends "base.html" %}

{% block content %}
<h2>Login</h2>

<form method="POST">
    {{ form.hidden_tag() }}

    {{ form.email.label }}
    {{ form.email() }}

    <br><br>

    {{ form.password.label }}
    {{ form.password() }}

    <br><br>

    {{ form.otp.label }}
    {{ form.otp() }}

    <br><br>

    {{ form.submit() }}
</form>

<p>
    Don't have an account?
    <a href="{{ url_for('register') }}">Register</a>
</p>
{% endblock %}

dashboard.html
{% extends "base.html" %}

{% block content %}
<h2>Welcome, {{ current_user.username }}</h2>

{% if current_user.two_factor_enabled %}
    <p>Two-factor authentication is enabled.</p>
{% else %}
    <a href="{{ url_for('setup_2fa') }}">
        Enable 2FA
    </a>
{% endif %}

<br><br>

<a href="{{ url_for('logout') }}">
    Logout
</a>
{% endblock %}

setup_2fa.html
{% extends "base.html" %}

{% block content %}
<h2>Set Up Two-Factor Authentication</h2>

<p>Scan the QR code using your authenticator app.</p>

<img src="{{ url_for('qr_code') }}" alt="QR Code">

<br><br>

<a href="{{ url_for('enable_2fa') }}">
    Enable 2FA
</a>
{% endblock %}

