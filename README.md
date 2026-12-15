# Banco BRICS — protótipo de autenticação

Aplicação Flask demonstrativa com cadastro, login, logout, sessão autenticada e edição simples de perfil.

## Aviso
Este é um protótipo independente e não representa o Novo Banco de Desenvolvimento (NDB), os países do BRICS, um banco central ou uma instituição financeira autorizada. Não implementa contas bancárias reais, PIX, depósitos, cartões, crédito ou investimentos. Não solicite CPF, documentos, dados de cartão ou credenciais de outros serviços.

## Requisitos
- Python 3.10+
- pip

## Instalação local (Windows PowerShell)

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edite `.env` e substitua `SECRET_KEY` por uma chave aleatória longa. Exemplo para gerar:
```powershell
py -c "import secrets; print(secrets.token_hex(32))"
```

Inicie:
```powershell
py app.py
```
Acesse `http://127.0.0.1:5000`.

## PostgreSQL
A aplicação aceita `DATABASE_URL`. Exemplo:
```env
DATABASE_URL=postgresql+psycopg://usuario:senha@host:5432/banco_brics_demo
```
Configure a variável no ambiente de hospedagem. Não coloque credenciais do banco no GitHub.

## Segurança e limites
- Senhas são armazenadas com hash Werkzeug.
- Formulários POST usam proteção CSRF.
- Sessões usam cookies HttpOnly e SameSite=Lax.
- Para publicar: use HTTPS, `COOKIE_SECURE=1`, segredo forte, backups, política de privacidade, revisão de segurança e controles adicionais contra abuso.
- O cadastro não verifica a titularidade do e-mail.
