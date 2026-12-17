CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS cases (
  id SERIAL PRIMARY KEY,
  title TEXT,
  court TEXT,
  decision_date DATE,
  bench_size INT,
  neutral_citation TEXT,
  source_url TEXT UNIQUE,
  pdf_path TEXT,
  parse_quality TEXT
);

CREATE TABLE IF NOT EXISTS paragraphs (
  id SERIAL PRIMARY KEY,
  case_id INT NOT NULL REFERENCES cases(id) ON DELETE CASCADE,
  para_no INT NOT NULL,
  section_type TEXT,
  text TEXT NOT NULL,
  tsv tsvector GENERATED ALWAYS AS (to_tsvector('english', text)) STORED,
  embedding vector(384),
  statute_tags TEXT[],
  UNIQUE (case_id, para_no)
);

CREATE INDEX IF NOT EXISTS paragraphs_tsv_idx ON paragraphs USING gin (tsv);
CREATE INDEX IF NOT EXISTS paragraphs_emb_idx ON paragraphs USING hnsw (embedding vector_cosine_ops);

CREATE TABLE IF NOT EXISTS statute_map (
  id SERIAL PRIMARY KEY,
  old_act TEXT, old_sec TEXT,
  new_act TEXT, new_sec TEXT,
  note TEXT
);
