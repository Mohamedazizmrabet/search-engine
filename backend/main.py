"""Search API: vector space model (Chapter 3) over the inverted file built by index.py."""

import math
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from backend.db import get_connection
from backend.preprocessing import process
from backend.tfidf import compute_tf

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PDF_ROOT = PROJECT_ROOT / "pdfs"

app = FastAPI(title="Course Search API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["GET"],
    allow_headers=["*"],
)


def query_vector(query_terms: list[str], idf_by_term: dict) -> dict:
    """Build the query vector: w(t, q) = tf(t, q) * idf(t, C)."""
    counts = compute_tf({0: query_terms})[0]
    vector = {}
    for term in counts:
        if term in idf_by_term:
            vector[term] = counts[term] * idf_by_term[term]
    return vector


def cosine(document_weights: dict, document_norm: float, query_weights: dict, query_norm: float) -> float:
    """SIM(d, q) = sum(w_d * w_q) / (sqrt(sum w_d^2) * sqrt(sum w_q^2))."""
    if document_norm == 0 or query_norm == 0:
        return 0.0
    dot_product = 0.0
    for term in query_weights:
        if term in document_weights:
            dot_product = dot_product + document_weights[term] * query_weights[term]
    return dot_product / (document_norm * query_norm)


def best_pages(cursor, course_ids: list[int], query_weights: dict) -> dict:
    """Return, for each course, the page where the query terms weigh the most."""
    if len(course_ids) == 0:
        return {}
    cursor.execute(
        """
        SELECT course_id, page, term, tf
        FROM page_postings
        WHERE course_id = ANY(%s) AND term = ANY(%s)
        """,
        (course_ids, list(query_weights.keys())),
    )
    page_scores = {}
    for row in cursor.fetchall():
        key = (row["course_id"], row["page"])
        if key not in page_scores:
            page_scores[key] = 0.0
        page_scores[key] = page_scores[key] + row["tf"] * query_weights[row["term"]]

    pages = {}
    best_scores = {}
    for key in page_scores:
        course_id = key[0]
        if course_id not in best_scores or page_scores[key] > best_scores[course_id]:
            best_scores[course_id] = page_scores[key]
            pages[course_id] = key[1]
    return pages


def course_data(row: dict) -> dict:
    """Convert one database course row into the public API shape."""
    return {
        "id": row["id"],
        "title": row["title"],
        "subject_id": row["subject_id"],
        "subject": row["subject"],
        "page_count": row["page_count"],
    }


@app.get("/search")
def search(q: str, subject_id: int | None = None) -> dict:
    """Rank courses by cosine similarity between the query vector and each document vector."""
    query_terms = process(q)
    if len(query_terms) == 0:
        return {"query": q, "results": []}

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT term, idf FROM terms WHERE term = ANY(%s)", (query_terms,))
            idf_by_term = {}
            for row in cursor.fetchall():
                idf_by_term[row["term"]] = row["idf"]

            query_weights = query_vector(query_terms, idf_by_term)
            query_norm = 0.0
            for term in query_weights:
                query_norm = query_norm + query_weights[term] * query_weights[term]
            query_norm = math.sqrt(query_norm)
            if query_norm == 0:
                return {"query": q, "results": []}

            sql = """
                SELECT p.term, p.weight, c.id, c.title, c.subject_id, s.name AS subject,
                       c.page_count, c.vector_norm
                FROM postings p
                JOIN courses c ON c.id = p.course_id
                JOIN subjects s ON s.id = c.subject_id
                WHERE p.term = ANY(%s)
            """
            parameters = [list(query_weights.keys())]
            if subject_id is not None:
                sql = sql + " AND c.subject_id = %s"
                parameters.append(subject_id)
            cursor.execute(sql, parameters)

            weights_by_course = {}
            course_rows = {}
            for row in cursor.fetchall():
                course_id = row["id"]
                if course_id not in weights_by_course:
                    weights_by_course[course_id] = {}
                weights_by_course[course_id][row["term"]] = row["weight"]
                course_rows[course_id] = row

            scores = {}
            for course_id in weights_by_course:
                score = cosine(
                    weights_by_course[course_id],
                    course_rows[course_id]["vector_norm"],
                    query_weights,
                    query_norm,
                )
                if score > 0:
                    scores[course_id] = score

            ranked_ids = sorted(scores, key=scores.get, reverse=True)
            pages = best_pages(cursor, ranked_ids, query_weights)

    results = []
    for course_id in ranked_ids:
        results.append(
            {
                "course": course_data(course_rows[course_id]),
                "page": pages.get(course_id),
                "score": round(scores[course_id], 4),
            }
        )
    return {"query": q, "results": results}


@app.get("/subjects")
def list_subjects() -> dict:
    """Return all subjects from PostgreSQL."""
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT id, name FROM subjects ORDER BY name")
            subjects = cursor.fetchall()
    return {"subjects": subjects}


@app.get("/courses")
def list_courses(subject_id: int | None = None) -> dict:
    """Return courses, optionally limited to one subject."""
    query = """
        SELECT c.id, c.title, c.subject_id, s.name AS subject, c.page_count
        FROM courses c
        JOIN subjects s ON s.id = c.subject_id
    """
    parameters = ()
    if subject_id is not None:
        query = query + " WHERE c.subject_id = %s"
        parameters = (subject_id,)
    query = query + " ORDER BY s.name, c.title"
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(query, parameters)
            courses = cursor.fetchall()
    return {"courses": courses}


@app.get("/courses/{course_id}/pdf")
def serve_course_pdf(course_id: int) -> FileResponse:
    """Serve the stored PDF for a course or return a 404 response."""
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT pdf_path FROM courses WHERE id = %s", (course_id,))
            course = cursor.fetchone()
    if course is None:
        raise HTTPException(status_code=404, detail="Course not found")

    pdf_file = (PDF_ROOT / course["pdf_path"]).resolve()
    if not pdf_file.is_relative_to(PDF_ROOT.resolve()) or not pdf_file.is_file():
        raise HTTPException(status_code=404, detail="PDF file not found")
    return FileResponse(
        pdf_file,
        media_type="application/pdf",
        headers={"Content-Disposition": "inline"},
    )
