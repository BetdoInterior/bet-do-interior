# BANCO BRICS — protótipo independente

**Aviso obrigatório:** este projeto é uma demonstração independente de interface. Não é banco, não representa o Novo Banco de Desenvolvimento (NDB), não é afiliado ao BRICS e não possui autorização para oferecer serviços financeiros. Não solicite nem armazene CPF, RG, selfie, endereço residencial, dados bancários, cartões, chaves PIX ou senhas financeiras.

## Identidade visual e páginas
- Emblema no menu lateral: `https://i.ibb.co/gFy2HCN9/Banco-BRICS-Gold-Swoosh-Logo-1.png`
- Slide 1: `https://i.ibb.co/v6qkYP64/Banco-BRICS-Liberdade-e-Rendimento.png`
- Slide 2: `https://i.ibb.co/Ldyb3trj/Banco-BRICS-Solidez-e-Crescimento.png`
- Slide 3: `https://i.ibb.co/qMC4k4sK/Banco-BRICS-Conta-Aberta-com-Sucesso.png`
- Menu lateral funcional: Início, Visão geral, Criar acesso, Entrar, Sobre, Ajuda e Sair.
- Cadastro demonstrativo: nome, usuário, e-mail e senha exclusiva de teste.
- Login por e-mail ou usuário.
- Painel autenticado de demonstração.

Os slides mantêm a proporção original (`width: 100%; height: auto`) e não são recortados para preencher uma caixa de proporção fixa.

## Rodar localmente
1. Python 3.11+.
2. `pip install -r requirements.txt`
3. Defina `SECRET_KEY` com uma chave longa e aleatória.
4. `python app.py`
5. Abra `http://localhost:5000`.

## Railway + PostgreSQL
1. No projeto Railway, adicione um serviço PostgreSQL (`+ New` → Database → PostgreSQL).
2. No serviço web, configure `DATABASE_URL` como referência para `${{Postgres.DATABASE_URL}}` (ajuste o nome `Postgres` ao nome real do serviço).
3. Configure `SECRET_KEY` com uma chave aleatória forte.
4. Configure `COOKIE_SECURE=1` quando o site estiver publicado em HTTPS.
5. Faça deploy do repositório. O `Procfile`/`railway.toml` iniciam o Gunicorn.
6. A aplicação executa `db.create_all()` na inicialização para criar as tabelas ausentes.

### SQL manual
Se preferir criar a estrutura manualmente, abra o Query/SQL Editor do PostgreSQL na Railway e execute o conteúdo de `sql/schema.sql`. Não é necessário executar manualmente se o app já criou a tabela.

### Variáveis
- `DATABASE_URL`: conexão privada do serviço PostgreSQL da Railway.
- `SECRET_KEY`: segredo de sessão do Flask; não publique no GitHub.
- `COOKIE_SECURE`: `1` em produção HTTPS.

### Segurança
Use a conexão privada da Railway entre aplicação e banco. Não exponha o PostgreSQL publicamente sem necessidade. Faça backups antes de alterações e não use a senha administrativa do banco como credencial da aplicação.
