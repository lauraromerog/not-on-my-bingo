-- Run this in your Supabase SQL Editor
-- Go to: https://supabase.com/dashboard/project/xusbwkxlwuvicngwlveo/sql/new

CREATE TABLE IF NOT EXISTS themes (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT DEFAULT '',
    fixed_cells TEXT DEFAULT '[]',   -- JSON array of strings
    free_slots INTEGER DEFAULT 0,
    center_is_free BOOLEAN DEFAULT TRUE,
    center_text TEXT DEFAULT 'FREE',
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS cards (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    theme_id TEXT REFERENCES themes(id) ON DELETE CASCADE,
    player_name TEXT NOT NULL,
    cells TEXT DEFAULT '[]',         -- JSON array of 9 strings
    checked TEXT DEFAULT '[]',       -- JSON array of 9 booleans
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Allow anonymous read/write (for the app)
ALTER TABLE themes ENABLE ROW LEVEL SECURITY;
ALTER TABLE cards ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Allow all on themes" ON themes FOR ALL USING (true) WITH CHECK (true);
CREATE POLICY "Allow all on cards" ON cards FOR ALL USING (true) WITH CHECK (true);
