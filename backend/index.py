"""Index the English course PDFs into PostgreSQL (Chapter 2: automatic indexing).

Steps for every PDF found in pdfs/Eng/<subject>/:
  1. lexical analysis (lowercase, accents, tokenization)   -> preprocessing.py
  2. stop-word removal                                      -> preprocessing.py
  3. normalisation (Porter stemming)                        -> preprocessing.py
  4. weighting: w = tf * idf with idf = log10(N / df)       -> tfidf.py
  5. inverted file: dictionary (terms) + postings           -> PostgreSQL

Run from the repository root:  python backend/index.py
"""

import math
from pathlib import Path

from db import get_connection
from pdf_extract import has_text, read_pdf
from preprocessing import process
from tfidf import compute_df, compute_idf, compute_tf, compute_tfidf

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PDF_ROOT = PROJECT_ROOT / "pdfs"
ENGLISH_ROOT = PDF_ROOT / "Eng"


def list_pdfs() -> list[tuple[str, Path]]:
    """List PDFs under pdfs/Eng/<subject>/ as (subject name, file path) pairs."""
    found_pdfs = []
    if not ENGLISH_ROOT.exists():
        return found_pdfs
    for subject_folder in sorted(ENGLISH_ROOT.iterdir()):
        if subject_folder.is_dir():
            for pdf_file in sorted(subject_folder.glob("*.pdf")):
                found_pdfs.append((subject_folder.name, pdf_file))
    return found_pdfs


def read_collection(pdfs: list[tuple[str, Path]]) -> list[dict]:
    """Read and preprocess every PDF; return one dictionary per readable document."""
    documents = []
    for subject_name, pdf_path in pdfs:
        try:
            pages = read_pdf(pdf_path)
        except Exception as error:
            print("SKIPPED (cannot read):", pdf_path.name, error)
            continue
        if not has_text(pages):
            print("SKIPPED (no extractable text):", pdf_path.name)
            continue

        page_terms = []
        all_terms = []
        for page_text in pages:
            terms = process(page_text)
            page_terms.append(terms)
            all_terms.extend(terms)

        documents.append(
            {
                "subject": subject_name,
                "title": pdf_path.stem,
                "pdf_path": pdf_path.relative_to(PDF_ROOT).as_posix(),
                "page_count": len(pages),
                "terms": all_terms,
                "page_terms": page_terms,
            }
        )
        print("READ:", pdf_path.relative_to(PDF_ROOT).as_posix(), "-", len(all_terms), "terms")
    return documents


def vector_norm(weights: dict) -> float:
    """Return the length of a document vector: sqrt(sum of w^2)."""
    total = 0.0
    for term in weights:
        total = total + weights[term] * weights[term]
    return math.sqrt(total)


def save_index(documents: list[dict]) -> None:
    """Rebuild all tables from the preprocessed documents."""
    terms_by_document = {}
    for position in range(len(documents)):
        terms_by_document[position] = documents[position]["terms"]

    term_frequencies = compute_tf(terms_by_document)          # frequency matrix
    document_frequencies = compute_df(term_frequencies)       # df(t, C)
    inverse_frequencies = compute_idf(document_frequencies, len(documents))  # idf(t, C)
    weights = compute_tfidf(term_frequencies, inverse_frequencies)          # weight matrix

    total_frequencies = {}
    for position in term_frequencies:
        for term in term_frequencies[position]:
            if term in total_frequencies:
                total_frequencies[term] = total_frequencies[term] + term_frequencies[position][term]
            else:
                total_frequencies[term] = term_frequencies[position][term]

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "TRUNCATE TABLE page_postings, postings, terms, courses, subjects RESTART IDENTITY CASCADE"
            )

            term_rows = []
            for term in document_frequencies:
                term_rows.append(
                    (term, document_frequencies[term], total_frequencies[term], inverse_frequencies[term])
                )
            cursor.executemany(
                "INSERT INTO terms (term, df, total_frequency, idf) VALUES (%s, %s, %s, %s)",
                term_rows,
            )

            for position in range(len(documents)):
                document = documents[position]
                cursor.execute("SELECT id FROM subjects WHERE name = %s", (document["subject"],))
                subject_row = cursor.fetchone()
                if subject_row is None:
                    cursor.execute(
                        "INSERT INTO subjects (name) VALUES (%s) RETURNING id",
                        (document["subject"],),
                    )
                    subject_row = cursor.fetchone()
                subject_id = subject_row["id"]

                cursor.execute(
                    """
                    INSERT INTO courses (title, subject_id, pdf_path, page_count, term_count, vector_norm)
                    VALUES (%s, %s, %s, %s, %s, %s) RETURNING id
                    """,
                    (
                        document["title"],
                        subject_id,
                        document["pdf_path"],
                        document["page_count"],
                        len(document["terms"]),
                        vector_norm(weights[position]),
                    ),
                )
                course_id = cursor.fetchone()["id"]

                posting_rows = []
                for term in term_frequencies[position]:
                    posting_rows.append(
                        (term, course_id, term_frequencies[position][term], weights[position][term])
                    )
                cursor.executemany(
                    "INSERT INTO postings (term, course_id, tf, weight) VALUES (%s, %s, %s, %s)",
                    posting_rows,
                )

                page_rows = []
                for page_index in range(len(document["page_terms"])):
                    page_counts = compute_tf({0: document["page_terms"][page_index]})[0]
                    for term in page_counts:
                        page_rows.append((term, course_id, page_index + 1, page_counts[term]))
                cursor.executemany(
                    "INSERT INTO page_postings (term, course_id, page, tf) VALUES (%s, %s, %s, %s)",
                    page_rows,
                )

    print("Dictionary size:", len(document_frequencies), "terms")


def main() -> None:
    """Find, preprocess, weight and store every English course PDF."""
    pdfs = list_pdfs()
    print("PDF files found in pdfs/Eng:", len(pdfs))
    documents = read_collection(pdfs)
    if len(documents) == 0:
        print("Nothing to index.")
        return
    save_index(documents)
    print("Indexing complete:", len(documents), "indexed;", len(pdfs) - len(documents), "skipped")


if __name__ == "__main__":
    main()
