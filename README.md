# BANCO BRICS — plataforma web independente

## Conteúdo
- Flask + PostgreSQL, autenticação, perfil, notificações e administração.
- Área do cliente com conta, PIX, extrato, depósitos e investimentos educativos.
- Operações financeiras locais de teste, com registros identificados como simulados.
- Chaves PIX locais de teste; não são registradas no DICT.
- Auditoria das ações financeiras de teste.

## Limites funcionais e regulatórios
Esta é uma plataforma independente de software. Não é banco, instituição de pagamento, corretora ou participante do Pix. Não possui vínculo com o BRICS, o Novo Banco de Desenvolvimento (NDB) ou governos. Não recebe, guarda, transfere ou investe dinheiro real. O saldo é fictício; operações não são enviadas ao SPI/DICT e não têm liquidação financeira. A área de investimentos é educativa e não oferece produtos nem recomendações.

A interface mantém aviso claro sobre o ambiente de testes. Não remova esse aviso nem apresente registros locais como pagamentos, depósitos ou investimentos efetivos. Para operações reais, será necessário contratar instituição/parceiro autorizado, celebrar contratos, obter parecer jurídico-regulatório e implementar integrações homologadas e controles de segurança/compliance.

## Deploy Railway
1. Configure `SECRET_KEY` forte, `DATABASE_URL` e demais variáveis de ambiente.
2. Mantenha o comando de inicialização: `gunicorn --bind 0.0.0.0:$PORT --workers 2 --timeout 120 app:app`.
3. Faça backup antes de atualizar.
4. O `db.create_all()` cria tabelas novas, mas não altera colunas de tabelas existentes. Para este pacote, as novas tabelas são `sandbox_wallets`, `sandbox_transactions`, `sandbox_pix_keys` e `sandbox_investments`.
5. Para criar o administrador, configure `ADMIN_EMAIL` e `ADMIN_PASSWORD` (mínimo 14 caracteres) e execute uma única vez `flask --app app create-admin` pelo shell do Railway.
6. Configure SMTP para recuperação de senha por e-mail.
7. Em produção, configure rate limit com armazenamento persistente (Redis), cookies seguros (`COOKIE_SECURE=1` sob HTTPS), monitoramento, backups e revisão de segurança independente.

## Variáveis
Veja `.env.example`. Nunca compartilhe senhas, chaves ou credenciais no chat ou no repositório.
