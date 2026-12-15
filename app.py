import os
from datetime import datetime, timedelta
from decimal import Decimal, InvalidOperation
import uuid
from functools import wraps
from flask import Flask, render_template, redirect, url_for, flash, request, abort, has_request_context
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from flask_wtf import FlaskForm, CSRFProtect
from flask_mail import Mail, Message
from flask_migrate import Migrate
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy import or_, func
from wtforms import StringField, PasswordField, BooleanField
from wtforms.validators import DataRequired, Email, Length, EqualTo

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY")
if not app.config["SECRET_KEY"]:
    raise RuntimeError("Configure SECRET_KEY nas variáveis da Railway.")
db_url = os.environ.get("DATABASE_URL", "sqlite:///banco_brics_demo.db")
if db_url.startswith("postgres://"):
    db_url = db_url.replace("postgres://", "postgresql://", 1)
app.config.update(
    SQLALCHEMY_DATABASE_URI=db_url,
    SQLALCHEMY_TRACK_MODIFICATIONS=False,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.environ.get("COOKIE_SECURE", "0") == "1",
    MAIL_SERVER=os.environ.get("MAIL_SERVER", ""),
    MAIL_PORT=int(os.environ.get("MAIL_PORT", "587")),
    MAIL_USE_TLS=os.environ.get("MAIL_USE_TLS", "1") == "1",
    MAIL_USE_SSL=os.environ.get("MAIL_USE_SSL", "0") == "1",
    MAIL_USERNAME=os.environ.get("MAIL_USERNAME", ""),
    MAIL_PASSWORD=os.environ.get("MAIL_PASSWORD", ""),
    MAIL_DEFAULT_SENDER=os.environ.get("MAIL_DEFAULT_SENDER", ""),
)
# Habilita proteção CSRF global e disponibiliza csrf_token() nos templates.
csrf = CSRFProtect(app)

db=SQLAlchemy(app)
migrate=Migrate(app,db)
mail=Mail(app)
login_manager=LoginManager(app)
login_manager.login_view="login"
login_manager.login_message="Entre para continuar."
limiter=Limiter(get_remote_address,app=app,default_limits=[])
serializer=URLSafeTimedSerializer(app.config["SECRET_KEY"])

class User(UserMixin,db.Model):
    __tablename__="demo_users"
    id=db.Column(db.BigInteger().with_variant(db.Integer,"sqlite"),primary_key=True)
    full_name=db.Column(db.String(120),nullable=False)
    username=db.Column(db.String(40),unique=True,nullable=False,index=True)
    email=db.Column(db.String(180),unique=True,nullable=False,index=True)
    password_hash=db.Column(db.String(255),nullable=False)
    role=db.Column(db.String(20),nullable=False,default="user")
    is_active=db.Column(db.Boolean,nullable=False,default=True)
    email_verified=db.Column(db.Boolean,nullable=False,default=False)
    created_at=db.Column(db.DateTime(timezone=True),nullable=False,default=datetime.utcnow)
    last_login_at=db.Column(db.DateTime(timezone=True))
    def set_password(self,p): self.password_hash=generate_password_hash(p)
    def check_password(self,p): return check_password_hash(self.password_hash,p)

class LoginEvent(db.Model):
    __tablename__="login_events"
    id=db.Column(db.BigInteger().with_variant(db.Integer,"sqlite"),primary_key=True)
    user_id=db.Column(db.BigInteger,db.ForeignKey("demo_users.id",ondelete="SET NULL"))
    email_entered=db.Column(db.String(180))
    success=db.Column(db.Boolean,nullable=False)
    ip_address=db.Column(db.String(64))
    user_agent=db.Column(db.String(255))
    created_at=db.Column(db.DateTime(timezone=True),nullable=False,default=datetime.utcnow)

class AuditLog(db.Model):
    __tablename__="audit_logs"
    id=db.Column(db.BigInteger().with_variant(db.Integer,"sqlite"),primary_key=True)
    actor_user_id=db.Column(db.BigInteger,db.ForeignKey("demo_users.id",ondelete="SET NULL"))
    action=db.Column(db.String(100),nullable=False)
    target_type=db.Column(db.String(80))
    target_id=db.Column(db.String(80))
    details=db.Column(db.String(500))
    created_at=db.Column(db.DateTime(timezone=True),nullable=False,default=datetime.utcnow)

class Notification(db.Model):
    __tablename__="notifications"
    id=db.Column(db.BigInteger().with_variant(db.Integer,"sqlite"),primary_key=True)
    user_id=db.Column(db.BigInteger,db.ForeignKey("demo_users.id",ondelete="CASCADE"),nullable=False)
    title=db.Column(db.String(140),nullable=False)
    body=db.Column(db.String(500),nullable=False)
    read_at=db.Column(db.DateTime(timezone=True))
    created_at=db.Column(db.DateTime(timezone=True),nullable=False,default=datetime.utcnow)

class PasswordReset(db.Model):
    __tablename__="password_resets"
    id=db.Column(db.BigInteger().with_variant(db.Integer,"sqlite"),primary_key=True)
    user_id=db.Column(db.BigInteger,db.ForeignKey("demo_users.id",ondelete="CASCADE"),nullable=False)
    token_hash=db.Column(db.String(255),nullable=False,unique=True)
    expires_at=db.Column(db.DateTime(timezone=True),nullable=False)
    used_at=db.Column(db.DateTime(timezone=True))
    created_at=db.Column(db.DateTime(timezone=True),nullable=False,default=datetime.utcnow)

class SignupForm(FlaskForm):
    full_name=StringField("Nome de exibição",validators=[DataRequired(),Length(min=3,max=120)])
    username=StringField("Nome de usuário",validators=[DataRequired(),Length(min=3,max=40)])
    email=StringField("E-mail",validators=[DataRequired(),Email(),Length(max=180)])
    password=PasswordField("Senha exclusiva de demonstração",validators=[DataRequired(),Length(min=10)])
    confirm=PasswordField("Confirmar senha",validators=[DataRequired(),EqualTo("password")])
    terms=BooleanField("Entendo que este é um protótipo independente",validators=[DataRequired()])

class LoginForm(FlaskForm):
    identity=StringField("E-mail ou usuário",validators=[DataRequired()])
    password=PasswordField("Senha",validators=[DataRequired()])
    remember=BooleanField("Manter sessão")

class ResetRequestForm(FlaskForm):
    email=StringField("E-mail cadastrado",validators=[DataRequired(),Email()])

class ResetForm(FlaskForm):
    password=PasswordField("Nova senha",validators=[DataRequired(),Length(min=10)])
    confirm=PasswordField("Confirmar nova senha",validators=[DataRequired(),EqualTo("password")])

@login_manager.user_loader
def load_user(uid): return db.session.get(User,int(uid))

def audit(action,target_type=None,target_id=None,details=None):
    actor_id = current_user.id if has_request_context() and current_user.is_authenticated else None
    db.session.add(AuditLog(actor_user_id=actor_id,
        action=action,target_type=target_type,target_id=str(target_id) if target_id else None,details=details))
def send_email(to,subject,body):
    if not app.config["MAIL_SERVER"] or not app.config["MAIL_DEFAULT_SENDER"]:
        app.logger.warning("E-mail não enviado: SMTP não configurado.")
        return False
    try:
        mail.send(Message(subject=subject,recipients=[to],body=body))
        return True
    except Exception:
        app.logger.exception("Falha ao enviar e-mail.")
        return False
def admin_required(fn):
    @wraps(fn)
    @login_required
    def wrapped(*args,**kwargs):
        if current_user.role!="admin": abort(403)
        return fn(*args,**kwargs)
    return wrapped


class SandboxWallet(db.Model):
    __tablename__ = "sandbox_wallets"
    id = db.Column(db.BigInteger().with_variant(db.Integer, "sqlite"), primary_key=True)
    user_id = db.Column(db.BigInteger, db.ForeignKey("demo_users.id", ondelete="CASCADE"), nullable=False, unique=True)
    test_balance = db.Column(db.Numeric(14, 2), nullable=False, default=Decimal("0.00"))
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=datetime.utcnow)

class SandboxTransaction(db.Model):
    __tablename__ = "sandbox_transactions"
    id = db.Column(db.BigInteger().with_variant(db.Integer, "sqlite"), primary_key=True)
    user_id = db.Column(db.BigInteger, db.ForeignKey("demo_users.id", ondelete="CASCADE"), nullable=False, index=True)
    reference = db.Column(db.String(40), nullable=False, unique=True)
    kind = db.Column(db.String(30), nullable=False)
    description = db.Column(db.String(180), nullable=False)
    amount = db.Column(db.Numeric(14, 2), nullable=False)
    status = db.Column(db.String(50), nullable=False, default="SIMULADO")
    counterparty = db.Column(db.String(120))
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=datetime.utcnow, index=True)

class SandboxPixKey(db.Model):
    __tablename__ = "sandbox_pix_keys"
    id = db.Column(db.BigInteger().with_variant(db.Integer, "sqlite"), primary_key=True)
    user_id = db.Column(db.BigInteger, db.ForeignKey("demo_users.id", ondelete="CASCADE"), nullable=False, index=True)
    key_type = db.Column(db.String(20), nullable=False)
    key_value = db.Column(db.String(180), nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=datetime.utcnow)


def _wallet_for(user_id):
    wallet = SandboxWallet.query.filter_by(user_id=user_id).first()
    if wallet is None:
        wallet = SandboxWallet(user_id=user_id, test_balance=Decimal("0.00"))
        db.session.add(wallet)
        db.session.commit()
    return wallet

def _amount_from_form(raw):
    try:
        value = str(raw or "").strip().replace("R$", "").replace(" ", "")
        if "," in value:
            value = value.replace(".", "").replace(",", ".")
        amount = Decimal(value)
    except (InvalidOperation, ValueError):
        raise ValueError("Informe um valor válido.")
    if not amount.is_finite() or amount <= 0 or amount > Decimal("1000000"):
        raise ValueError("Informe um valor entre R$ 0,01 e R$ 1.000.000,00.")
    return amount.quantize(Decimal("0.01"))

@app.get("/conta")
@login_required
def conta():
    wallet = _wallet_for(current_user.id)
    transactions = SandboxTransaction.query.filter_by(user_id=current_user.id).order_by(SandboxTransaction.created_at.desc()).limit(30).all()
    return render_template("finance/conta.html", wallet=wallet, transactions=transactions)

@app.get("/pix")
@login_required
def pix():
    keys = SandboxPixKey.query.filter_by(user_id=current_user.id).order_by(SandboxPixKey.created_at.desc()).all()
    return render_template("finance/pix.html", keys=keys)

@app.post("/pix/enviar")
@login_required
@limiter.limit("10 per hour")
def pix_send():
    try:
        amount = _amount_from_form(request.form.get("amount"))
        recipient = (request.form.get("recipient") or "").strip()[:120]
        key = (request.form.get("pix_key") or "").strip()[:180]
        if len(recipient) < 2 or len(key) < 3:
            raise ValueError("Informe destinatário e chave fictícia.")
        wallet = _wallet_for(current_user.id)
        if amount > Decimal(wallet.test_balance):
            raise ValueError("Saldo de teste insuficiente.")
        wallet.test_balance = Decimal(wallet.test_balance) - amount
        tx = SandboxTransaction(user_id=current_user.id, reference="TEST-" + uuid.uuid4().hex[:12].upper(),
            kind="PIX enviado", description="Transferência PIX simulada", amount=-amount,
            status="SIMULADO — NÃO ENVIADO", counterparty=recipient)
        db.session.add(tx)
        db.session.add(Notification(user_id=current_user.id, title="PIX simulado",
            body=f"Simulação de R$ {amount:.2f} para {recipient}. Nenhum valor foi transferido."))
        audit("sandbox_pix_send", "transaction", tx.reference, "Operação sem liquidação financeira")
        db.session.commit()
        flash("Simulação registrada. Nenhum PIX foi enviado ou liquidado.", "success")
    except ValueError as exc:
        db.session.rollback()
        flash(str(exc), "error")
    return redirect(url_for("pix"))

@app.post("/pix/chaves")
@login_required
@limiter.limit("10 per hour")
def pix_add_key():
    key_type = (request.form.get("key_type") or "").strip()
    key_value = (request.form.get("key_value") or "").strip()
    if key_type not in {"email", "telefone", "cpf-teste", "aleatoria"} or len(key_value) < 5 or len(key_value) > 180:
        flash("Informe um tipo e identificador de teste válidos.", "error")
    elif SandboxPixKey.query.filter_by(user_id=current_user.id, key_value=key_value).first():
        flash("Esta chave já está cadastrada.", "error")
    else:
        db.session.add(SandboxPixKey(user_id=current_user.id, key_type=key_type, key_value=key_value))
        audit("sandbox_pix_key_added", "pix_key", key_value, "Chave local de teste")
        db.session.commit()
        flash("Chave local de teste cadastrada. Não foi registrada no DICT.", "success")
    return redirect(url_for("pix"))

@app.get("/extrato")
@login_required
def extrato():
    transactions = SandboxTransaction.query.filter_by(user_id=current_user.id).order_by(SandboxTransaction.created_at.desc()).limit(200).all()
    return render_template("finance/extrato.html", transactions=transactions)

@app.route("/depositos", methods=["GET", "POST"])
@login_required
def depositos():
    if request.method == "POST":
        try:
            amount = _amount_from_form(request.form.get("amount"))
            wallet = _wallet_for(current_user.id)
            wallet.test_balance = Decimal(wallet.test_balance) + amount
            tx = SandboxTransaction(user_id=current_user.id, reference="TEST-" + uuid.uuid4().hex[:12].upper(),
                kind="Crédito de teste", description="Lançamento interno fictício", amount=amount,
                status="SIMULADO — NÃO RECEBIDO", counterparty="Ambiente de testes")
            db.session.add(tx)
            audit("sandbox_credit", "transaction", tx.reference, "Crédito fictício")
            db.session.commit()
            flash("Crédito fictício registrado; nenhum dinheiro foi recebido.", "success")
        except ValueError as exc:
            db.session.rollback()
            flash(str(exc), "error")
        return redirect(url_for("depositos"))
    return render_template("finance/depositos.html")

@app.route("/investimentos", methods=["GET", "POST"])
@login_required
def investimentos():
    products = [
        {"name": "Reserva de liquidez — cenário educativo", "description": "Exemplo de estudo sobre liquidez e risco, sem oferta ou taxa disponível.", "risk": "Risco depende do produto e emissor"},
        {"name": "Renda fixa — cenário educativo", "description": "Exemplo para compreender prazo, liquidez e risco de crédito.", "risk": "Pode haver riscos e condições distintas"},
        {"name": "Carteira diversificada — cenário educativo", "description": "Exemplo de diversificação e oscilação de mercado.", "risk": "Pode haver perdas"}
    ]
    return render_template("finance/investimentos.html", products=products)

@app.get("/")
def index(): return render_template("index.html")

@app.route("/cadastro",methods=["GET","POST"])
@limiter.limit("5 per hour",methods=["POST"])
def cadastro():
    if current_user.is_authenticated: return redirect(url_for("painel"))
    form=SignupForm()
    if form.validate_on_submit():
        email=form.email.data.strip().lower(); username=form.username.data.strip().lower()
        if User.query.filter(or_(User.email==email,User.username==username)).first():
            flash("E-mail ou usuário já cadastrado.","error")
        else:
            user=User(full_name=form.full_name.data.strip(),username=username,email=email)
            user.set_password(form.password.data)
            db.session.add(user); db.session.flush()
            db.session.add(Notification(user_id=user.id,title="Acesso criado",body="Seu acesso demonstrativo foi criado com sucesso."))
            audit("user_registered","user",user.id,"Novo cadastro demonstrativo")
            db.session.commit()
            send_email(user.email,"Acesso demonstrativo criado",
                f"Olá, {user.full_name}. Seu acesso ao protótipo independente foi criado. Este não é um banco e não oferece serviços financeiros.")
            login_user(user)
            flash("Acesso de demonstração criado.","success")
            return redirect(url_for("painel"))
    return render_template("cadastro.html",form=form)

@app.route("/login",methods=["GET","POST"])
@limiter.limit("10 per 15 minutes",methods=["POST"])
def login():
    if current_user.is_authenticated: return redirect(url_for("painel"))
    form=LoginForm()
    if form.validate_on_submit():
        identity=form.identity.data.strip().lower()
        user=User.query.filter(or_(User.email==identity,User.username==identity)).first()
        ok=bool(user and user.is_active and user.check_password(form.password.data))
        db.session.add(LoginEvent(user_id=user.id if user else None,email_entered=identity[:180],success=ok,
            ip_address=request.headers.get("X-Forwarded-For",request.remote_addr)[:64],
            user_agent=request.user_agent.string[:255]))
        if ok:
            user.last_login_at=datetime.utcnow()
            audit("login_success","user",user.id)
            db.session.commit(); login_user(user,remember=form.remember.data)
            return redirect(url_for("painel"))
        audit("login_failed",details="Tentativa de autenticação sem sucesso")
        db.session.commit(); flash("Credenciais inválidas ou acesso desativado.","error")
    return render_template("login.html",form=form)

@app.get("/painel")
@login_required
def painel():
    notifications=Notification.query.filter_by(user_id=current_user.id).order_by(Notification.created_at.desc()).limit(10).all()
    return render_template("painel.html",notifications=notifications)

@app.get("/perfil")
@login_required
def perfil():
    return render_template("perfil.html")

@app.post("/notificacoes/<int:nid>/lida")
@login_required
def notification_read(nid):
    n=Notification.query.filter_by(id=nid,user_id=current_user.id).first_or_404()
    n.read_at=datetime.utcnow(); db.session.commit()
    return redirect(url_for("painel"))

@app.route("/recuperar-senha",methods=["GET","POST"])
@limiter.limit("5 per hour",methods=["POST"])
def forgot_password():
    form=ResetRequestForm()
    if form.validate_on_submit():
        user=User.query.filter_by(email=form.email.data.strip().lower(),is_active=True).first()
        # Resposta neutra evita revelar se um e-mail está cadastrado.
        if user:
            token=serializer.dumps({"uid":user.id},salt="password-reset")
            token_hash=generate_password_hash(token)
            db.session.add(PasswordReset(user_id=user.id,token_hash=token_hash,expires_at=datetime.utcnow()+timedelta(minutes=30)))
            db.session.commit()
            reset_url=url_for("reset_password",token=token,_external=True)
            send_email(user.email,"Redefinição de senha — protótipo",
                f"Para redefinir sua senha demonstrativa em até 30 minutos, abra: {reset_url}\nSe não solicitou, ignore este e-mail.")
        flash("Se o endereço estiver cadastrado, enviaremos instruções para redefinir a senha.","info")
        return redirect(url_for("login"))
    return render_template("recuperar.html",form=form)

@app.route("/redefinir-senha/<token>",methods=["GET","POST"])
@limiter.limit("10 per hour",methods=["POST"])
def reset_password(token):
    try: data=serializer.loads(token,salt="password-reset",max_age=1800)
    except (BadSignature,SignatureExpired): abort(400)
    user=db.session.get(User,int(data["uid"]))
    if not user or not user.is_active: abort(400)
    records=PasswordReset.query.filter_by(user_id=user.id,used_at=None).order_by(PasswordReset.created_at.desc()).all()
    record=next((r for r in records if r.expires_at>datetime.utcnow() and check_password_hash(r.token_hash,token)),None)
    if not record: abort(400)
    form=ResetForm()
    if form.validate_on_submit():
        user.set_password(form.password.data); record.used_at=datetime.utcnow()
        audit("password_reset","user",user.id)
        db.session.commit(); flash("Senha demonstrativa atualizada.","success")
        return redirect(url_for("login"))
    return render_template("redefinir.html",form=form)

@app.get("/sobre")
def sobre(): return render_template("sobre.html")

@app.post("/sair")
@login_required
def logout():
    audit("logout","user",current_user.id); db.session.commit()
    logout_user(); return redirect(url_for("index"))

@app.get("/admin")
@admin_required
def admin_dashboard():
    total=User.query.count(); active=User.query.filter_by(is_active=True).count()
    recent=User.query.order_by(User.created_at.desc()).limit(8).all()
    login_count=LoginEvent.query.filter_by(success=True).count()
    return render_template("admin/dashboard.html",total=total,active=active,recent=recent,login_count=login_count)

@app.get("/admin/usuarios")
@admin_required
def admin_users():
    q=request.args.get("q","").strip()
    query=User.query
    if q: query=query.filter(or_(User.full_name.ilike(f"%{q}%"),User.email.ilike(f"%{q}%"),User.username.ilike(f"%{q}%")))
    users=query.order_by(User.created_at.desc()).limit(200).all()
    return render_template("admin/users.html",users=users,q=q)

@app.post("/admin/usuarios/<int:uid>/alternar")
@admin_required
def admin_toggle_user(uid):
    user=User.query.get_or_404(uid)
    if user.id==current_user.id:
        flash("Você não pode desativar seu próprio acesso administrativo.","error")
    else:
        user.is_active=not user.is_active
        audit("user_status_changed","user",user.id,"Ativo" if user.is_active else "Desativado")
        db.session.commit(); flash("Status do usuário atualizado.","success")
    return redirect(url_for("admin_users"))

@app.get("/admin/auditoria")
@admin_required
def admin_audit():
    logs=AuditLog.query.order_by(AuditLog.created_at.desc()).limit(150).all()
    return render_template("admin/audit.html",logs=logs)

@app.get("/admin/acessos")
@admin_required
def admin_logins():
    events=LoginEvent.query.order_by(LoginEvent.created_at.desc()).limit(150).all()
    return render_template("admin/logins.html",events=events)

@app.errorhandler(403)
def forbidden(_): return render_template("error.html",code=403,message="Acesso restrito à administração."),403
@app.errorhandler(404)
def not_found(_): return render_template("error.html",code=404,message="Página não encontrada."),404

with app.app_context():
    db.create_all()

@app.cli.command("create-admin")
def create_admin():
    """Cria ou promove um administrador usando variáveis ADMIN_EMAIL/ADMIN_PASSWORD."""
    email=os.environ.get("ADMIN_EMAIL","").strip().lower()
    password=os.environ.get("ADMIN_PASSWORD","")
    name=os.environ.get("ADMIN_NAME","Administrador")
    username=os.environ.get("ADMIN_USERNAME","admin").strip().lower()
    if not email or len(password)<14:
        raise SystemExit("Defina ADMIN_EMAIL e ADMIN_PASSWORD com pelo menos 14 caracteres.")
    user=User.query.filter_by(email=email).first()
    if not user:
        user=User(full_name=name,username=username,email=email)
        db.session.add(user)
    user.role="admin"; user.is_active=True; user.set_password(password)
    audit("admin_provisioned","user",user.id,"Administrador provisionado por CLI")
    db.session.commit()
    print("Administrador criado/atualizado.")
