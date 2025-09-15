-- Initialize the database with pgvector extension
CREATE EXTENSION IF NOT EXISTS vector;

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_feedback_tenant_id ON feedback(tenant_id);
CREATE INDEX IF NOT EXISTS idx_feedback_created_at ON feedback(created_at);
CREATE INDEX IF NOT EXISTS idx_feedback_category ON feedback(category_id);
CREATE INDEX IF NOT EXISTS idx_feedback_processed ON feedback(is_processed);
CREATE INDEX IF NOT EXISTS idx_feedback_priority ON feedback(priority_score);

CREATE INDEX IF NOT EXISTS idx_tenants_api_key ON tenants(api_key);
CREATE INDEX IF NOT EXISTS idx_tenants_domain ON tenants(domain);

CREATE INDEX IF NOT EXISTS idx_categories_tenant ON categories(tenant_id);

-- Insert default categories for new tenants
-- This will be handled by the application, but here for reference