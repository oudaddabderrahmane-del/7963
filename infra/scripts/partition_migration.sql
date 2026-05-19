-- =============================================================================
-- Partition Migration Script for 7963 Platform
-- =============================================================================
-- This script creates partitions for high-traffic tables (messages, videos).
-- Run this on your PostgreSQL / Aurora cluster via psql:
--   psql -h <host> -U platform_admin -d platform7963 -f partition_migration.sql
--
-- IMPORTANT:
--   - The parent tables (messages, videos) must exist before running.
--   - These tables should already be created as partitioned tables using
--     CREATE TABLE ... PARTITION BY RANGE (created_at);
--   - Run during low-traffic windows to avoid locks on DDL.
--   - For large datasets, consider using pg_partman for automated management.
-- =============================================================================

BEGIN;

-- ---------------------------------------------------------------------------
-- Messages partitioning by month
-- ---------------------------------------------------------------------------
-- The messages table must be created as:
--   CREATE TABLE messages (...) PARTITION BY RANGE (created_at);

CREATE TABLE IF NOT EXISTS messages_2026_01 PARTITION OF messages
    FOR VALUES FROM ('2026-01-01') TO ('2026-02-01');

CREATE TABLE IF NOT EXISTS messages_2026_02 PARTITION OF messages
    FOR VALUES FROM ('2026-02-01') TO ('2026-03-01');

CREATE TABLE IF NOT EXISTS messages_2026_03 PARTITION OF messages
    FOR VALUES FROM ('2026-03-01') TO ('2026-04-01');

CREATE TABLE IF NOT EXISTS messages_2026_04 PARTITION OF messages
    FOR VALUES FROM ('2026-04-01') TO ('2026-05-01');

CREATE TABLE IF NOT EXISTS messages_2026_05 PARTITION OF messages
    FOR VALUES FROM ('2026-05-01') TO ('2026-06-01');

CREATE TABLE IF NOT EXISTS messages_2026_06 PARTITION OF messages
    FOR VALUES FROM ('2026-06-01') TO ('2026-07-01');

CREATE TABLE IF NOT EXISTS messages_2026_07 PARTITION OF messages
    FOR VALUES FROM ('2026-07-01') TO ('2026-08-01');

CREATE TABLE IF NOT EXISTS messages_2026_08 PARTITION OF messages
    FOR VALUES FROM ('2026-08-01') TO ('2026-09-01');

CREATE TABLE IF NOT EXISTS messages_2026_09 PARTITION OF messages
    FOR VALUES FROM ('2026-09-01') TO ('2026-10-01');

CREATE TABLE IF NOT EXISTS messages_2026_10 PARTITION OF messages
    FOR VALUES FROM ('2026-10-01') TO ('2026-11-01');

CREATE TABLE IF NOT EXISTS messages_2026_11 PARTITION OF messages
    FOR VALUES FROM ('2026-11-01') TO ('2026-12-01');

CREATE TABLE IF NOT EXISTS messages_2026_12 PARTITION OF messages
    FOR VALUES FROM ('2026-12-01') TO ('2027-01-01');

-- ---------------------------------------------------------------------------
-- Videos partitioning by quarter
-- ---------------------------------------------------------------------------
-- The videos table must be created as:
--   CREATE TABLE videos (...) PARTITION BY RANGE (created_at);

CREATE TABLE IF NOT EXISTS videos_2026_q1 PARTITION OF videos
    FOR VALUES FROM ('2026-01-01') TO ('2026-04-01');

CREATE TABLE IF NOT EXISTS videos_2026_q2 PARTITION OF videos
    FOR VALUES FROM ('2026-04-01') TO ('2026-07-01');

CREATE TABLE IF NOT EXISTS videos_2026_q3 PARTITION OF videos
    FOR VALUES FROM ('2026-07-01') TO ('2026-10-01');

CREATE TABLE IF NOT EXISTS videos_2026_q4 PARTITION OF videos
    FOR VALUES FROM ('2026-10-01') TO ('2027-01-01');

-- ---------------------------------------------------------------------------
-- Future partitions (pre-provision for next year)
-- ---------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS messages_2027_01 PARTITION OF messages
    FOR VALUES FROM ('2027-01-01') TO ('2027-02-01');

CREATE TABLE IF NOT EXISTS messages_2027_02 PARTITION OF messages
    FOR VALUES FROM ('2027-02-01') TO ('2027-03-01');

CREATE TABLE IF NOT EXISTS messages_2027_03 PARTITION OF messages
    FOR VALUES FROM ('2027-03-01') TO ('2027-04-01');

CREATE TABLE IF NOT EXISTS videos_2027_q1 PARTITION OF videos
    FOR VALUES FROM ('2027-01-01') TO ('2027-04-01');

COMMIT;

-- Verify partitions were created
SELECT
    parent.relname AS parent_table,
    child.relname AS partition_name,
    pg_get_expr(child.relpartbound, child.oid) AS partition_boundary
FROM pg_inherits
    JOIN pg_class parent ON pg_inherits.inhparent = parent.oid
    JOIN pg_class child ON pg_inherits.inhrelid = child.oid
WHERE parent.relname IN ('messages', 'videos')
ORDER BY parent.relname, child.relname;
