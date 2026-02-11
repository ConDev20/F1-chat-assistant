-- Initial PostgreSQL schema (minimal for Phase 1)
CREATE TABLE IF NOT EXISTS system_info (
    id SERIAL PRIMARY KEY,
    key VARCHAR(100) UNIQUE NOT NULL,
    value TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Insert version info
INSERT INTO system_info (key, value) VALUES ('schema_version', '1.0.0')
ON CONFLICT (key) DO NOTHING;

-- Will add more tables in Phase 2 for Ergast data