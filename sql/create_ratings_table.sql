-- Create the ratings table with UUID primary key
CREATE TABLE IF NOT EXISTS ratings (
    Id VARCHAR(50) PRIMARY KEY,
    Name VARCHAR(255) NOT NULL,
    Rating FLOAT,
    Origin VARCHAR(100),
    CreatedAt TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UpdatedAt TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Add comments for documentation
COMMENT ON TABLE ratings IS 'Store ratings data imported from BigQuery';
COMMENT ON COLUMN ratings.id IS 'Primary key, auto-generated UUID';
COMMENT ON COLUMN ratings.name IS 'Name of the rated item/entity';
COMMENT ON COLUMN ratings.rating IS 'Rating value';
COMMENT ON COLUMN ratings.origin IS 'Source or category of the rating';
COMMENT ON COLUMN ratings.created_at IS 'Record creation timestamp';
COMMENT ON COLUMN ratings.updated_at IS 'Record last update timestamp';


-- Add indexes
CREATE INDEX IF NOT EXISTS idx_ratings_name ON ratings(name);

CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create trigger to automatically update updated_at
CREATE TRIGGER update_ratings_updated_at 
    BEFORE UPDATE ON ratings 
    FOR EACH ROW 
    EXECUTE FUNCTION update_updated_at_column();