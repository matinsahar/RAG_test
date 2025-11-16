-- Enable pgvector extension
CREATE EXTENSION IF NOT EXISTS vector;

-- Table for storing document embeddings
CREATE TABLE IF NOT EXISTS document_embeddings (
    id SERIAL PRIMARY KEY,
    document_id VARCHAR(255) NOT NULL,
    document_name VARCHAR(255) NOT NULL,
    chunk_text TEXT NOT NULL,
    chunk_index INTEGER NOT NULL,
    embedding vector(1536),  -- OpenAI text-embedding-3-small dimension
    metadata JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create index for vector similarity search
CREATE INDEX IF NOT EXISTS document_embeddings_embedding_idx
    ON document_embeddings
    USING ivfflat (embedding vector_cosine_ops)
    WITH (lists = 100);

-- Create index for document lookup
CREATE INDEX IF NOT EXISTS document_embeddings_document_id_idx
    ON document_embeddings(document_id);

-- Table for tracking uploaded documents
CREATE TABLE IF NOT EXISTS documents (
    id SERIAL PRIMARY KEY,
    document_id VARCHAR(255) UNIQUE NOT NULL,
    filename VARCHAR(255) NOT NULL,
    file_path TEXT NOT NULL,
    file_size INTEGER,
    upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    processed BOOLEAN DEFAULT FALSE,
    chunk_count INTEGER DEFAULT 0,
    metadata JSONB
);

-- Table for chat sessions and conversation memory
CREATE TABLE IF NOT EXISTS chat_sessions (
    id SERIAL PRIMARY KEY,
    session_id VARCHAR(255) UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    message_count INTEGER DEFAULT 0
);

-- Table for storing conversation history
CREATE TABLE IF NOT EXISTS conversation_history (
    id SERIAL PRIMARY KEY,
    session_id VARCHAR(255) NOT NULL,
    role VARCHAR(50) NOT NULL,  -- 'user', 'assistant', 'system'
    content TEXT NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    metadata JSONB,
    FOREIGN KEY (session_id) REFERENCES chat_sessions(session_id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS conversation_history_session_id_idx
    ON conversation_history(session_id);

-- Sample product categories table
CREATE TABLE IF NOT EXISTS product_categories (
    id SERIAL PRIMARY KEY,
    name_en VARCHAR(100) NOT NULL,
    name_fa VARCHAR(100) NOT NULL,  -- Persian name
    description TEXT
);

-- Sample products table (with Persian support)
CREATE TABLE IF NOT EXISTS products (
    id SERIAL PRIMARY KEY,
    name_en VARCHAR(255) NOT NULL,
    name_fa VARCHAR(255) NOT NULL,  -- Persian name
    sku VARCHAR(100) UNIQUE NOT NULL,
    category_id INTEGER REFERENCES product_categories(id),
    description TEXT,
    price DECIMAL(10, 2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Sample inventory table
CREATE TABLE IF NOT EXISTS inventory (
    id SERIAL PRIMARY KEY,
    product_id INTEGER REFERENCES products(id) ON DELETE CASCADE,
    quantity INTEGER NOT NULL DEFAULT 0,
    location VARCHAR(100),
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(product_id, location)
);

-- Insert sample data (Persian and English)
INSERT INTO product_categories (name_en, name_fa, description) VALUES
    ('Beverages', 'نوشیدنی', 'Drinks and beverages'),
    ('Snacks', 'تنقلات', 'Snacks and chips'),
    ('Dairy', 'لبنیات', 'Dairy products')
ON CONFLICT DO NOTHING;

INSERT INTO products (name_en, name_fa, sku, category_id, description, price) VALUES
    ('Coca-Cola', 'کوکاکولا', 'BEV-COKE-001', 1, 'Coca-Cola Classic 330ml', 2.50),
    ('Pepsi', 'پپسی', 'BEV-PEPSI-001', 1, 'Pepsi 330ml', 2.30),
    ('Mountain Dew', 'مونتین دیو', 'BEV-DEW-001', 1, 'Mountain Dew 330ml', 2.40),
    ('Sprite', 'اسپرایت', 'BEV-SPRITE-001', 1, 'Sprite Lemon-Lime 330ml', 2.20),
    ('Lays Chips', 'چیپس لیز', 'SNK-LAYS-001', 2, 'Lays Classic Potato Chips', 3.00),
    ('Doritos', 'دوریتوس', 'SNK-DOR-001', 2, 'Doritos Nacho Cheese', 3.50),
    ('Milk', 'شیر', 'DAI-MILK-001', 3, 'Fresh Milk 1L', 4.00),
    ('Yogurt', 'ماست', 'DAI-YOG-001', 3, 'Natural Yogurt 500g', 2.80)
ON CONFLICT DO NOTHING;

INSERT INTO inventory (product_id, quantity, location) VALUES
    (1, 3, 'Warehouse A'),    -- Coca-Cola: 3 units
    (2, 15, 'Warehouse A'),   -- Pepsi: 15 units
    (3, 8, 'Warehouse A'),    -- Mountain Dew: 8 units
    (4, 12, 'Warehouse A'),   -- Sprite: 12 units
    (5, 25, 'Warehouse B'),   -- Lays: 25 units
    (6, 30, 'Warehouse B'),   -- Doritos: 30 units
    (7, 5, 'Cold Storage'),   -- Milk: 5 units
    (8, 20, 'Cold Storage')   -- Yogurt: 20 units
ON CONFLICT DO NOTHING;

-- Create function to update timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create trigger for products table
DROP TRIGGER IF EXISTS update_products_updated_at ON products;
CREATE TRIGGER update_products_updated_at
    BEFORE UPDATE ON products
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- Create trigger for chat_sessions table
DROP TRIGGER IF EXISTS update_chat_sessions_updated_at ON chat_sessions;
CREATE TRIGGER update_chat_sessions_updated_at
    BEFORE UPDATE ON chat_sessions
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

COMMENT ON TABLE document_embeddings IS 'Stores document chunks and their vector embeddings for RAG';
COMMENT ON TABLE documents IS 'Tracks uploaded documents metadata';
COMMENT ON TABLE chat_sessions IS 'Stores chat session information';
COMMENT ON TABLE conversation_history IS 'Stores conversation messages for session memory';
COMMENT ON TABLE products IS 'Product catalog with Persian and English names';
COMMENT ON TABLE inventory IS 'Product inventory tracking';
