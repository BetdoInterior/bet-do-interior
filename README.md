# BANCO BRICS — protótipo demonstrativo

Este projeto é uma demonstração independente de interface e autenticação. **Não é um banco, não representa o Novo Banco de Desenvolvimento (NDB) nem qualquer instituição BRICS, e não oferece serviços financeiros reais.** Não cadastre senhas bancárias, CPF, dados de cartão ou informações financeiras reais.

## Executar localmente
1. Instale Python 3.11 ou superior.
2. Crie e ative um ambiente virtual.
3. Execute `pip install -r requirements.txt`.
4. Defina `SECRET_KEY` com uma chave aleatória longa.
5. Execute `python app.py` e abra `http://localhost:5000`.

## Publicar na Railway
- Envie estes arquivos para um repositório GitHub e conecte-o à Railway.
- Em Variables, configure `SECRET_KEY` com uma chave aleatória forte.
- Para persistência em produção, adicione um PostgreSQL e mantenha `DATABASE_URL` fornecida pela Railway.
- Configure `COOKIE_SECURE=1` quando o site estiver servido por HTTPS.
- O comando de inicialização está no `Procfile` e usa Gunicorn.

## Funcionalidades
- Página inicial com os três slides fornecidos.
- Menu lateral vertical com a arte de marca fornecida.
- Cadastro e login demonstrativos com senha armazenada em hash.
- Sessão autenticada e painel de demonstração.
- Proteção CSRF nos formulários.

O cadastro coleta apenas nome, e-mail e senha de demonstração. Não há PIX, depósitos, transferências, cartões, crédito ou integração bancária.
