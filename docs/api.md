# API contract

Base URL: `http://localhost:8000`. Search uses the vector space model: courses are ranked by cosine similarity between the query vector and each course vector (weights = tf × idf).

## Search courses

- Method: `GET`
- Path: `/search`
- Parameters: required `q` (query string); optional `subject_id` (integer)
- Example: `/search?q=vector&subject_id=1`
- JSON response:

```json
{
  "query": "vector",
  "results": [
    {
      "course": {
        "id": 1,
        "title": "Introduction to Search",
        "subject_id": 1,
        "subject": "Information Retrieval",
        "page_count": 12
      },
      "page": 3,
      "score": 0.4213
    }
  ]
}
```

`score` is the cosine similarity SIM(d, q), between 0 and 1. Results are sorted by it, highest first.

`page` is the page where the query terms have the highest tf × idf total. It is `null` if no page matches.

## List subjects

- Method: `GET`
- Path: `/subjects`
- Parameters: none
- JSON response:

```json
{
  "subjects": [{ "id": 1, "name": "Information Retrieval" }]
}
```

## List courses

- Method: `GET`
- Path: `/courses`
- Parameters: optional `subject_id` (integer)
- Example: `/courses?subject_id=1`
- JSON response:

```json
{
  "courses": [
    {
      "id": 1,
      "title": "Introduction to Search",
      "subject_id": 1,
      "subject": "Information Retrieval",
      "page_count": 12
    }
  ]
}
```

## Serve a course PDF

- Method: `GET`
- Path: `/courses/{course_id}/pdf`
- Parameters: `course_id` path parameter (integer); the browser may use `#page=N` as a URL fragment.
- Example: `/courses/1/pdf#page=3`
- Response: PDF file bytes with `Content-Type: application/pdf` (404 if the course or PDF is missing).
