-- Database tables for the course search engine (vector space model, Chapter 3).
-- Run once (see README). Safe to run again: existing tables are kept.

-- One row per subject (= one subfolder of pdfs/Eng/)
CREATE TABLE IF NOT EXISTS subjects (
    id   SERIAL PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);

-- One row per PDF course (= one document of the collection C)
CREATE TABLE IF NOT EXISTS courses (
    id          SERIAL PRIMARY KEY,
    title       TEXT NOT NULL,
    subject_id  INT NOT NULL REFERENCES subjects (id),
    pdf_path    TEXT NOT NULL UNIQUE,          -- relative to pdfs/, e.g. 'Eng/Cloud/Docker.pdf'
    page_count  INT NOT NULL,
    term_count  INT NOT NULL,                  -- number of terms after preprocessing
    vector_norm DOUBLE PRECISION NOT NULL DEFAULT 0  -- sqrt(sum of w^2), used by the cosine
);

-- Inverted file: dictionary (one row per term)
CREATE TABLE IF NOT EXISTS terms (
    term            TEXT PRIMARY KEY,
    df              INT NOT NULL,              -- number of courses containing the term
    total_frequency INT NOT NULL,              -- occurrences in all courses
    idf             DOUBLE PRECISION NOT NULL DEFAULT 0  -- log10(N / df)
);

-- Inverted file: postings (one row per term per course) = weight matrix
CREATE TABLE IF NOT EXISTS postings (
    term      TEXT NOT NULL REFERENCES terms (term),
    course_id INT NOT NULL REFERENCES courses (id) ON DELETE CASCADE,
    tf        INT NOT NULL,                    -- local weight: simple frequency
    weight    DOUBLE PRECISION NOT NULL DEFAULT 0,  -- w = tf * idf
    PRIMARY KEY (term, course_id)
);

-- Same inverted file at page level, used only to show the best page of a course
CREATE TABLE IF NOT EXISTS page_postings (
    term      TEXT NOT NULL,
    course_id INT NOT NULL REFERENCES courses (id) ON DELETE CASCADE,
    page      INT NOT NULL,
    tf        INT NOT NULL,
    PRIMARY KEY (term, course_id, page)
);

CREATE INDEX IF NOT EXISTS postings_course_id_idx ON postings (course_id);
CREATE INDEX IF NOT EXISTS page_postings_course_idx ON page_postings (course_id, term);
