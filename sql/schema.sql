-- Execute in Railway PostgreSQL before deploying v2 if demo_users already exists.
CREATE TABLE IF NOT EXISTS demo_users (
 id BIGSERIAL PRIMARY KEY,
 full_name VARCHAR(120) NOT NULL,
 username VARCHAR(40) NOT NULL UNIQUE,
 email VARCHAR(180) NOT NULL UNIQUE,
 password_hash VARCHAR(255) NOT NULL,
 created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);
-- Upgrade columns on an existing v1 demo_users table:
ALTER TABLE demo_users ADD COLUMN IF NOT EXISTS role VARCHAR(20) NOT NULL DEFAULT 'user';
ALTER TABLE demo_users ADD COLUMN IF NOT EXISTS is_active BOOLEAN NOT NULL DEFAULT TRUE;
ALTER TABLE demo_users ADD COLUMN IF NOT EXISTS email_verified BOOLEAN NOT NULL DEFAULT FALSE;
ALTER TABLE demo_users ADD COLUMN IF NOT EXISTS last_login_at TIMESTAMPTZ;
CREATE INDEX IF NOT EXISTS ix_demo_users_username ON demo_users(username);
CREATE INDEX IF NOT EXISTS ix_demo_users_email ON demo_users(email);

CREATE TABLE IF NOT EXISTS login_events (
 id BIGSERIAL PRIMARY KEY,
 user_id BIGINT REFERENCES demo_users(id) ON DELETE SET NULL,
 email_entered VARCHAR(180), success BOOLEAN NOT NULL,
 ip_address VARCHAR(64), user_agent VARCHAR(255),
 created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS ix_login_events_created_at ON login_events(created_at);
CREATE TABLE IF NOT EXISTS audit_logs (
 id BIGSERIAL PRIMARY KEY,
 actor_user_id BIGINT REFERENCES demo_users(id) ON DELETE SET NULL,
 action VARCHAR(100) NOT NULL, target_type VARCHAR(80),
 target_id VARCHAR(80), details VARCHAR(500),
 created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS ix_audit_logs_created_at ON audit_logs(created_at);
CREATE TABLE IF NOT EXISTS notifications (
 id BIGSERIAL PRIMARY KEY,
 user_id BIGINT NOT NULL REFERENCES demo_users(id) ON DELETE CASCADE,
 title VARCHAR(140) NOT NULL, body VARCHAR(500) NOT NULL,
 read_at TIMESTAMPTZ, created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS password_resets (
 id BIGSERIAL PRIMARY KEY,
 user_id BIGINT NOT NULL REFERENCES demo_users(id) ON DELETE CASCADE,
 token_hash VARCHAR(255) NOT NULL UNIQUE,
 expires_at TIMESTAMPTZ NOT NULL, used_at TIMESTAMPTZ,
 created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);
