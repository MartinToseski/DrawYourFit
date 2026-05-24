-- Migration: 001_create_images_table.sql
-- Run this in pgAdmin Query Tool or PSQL Tool to set up the images table
-- After running, load the CSV using the PSQL Tool command at the bottom

-- ============================================================
-- 1. CREATE DATABASE (run this separately if it doesn't exist)
-- ============================================================
-- CREATE DATABASE fashion_search;

-- ============================================================
-- 2. CREATE TABLE
-- ============================================================
CREATE TABLE IF NOT EXISTS images (
    image       UUID PRIMARY KEY,
    sender_id   INTEGER NOT NULL,
    label       TEXT,
    kids        BOOLEAN DEFAULT FALSE,
    faiss_index  INTEGER UNIQUE
);

-- ============================================================
-- 3. CREATE INDEXES (run after CSV is loaded for faster queries)
-- ============================================================
CREATE INDEX IF NOT EXISTS idx_images_sender_id ON images (sender_id);
CREATE INDEX IF NOT EXISTS idx_images_label     ON images (label);
CREATE INDEX IF NOT EXISTS idx_images_kids      ON images (kids);
CREATE INDEX IF NOT EXISTS idx_images_faiss     ON images (faiss_index);

-- ============================================================
-- 4. LOAD THE CSV
-- Run this in pgAdmin PSQL Tool (Tools → PSQL Tool), NOT Query Tool
-- Replace the path with wherever you saved images.csv locally
-- ============================================================

-- Windows:
-- \COPY images FROM 'C:\path\to\your\archive\images.csv' WITH (FORMAT csv, HEADER true);

-- Mac/Linux:
-- \COPY images FROM '/path/to/your/archive/images.csv' WITH (FORMAT csv, HEADER true);

-- ============================================================
-- 5. VERIFY
-- ============================================================
-- SELECT COUNT(*) FROM images;                        -- should return 5403
-- SELECT label, COUNT(*) FROM images GROUP BY label ORDER BY COUNT(*) DESC;
-- SELECT kids, COUNT(*) FROM images GROUP BY kids;
