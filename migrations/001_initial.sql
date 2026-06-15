-- Privacy-Safe Educational PDF Generator
-- Initial database schema

CREATE TABLE IF NOT EXISTS generated_documents (
    id              TEXT PRIMARY KEY,
    content_hash    TEXT NOT NULL UNIQUE,
    title           TEXT NOT NULL,
    subject         TEXT NOT NULL,
    author          TEXT NOT NULL DEFAULT 'PDF Generator',
    keywords        TEXT,
    page_count      INTEGER NOT NULL,
    char_count      INTEGER NOT NULL,
    quality_score   REAL NOT NULL,
    file_path       TEXT NOT NULL,
    file_size_bytes INTEGER NOT NULL,
    created_at      TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
    metadata_json   TEXT
);

CREATE INDEX IF NOT EXISTS idx_content_hash ON generated_documents(content_hash);
CREATE INDEX IF NOT EXISTS idx_created_at   ON generated_documents(created_at);
CREATE INDEX IF NOT EXISTS idx_subject      ON generated_documents(subject);

CREATE TABLE IF NOT EXISTS generation_log (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    document_id     TEXT NOT NULL REFERENCES generated_documents(id),
    event           TEXT NOT NULL,
    detail          TEXT,
    occurred_at     TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
);

CREATE TABLE IF NOT EXISTS dataset_versions (
    dataset_name    TEXT PRIMARY KEY,
    checksum        TEXT NOT NULL,
    record_count    INTEGER NOT NULL,
    last_loaded_at  TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
);
