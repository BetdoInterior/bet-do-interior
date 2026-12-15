import os
from datetime import datetime
from flask import Flask, render_template, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField
from wtforms.validators import DataRequired, Email, Length, EqualTo
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY")
if not app.config["SECRET_KEY"]:
    raise RuntimeError("Defina SECRET_KEY nas variáveis do serviço Railway.")

db_url = os.environ.get("DATABASE_URL", "sqlite:///banco_brics_demo.db")
if db_url.startswith("postgres://"):
    db_url = db_url.replace("postgres://", "postgresql://", 1)
app.config.update(
    SQLALCHEMY_DATABASE_URI=db_url,
    SQLALCHEMY_TRACK_MODIFICATIONS=False,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.environ.get("COOKIE_SECURE", "0") == "1",
)
db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = "entrar"
login_manager.login_message = "Faça login para acessar o ambiente demonstrativo."
login_manager.login_message_category = "info"

class User(UserMixin, db.Model):
    __tablename__ = "demo_users"
    id = db.Column(db.BigInteger().with_variant(db.Integer, "sqlite"), primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    username = db.Column(db.String(40), unique=True, nullable=False, index=True)
    email = db.Column(db.String(180), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, nullable=False, default=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class SignupForm(FlaskForm):
    full_name = StringField("Nome completo (para demonstração)", validators=[DataRequired(), Length(min=3, max=120)])
    username = StringField("Nome de usuário", validators=[DataRequired(), Length(min=3, max=40)])
    email = StringField("E-mail", validators=[DataRequired(), Email(), Length(max=180)])
    password = PasswordField("Crie uma senha de demonstração", validators=[DataRequired(), Length(min=10, message="Use pelo menos 10 caracteres.")])
    confirm = PasswordField("Confirme a senha", validators=[DataRequired(), EqualTo("password", message="As senhas não coincidem.")])
    terms = BooleanField("Li e aceito os termos do protótipo", validators=[DataRequired()])

class LoginForm(FlaskForm):
    identity = StringField("E-mail ou usuário", validators=[DataRequired(), Length(max=180)])
    password = PasswordField("Senha", validators=[DataRequired()])
    remember = BooleanField("Manter sessão")

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

@app.get("/")
def inicio():
    return render_template("index.html")

@app.route("/cadastro", methods=["GET", "POST"])
def cadastro():
    if current_user.is_authenticated:
        return redirect(url_for("painel"))
    form = SignupForm()
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        username = form.username.data.strip().lower()
        if User.query.filter((User.email == email) | (User.username == username)).first():
            flash("E-mail ou nome de usuário já cadastrado neste protótipo.", "error")
        else:
            user = User(full_name=form.full_name.data.strip(), username=username, email=email)
            user.set_password(form.password.data)
            db.session.add(user)
            db.session.commit()
            login_user(user)
            flash("Acesso demonstrativo criado.", "success")
            return redirect(url_for("painel"))
    return render_template("cadastro.html", form=form)

@app.route("/entrar", methods=["GET", "POST"])
def entrar():
    if current_user.is_authenticated:
        return redirect(url_for("painel"))
    form = LoginForm()
    if form.validate_on_submit():
        identity = form.identity.data.strip().lower()
        user = User.query.filter((User.email == identity) | (User.username == identity)).first()
        if user and user.is_active and user.check_password(form.password.data):
            login_user(user, remember=form.remember.data)
            return redirect(url_for("painel"))
        flash("Credenciais inválidas.", "error")
    return render_template("entrar.html", form=form)

@app.get("/painel")
@login_required
def painel():
    return render_template("painel.html")

@app.get("/sobre")
def sobre():
    return render_template("sobre.html")

@app.get("/ajuda")
def ajuda():
    return render_template("ajuda.html")

@app.post("/sair")
@login_required
def sair():
    logout_user()
    flash("Sessão encerrada.", "info")
    return redirect(url_for("inicio"))

@app.errorhandler(404)
def pagina_nao_encontrada(_):
    return render_template("404.html"), 404

with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
