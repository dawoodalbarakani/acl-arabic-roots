PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS sources (
 id INTEGER PRIMARY KEY, code TEXT NOT NULL UNIQUE, title TEXT NOT NULL, author TEXT, edition TEXT, publisher TEXT, publication_year TEXT,
 source_type TEXT NOT NULL CHECK(source_type IN ('classical_dictionary','modern_dictionary','corpus','research','digital_tool')),
 url TEXT, license TEXT, bibliographic_note TEXT, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS roots (
 id INTEGER PRIMARY KEY, canonical TEXT NOT NULL UNIQUE, normalized TEXT NOT NULL UNIQUE,
 radical_count INTEGER NOT NULL CHECK(radical_count BETWEEN 2 AND 6),
 radical_1 TEXT NOT NULL, radical_2 TEXT NOT NULL, radical_3 TEXT, radical_4 TEXT, radical_5 TEXT, radical_6 TEXT,
 root_type TEXT NOT NULL CHECK(root_type IN ('biliteral','triliteral','quadriliteral','quinqueliteral','hexaliteral','other')),
 status TEXT NOT NULL DEFAULT 'candidate' CHECK(status IN ('attested','neglected','disputed','candidate','rejected')),
 origin_class TEXT CHECK(origin_class IN ('arabic_inherited','arabic_derived','loanword_adapted','onomatopoeic','unknown')),
 confidence REAL CHECK(confidence IS NULL OR (confidence >= 0 AND confidence <= 1)),
 editorial_note TEXT, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
 CHECK(root_type='other' OR (radical_count=2 AND root_type='biliteral') OR (radical_count=3 AND root_type='triliteral') OR (radical_count=4 AND root_type='quadriliteral') OR (radical_count=5 AND root_type='quinqueliteral') OR (radical_count=6 AND root_type='hexaliteral'))
);
CREATE TABLE IF NOT EXISTS root_variants (
 id INTEGER PRIMARY KEY, root_id INTEGER NOT NULL REFERENCES roots(id) ON DELETE CASCADE, form TEXT NOT NULL, normalized_form TEXT NOT NULL,
 variant_type TEXT NOT NULL CHECK(variant_type IN ('orthographic','phonological','morphological','dialectal','historical','disputed')),
 note TEXT, UNIQUE(root_id, normalized_form, variant_type)
);
CREATE TABLE IF NOT EXISTS meanings (
 id INTEGER PRIMARY KEY, root_id INTEGER NOT NULL REFERENCES roots(id) ON DELETE CASCADE, meaning TEXT NOT NULL, domain TEXT,
 sense_order INTEGER NOT NULL DEFAULT 1, status TEXT NOT NULL DEFAULT 'proposed' CHECK(status IN ('verified','proposed','disputed','obsolete')), note TEXT
);
CREATE TABLE IF NOT EXISTS patterns (id INTEGER PRIMARY KEY, pattern TEXT NOT NULL UNIQUE, pattern_class TEXT NOT NULL, description TEXT);
CREATE TABLE IF NOT EXISTS derivatives (
 id INTEGER PRIMARY KEY, root_id INTEGER NOT NULL REFERENCES roots(id) ON DELETE CASCADE, lemma TEXT NOT NULL, normalized_lemma TEXT NOT NULL,
 pattern_id INTEGER REFERENCES patterns(id), part_of_speech TEXT, vocalization TEXT, grammatical_note TEXT,
 UNIQUE(root_id, normalized_lemma, pattern_id)
);
CREATE TABLE IF NOT EXISTS examples (
 id INTEGER PRIMARY KEY, root_id INTEGER REFERENCES roots(id) ON DELETE SET NULL, derivative_id INTEGER REFERENCES derivatives(id) ON DELETE SET NULL,
 text TEXT NOT NULL, source_location TEXT, attribution TEXT, example_type TEXT NOT NULL DEFAULT 'literary',
 CHECK(root_id IS NOT NULL OR derivative_id IS NOT NULL)
);
CREATE TABLE IF NOT EXISTS root_sources (
 root_id INTEGER NOT NULL REFERENCES roots(id) ON DELETE CASCADE, source_id INTEGER NOT NULL REFERENCES sources(id) ON DELETE RESTRICT,
 page_ref TEXT, entry_ref TEXT, evidence_type TEXT NOT NULL CHECK(evidence_type IN ('headword','explicit_root','derivative_evidence','corpus_attestation','scholarly_analysis')),
 quotation_note TEXT, verified INTEGER NOT NULL DEFAULT 0 CHECK(verified IN (0,1)),
 PRIMARY KEY(root_id, source_id, evidence_type, page_ref)
);
CREATE TABLE IF NOT EXISTS derivative_sources (
 derivative_id INTEGER NOT NULL REFERENCES derivatives(id) ON DELETE CASCADE, source_id INTEGER NOT NULL REFERENCES sources(id) ON DELETE RESTRICT,
 page_ref TEXT, entry_ref TEXT, verified INTEGER NOT NULL DEFAULT 0 CHECK(verified IN (0,1)), PRIMARY KEY(derivative_id, source_id, page_ref)
);
CREATE TABLE IF NOT EXISTS editorial_decisions (
 id INTEGER PRIMARY KEY, root_id INTEGER NOT NULL REFERENCES roots(id) ON DELETE CASCADE, decision TEXT NOT NULL, rationale TEXT NOT NULL,
 decided_by TEXT, decided_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, supersedes_id INTEGER REFERENCES editorial_decisions(id)
);
CREATE TABLE IF NOT EXISTS ingestion_batches (
 id INTEGER PRIMARY KEY, batch_name TEXT NOT NULL UNIQUE, source_description TEXT, imported_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
 record_count INTEGER NOT NULL DEFAULT 0, status TEXT NOT NULL DEFAULT 'staged' CHECK(status IN ('staged','validated','committed','rejected'))
);
CREATE INDEX IF NOT EXISTS idx_roots_status ON roots(status);
CREATE INDEX IF NOT EXISTS idx_roots_type ON roots(root_type);
CREATE INDEX IF NOT EXISTS idx_roots_radicals ON roots(radical_1, radical_2, radical_3, radical_4);
CREATE INDEX IF NOT EXISTS idx_variants_normalized ON root_variants(normalized_form);
CREATE INDEX IF NOT EXISTS idx_meanings_root ON meanings(root_id, sense_order);
CREATE INDEX IF NOT EXISTS idx_derivatives_lemma ON derivatives(normalized_lemma);
CREATE INDEX IF NOT EXISTS idx_root_sources_source ON root_sources(source_id, verified);
CREATE VIEW IF NOT EXISTS v_root_summary AS
 SELECT r.id,r.canonical,r.normalized,r.radical_count,r.root_type,r.status,r.confidence,
 (SELECT COUNT(*) FROM meanings m WHERE m.root_id=r.id) meaning_count,
 (SELECT COUNT(*) FROM derivatives d WHERE d.root_id=r.id) derivative_count,
 (SELECT COUNT(*) FROM root_sources s WHERE s.root_id=r.id) source_count,
 (SELECT COUNT(*) FROM root_sources s WHERE s.root_id=r.id AND s.verified=1) verified_source_count FROM roots r;
CREATE TRIGGER IF NOT EXISTS trg_roots_updated_at AFTER UPDATE ON roots FOR EACH ROW WHEN NEW.updated_at=OLD.updated_at
 BEGIN UPDATE roots SET updated_at=CURRENT_TIMESTAMP WHERE id=OLD.id; END;

-- An attested root must have at least one verified, locatable source record.
CREATE TRIGGER IF NOT EXISTS trg_attested_root_requires_evidence
BEFORE UPDATE OF status ON roots
WHEN NEW.status='attested' AND NOT EXISTS (
 SELECT 1 FROM root_sources rs
 WHERE rs.root_id=NEW.id AND rs.verified=1
 AND (NULLIF(TRIM(rs.page_ref),'') IS NOT NULL OR NULLIF(TRIM(rs.entry_ref),'') IS NOT NULL)
)
BEGIN
 SELECT RAISE(ABORT, 'attested root requires verified source evidence with page_ref or entry_ref');
END;
