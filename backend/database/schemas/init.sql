-- 7963 Platform Database Initialization Script
-- PostgreSQL Schema Creation

-- Enable Extensions
CREATE EXTENSION IF NOT EXISTS uuid-ossp;
CREATE EXTENSION IF NOT EXISTS pg_trgm;

-- Users Table
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(255) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    full_name VARCHAR(255),
    hashed_password VARCHAR(255) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    is_verified BOOLEAN DEFAULT FALSE,
    is_admin BOOLEAN DEFAULT FALSE,
    role VARCHAR(50) DEFAULT 'user',
    bio TEXT,
    avatar_url VARCHAR(512),
    cover_url VARCHAR(512),
    location VARCHAR(255),
    website VARCHAR(512),
    birth_date TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT users_email_check CHECK (email ~ '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}$')
);

CREATE INDEX idx_users_username ON users(username);
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_created_at ON users(created_at DESC);

-- Posts Table
CREATE TABLE IF NOT EXISTS posts (
    id SERIAL PRIMARY KEY,
    author_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(512) NOT NULL,
    content TEXT NOT NULL,
    image_url VARCHAR(512),
    video_url VARCHAR(512),
    is_published BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_posts_author_id ON posts(author_id);
CREATE INDEX idx_posts_created_at ON posts(created_at DESC);
CREATE INDEX idx_posts_published ON posts(is_published);

-- Comments Table
CREATE TABLE IF NOT EXISTS comments (
    id SERIAL PRIMARY KEY,
    post_id INTEGER NOT NULL REFERENCES posts(id) ON DELETE CASCADE,
    author_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    content TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_comments_post_id ON comments(post_id);
CREATE INDEX idx_comments_author_id ON comments(author_id);
CREATE INDEX idx_comments_created_at ON comments(created_at DESC);

-- Likes Table
CREATE TABLE IF NOT EXISTS likes (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    post_id INTEGER NOT NULL REFERENCES posts(id) ON DELETE CASCADE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id, post_id)
);

CREATE INDEX idx_likes_user_id ON likes(user_id);
CREATE INDEX idx_likes_post_id ON likes(post_id);

-- Followers Table (Association)
CREATE TABLE IF NOT EXISTS followers (
    follower_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    following_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    PRIMARY KEY (follower_id, following_id),
    CONSTRAINT no_self_follow CHECK (follower_id != following_id)
);

CREATE INDEX idx_followers_follower ON followers(follower_id);
CREATE INDEX idx_followers_following ON followers(following_id);

-- Brands Table
CREATE TABLE IF NOT EXISTS brands (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) UNIQUE NOT NULL,
    country VARCHAR(100),
    logo_url VARCHAR(512),
    website VARCHAR(512),
    founded_year INTEGER,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_brands_name ON brands(name);

-- Vehicles Table
CREATE TABLE IF NOT EXISTS vehicles (
    id SERIAL PRIMARY KEY,
    brand_id INTEGER NOT NULL REFERENCES brands(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    model VARCHAR(255) NOT NULL,
    year INTEGER NOT NULL,
    type VARCHAR(100) NOT NULL,
    engine_type VARCHAR(100),
    power DECIMAL(10, 2),
    torque DECIMAL(10, 2),
    weight DECIMAL(10, 2),
    acceleration_0_100 DECIMAL(10, 2),
    top_speed DECIMAL(10, 2),
    description TEXT,
    image_url VARCHAR(512),
    specifications JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_vehicles_brand_id ON vehicles(brand_id);
CREATE INDEX idx_vehicles_name ON vehicles(name);
CREATE INDEX idx_vehicles_type ON vehicles(type);
CREATE INDEX idx_vehicles_year ON vehicles(year DESC);

-- Tracks Table
CREATE TABLE IF NOT EXISTS tracks (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) UNIQUE NOT NULL,
    country VARCHAR(100) NOT NULL,
    city VARCHAR(100) NOT NULL,
    length DECIMAL(10, 3),
    turns INTEGER,
    elevation_change DECIMAL(10, 2),
    layout VARCHAR(255),
    type VARCHAR(100),
    description TEXT,
    image_url VARCHAR(512),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_tracks_name ON tracks(name);
CREATE INDEX idx_tracks_country ON tracks(country);
CREATE INDEX idx_tracks_type ON tracks(type);

-- Championships Table
CREATE TABLE IF NOT EXISTS championships (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    year INTEGER NOT NULL,
    sport VARCHAR(100) NOT NULL,
    description TEXT,
    image_url VARCHAR(512),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(name, year)
);

CREATE INDEX idx_championships_year ON championships(year DESC);
CREATE INDEX idx_championships_sport ON championships(sport);

-- Products Table
CREATE TABLE IF NOT EXISTS products (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    category VARCHAR(100) NOT NULL,
    price DECIMAL(12, 2) NOT NULL,
    currency VARCHAR(10) DEFAULT 'USD',
    stock INTEGER DEFAULT 0,
    image_url VARCHAR(512),
    specifications JSONB,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_products_name ON products(name);
CREATE INDEX idx_products_category ON products(category);
CREATE INDEX idx_products_is_active ON products(is_active);
CREATE INDEX idx_products_created_at ON products(created_at DESC);

-- Livestreams Table
CREATE TABLE IF NOT EXISTS livestreams (
    id SERIAL PRIMARY KEY,
    author_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    category VARCHAR(100) NOT NULL,
    thumbnail_url VARCHAR(512),
    stream_url VARCHAR(512),
    is_live BOOLEAN DEFAULT FALSE,
    viewers INTEGER DEFAULT 0,
    started_at TIMESTAMP,
    ended_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_livestreams_author_id ON livestreams(author_id);
CREATE INDEX idx_livestreams_is_live ON livestreams(is_live);
CREATE INDEX idx_livestreams_category ON livestreams(category);
CREATE INDEX idx_livestreams_created_at ON livestreams(created_at DESC);

-- Telemetry Table
CREATE TABLE IF NOT EXISTS telemetry (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    track_id INTEGER REFERENCES tracks(id) ON DELETE SET NULL,
    vehicle_id INTEGER REFERENCES vehicles(id) ON DELETE SET NULL,
    lap_time DECIMAL(10, 3),
    top_speed DECIMAL(10, 2),
    avg_speed DECIMAL(10, 2),
    gear_changes INTEGER,
    braking_distance DECIMAL(10, 2),
    cornering_speed DECIMAL(10, 2),
    data JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_telemetry_user_id ON telemetry(user_id);
CREATE INDEX idx_telemetry_track_id ON telemetry(track_id);
CREATE INDEX idx_telemetry_vehicle_id ON telemetry(vehicle_id);
CREATE INDEX idx_telemetry_created_at ON telemetry(created_at DESC);

-- Engineering Projects Table
CREATE TABLE IF NOT EXISTS engineering_projects (
    id SERIAL PRIMARY KEY,
    author_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(255) NOT NULL,
    description TEXT NOT NULL,
    category VARCHAR(100) NOT NULL,
    status VARCHAR(50) DEFAULT 'active',
    image_url VARCHAR(512),
    documentation_url VARCHAR(512),
    specifications JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_engineering_author_id ON engineering_projects(author_id);
CREATE INDEX idx_engineering_status ON engineering_projects(status);
CREATE INDEX idx_engineering_category ON engineering_projects(category);
CREATE INDEX idx_engineering_created_at ON engineering_projects(created_at DESC);

-- Create Timestamp Update Trigger
CREATE OR REPLACE FUNCTION update_timestamp()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Apply Timestamp Triggers
CREATE TRIGGER users_timestamp BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_timestamp();

CREATE TRIGGER posts_timestamp BEFORE UPDATE ON posts
    FOR EACH ROW EXECUTE FUNCTION update_timestamp();

CREATE TRIGGER comments_timestamp BEFORE UPDATE ON comments
    FOR EACH ROW EXECUTE FUNCTION update_timestamp();

CREATE TRIGGER vehicles_timestamp BEFORE UPDATE ON vehicles
    FOR EACH ROW EXECUTE FUNCTION update_timestamp();

CREATE TRIGGER products_timestamp BEFORE UPDATE ON products
    FOR EACH ROW EXECUTE FUNCTION update_timestamp();

CREATE TRIGGER engineering_timestamp BEFORE UPDATE ON engineering_projects
    FOR EACH ROW EXECUTE FUNCTION update_timestamp();

-- Create Sample Data
-- Sample Users
INSERT INTO users (username, email, full_name, hashed_password, is_active, is_verified, is_admin) 
VALUES 
    ('admin', 'admin@7963.com', 'Administrator', '$2b$12$NixWaYyW5kVQwHwNJV.v6OPST9/PgBkqquzi.Ss7KIUgO2t0jWMUe', TRUE, TRUE, TRUE),
    ('demo_user', 'demo@7963.com', 'Demo User', '$2b$12$NixWaYyW5kVQwHwNJV.v6OPST9/PgBkqquzi.Ss7KIUgO2t0jWMUe', TRUE, TRUE, FALSE)
ON CONFLICT DO NOTHING;

-- Sample Brands
INSERT INTO brands (name, country, founded_year)
VALUES 
    ('Ferrari', 'Italy', 1947),
    ('Lamborghini', 'Italy', 1963),
    ('Porsche', 'Germany', 1931),
    ('McLaren', 'UK', 1985),
    ('Bugatti', 'France', 1909)
ON CONFLICT DO NOTHING;

-- Sample Tracks
INSERT INTO tracks (name, country, city, length, turns, type)
VALUES 
    ('Circuit de Monaco', 'Monaco', 'Monte Carlo', 3.337, 19, 'street'),
    ('Silverstone Circuit', 'UK', 'Northamptonshire', 5.891, 18, 'circuit'),
    ('Monza Circuit', 'Italy', 'Monza', 5.793, 11, 'circuit'),
    ('Spa-Francorchamps', 'Belgium', 'Spa', 7.004, 19, 'circuit')
ON CONFLICT DO NOTHING;
