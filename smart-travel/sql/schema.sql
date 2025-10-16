CREATE TABLE IF NOT EXISTS poi (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL,
  lat REAL, 
  lng REAL,
  address TEXT,
  city TEXT,
  source TEXT,
  source_id TEXT,
  rating_avg REAL,
  rating_count INTEGER,
  opening_hours TEXT,
  phone TEXT,
  website TEXT,
  created_at TEXT DEFAULT (datetime('now')),
  updated_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS category (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  code TEXT UNIQUE NOT NULL,
  name TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS poi_category (
  poi_id INTEGER NOT NULL,
  category_id INTEGER NOT NULL,
  score REAL DEFAULT 1.0,
  PRIMARY KEY (poi_id, category_id),
  FOREIGN KEY (poi_id) REFERENCES poi(id) ON DELETE CASCADE,
  FOREIGN KEY (category_id) REFERENCES category(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS poi_attr (
  poi_id INTEGER NOT NULL,
  key TEXT NOT NULL,
  value TEXT,
  PRIMARY KEY (poi_id, key),
  FOREIGN KEY (poi_id) REFERENCES poi(id) ON DELETE CASCADE
);
