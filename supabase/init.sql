-- CredBuddy Database Schema
-- PostgreSQL / Supabase initialization script

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create ENUM types
CREATE TYPE user_role AS ENUM ('admin', 'recruiter');
CREATE TYPE certificate_status AS ENUM ('uploaded', 'processing', 'verified', 'rejected');

-- Create users table
CREATE TABLE IF NOT EXISTS users (
    user_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role user_role DEFAULT 'recruiter' NOT NULL,
    verified BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- Indexes
    CONSTRAINT email_format CHECK (email ~* '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}$')
);

CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_role ON users(role);
CREATE INDEX idx_users_created_at ON users(created_at);

-- Create certificates table
CREATE TABLE IF NOT EXISTS certificates (
    certificate_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    file_path TEXT NOT NULL,
    file_name VARCHAR(255),
    status certificate_status DEFAULT 'uploaded',
    upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- Indexes
    CONSTRAINT valid_file_path CHECK (LENGTH(file_path) > 0)
);

CREATE INDEX idx_certificates_user_id ON certificates(user_id);
CREATE INDEX idx_certificates_status ON certificates(status);
CREATE INDEX idx_certificates_upload_date ON certificates(upload_date);

-- Create verification_reports table
CREATE TABLE IF NOT EXISTS verification_reports (
    report_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    certificate_id UUID UNIQUE NOT NULL REFERENCES certificates(certificate_id) ON DELETE CASCADE,
    result VARCHAR(50) NOT NULL,
    explanation TEXT,
    confidence_score FLOAT NOT NULL,
    extracted_data TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- Constraints
    CONSTRAINT valid_confidence CHECK (confidence_score >= 0 AND confidence_score <= 1),
    CONSTRAINT valid_result CHECK (result IN ('Authentic', 'Suspicious', 'Tampered'))
);

CREATE INDEX idx_reports_certificate_id ON verification_reports(certificate_id);
CREATE INDEX idx_reports_result ON verification_reports(result);
CREATE INDEX idx_reports_created_at ON verification_reports(created_at);

-- Create audit_logs table
CREATE TABLE IF NOT EXISTS audit_logs (
    log_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    action TEXT NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    ip_address VARCHAR(45),
    user_agent VARCHAR(500)
);

CREATE INDEX idx_audit_logs_user_id ON audit_logs(user_id);
CREATE INDEX idx_audit_logs_timestamp ON audit_logs(timestamp);

-- NOTE: No seed users are created. The first admin account must be created
-- after backend startup with:  python -m scripts.create_admin

-- Create views for analytics
CREATE OR REPLACE VIEW verification_summary AS
SELECT 
    u.user_id,
    u.name,
    u.email,
    COUNT(c.certificate_id) as total_certificates,
    COUNT(vr.report_id) as total_verifications,
    SUM(CASE WHEN vr.result = 'Authentic' THEN 1 ELSE 0 END) as authentic_count,
    SUM(CASE WHEN vr.result = 'Suspicious' THEN 1 ELSE 0 END) as suspicious_count,
    SUM(CASE WHEN vr.result = 'Tampered' THEN 1 ELSE 0 END) as tampered_count
FROM users u
LEFT JOIN certificates c ON u.user_id = c.user_id
LEFT JOIN verification_reports vr ON c.certificate_id = vr.certificate_id
GROUP BY u.user_id, u.name, u.email;

-- Create function to auto-delete old audit logs (retention: 90 days)
CREATE OR REPLACE FUNCTION cleanup_old_audit_logs()
RETURNS void AS $$
BEGIN
    DELETE FROM audit_logs 
    WHERE timestamp < CURRENT_TIMESTAMP - INTERVAL '90 days';
END;
$$ LANGUAGE plpgsql;

-- Trigger to update certificate status when report is created
CREATE OR REPLACE FUNCTION update_certificate_status_on_report()
RETURNS TRIGGER AS $$
BEGIN
    UPDATE certificates 
    SET status = CASE 
        WHEN NEW.result = 'Authentic' THEN 'verified'::certificate_status
        ELSE 'rejected'::certificate_status
    END
    WHERE certificate_id = NEW.certificate_id;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_update_certificate_status
AFTER INSERT OR UPDATE ON verification_reports
FOR EACH ROW
EXECUTE FUNCTION update_certificate_status_on_report();

-- Grant permissions (adjust as needed for your Supabase setup)
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO postgres;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO postgres;

-- Success message
DO $$
BEGIN
    RAISE NOTICE 'CredBuddy database schema initialized successfully!';
END $$;
