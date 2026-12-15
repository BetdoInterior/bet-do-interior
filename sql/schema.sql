-- Esquema SQL de referência para PostgreSQL.
-- O app.py também cria a tabela demo_users automaticamente no primeiro deploy.
CREATE TABLE IF NOT EXISTS demo_users (
    id BIGSERIAL PRIMARY KEY,
    full_name VARCHAR(120) NOT NULL,
    username VARCHAR(40) NOT NULL UNIQUE,
    email VARCHAR(180) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN NOT NULL DEFAULT TRUE
);
CREATE INDEX IF NOT EXISTS ix_demo_users_username ON demo_users(username);
CREATE INDEX IF NOT EXISTS ix_demo_users_email ON demo_users(email);
