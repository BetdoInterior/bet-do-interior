# BANCO BRICS v2 — protótipo independente

**Aviso:** interface demonstrativa independente, não é banco, não representa o NDB nem qualquer instituição BRICS e não oferece serviços financeiros. Não colete CPF, documentos, dados bancários, cartões, PIX ou senhas financeiras reais.

## Incluído
- Cadastro e login demonstrativos.
- Painel de usuário e notificações internas.
- Recuperação de senha por token temporário enviado por e-mail.
- SMTP configurável por variáveis.
- Painel administrativo exclusivo: indicadores, usuários, ativar/desativar, auditoria e histórico de login.
- Proteção CSRF, hash de senha, limite de tentativas, sessões seguras.
- PostgreSQL e `sql/schema.sql`.
- Flask-Migrate para evolução do esquema.

## Railway
1. Adicione PostgreSQL ao projeto.
2. Na aplicação configure `DATABASE_URL` como referência `${{Postgres.DATABASE_URL}}` (ajuste o nome do serviço).
3. Configure `SECRET_KEY` forte e única.
4. Configure `COOKIE_SECURE=1` em HTTPS.
5. Configure as variáveis SMTP para habilitar e-mails.
6. Configure `ADMIN_EMAIL`, `ADMIN_PASSWORD` (mínimo 14 caracteres), `ADMIN_NAME` e `ADMIN_USERNAME`.
7. Faça deploy. O comando `railway.toml` executa `flask --app app create-admin` antes do Gunicorn; o comando cria/atualiza o administrador informado pelas variáveis.

**Importante:** o comando de provisionamento atualiza a senha administrativa a cada deploy. Mantenha `ADMIN_PASSWORD` secreta e estável nas variáveis Railway. Se preferir, remova `flask --app app create-admin &&` do `startCommand` depois que o administrador for criado, para evitar redefinição em cada reinício.

### E-mail
Configure:
- `MAIL_SERVER`, `MAIL_PORT`
- `MAIL_USE_TLS=1` normalmente para SMTP STARTTLS
- `MAIL_USE_SSL=0` normalmente com porta 587
- `MAIL_USERNAME`, `MAIL_PASSWORD`
- `MAIL_DEFAULT_SENDER`

O envio é ignorado com aviso no log se SMTP não estiver configurado. Teste com um endereço seu antes de produção.

### SQL
`sql/schema.sql` é idempotente e também atualiza a tabela `demo_users` da versão anterior com `role`, `email_verified` e `last_login_at`. **Como `db.create_all()` não altera colunas de tabelas existentes, execute `sql/schema.sql` no Query do PostgreSQL antes do primeiro deploy v2.** Para alterações futuras, use Flask-Migrate:
```
flask --app app db init
flask --app app db migrate -m "descricao"
flask --app app db upgrade
```
Não execute `db init` novamente se a pasta `migrations` já existir.

### Administrador
Use um e-mail controlado por você e senha forte exclusiva. Não compartilhe valores de variáveis nem credenciais em chats. A rota `/admin` exige `role=admin`.

## Painel do usuário (v2.1)
- `/painel` e `/perfil` exigem autenticação (`login_required`).
- Os links pessoais só aparecem no menu quando há sessão autenticada.
- O painel mostra dados de acesso demonstrativo, notificações e atalhos; não contém saldo ou movimentações financeiras.
\n\n## Página inicial aprimorada\nInclui slides no topo (proporção original preservada), emblema na lateral, menu vertical por seções, apresentação detalhada, recursos demonstrativos, aviso de segurança e perguntas frequentes. O menu exibe as áreas pessoais após autenticação e links administrativos somente para perfil admin.\n\n## Limites do protótipo\nProjeto independente para demonstração de interface e gestão de usuários. Não representa banco, não possui vínculo com NDB/BRICS e não processa dinheiro nem oferece serviços financeiros reais. Utilize apenas dados fictícios e senhas exclusivas.\n