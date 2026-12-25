import { useEffect, useState } from 'react'
import { Link, useSearchParams } from 'react-router'
import { getCoursePdfUrl, searchCourses } from '../api.js'

export default function Results() {
  const [searchParams] = useSearchParams()
  const query = searchParams.get('q') || ''
  const subjectId = searchParams.get('subject_id') || undefined
  const [results, setResults] = useState([])
  const [error, setError] = useState('')

  useEffect(() => {
    setError('')
    searchCourses(query, subjectId)
      .then((data) => setResults(data.results))
      .catch(() => setError('Could not search courses. Make sure the API and database are running.'))
  }, [query, subjectId])

  return (
    <section>
      <Link className="text-sm font-semibold underline underline-offset-4" to="/">← Browse all courses</Link>
      <div className="mb-8 mt-6 border-b border-black pb-6">
        <p className="text-sm text-neutral-600">Search results for</p>
        <h1 className="mt-1 text-3xl font-bold">“{query}”</h1>
      </div>

      {error && <p className="border border-black p-4" role="status">{error}</p>}
      {!error && results.length === 0 && (
        <p className="border border-neutral-300 p-6">No matching courses found. Try another search.</p>
      )}
      <div className="space-y-3">
        {results.map((result) => (
          <article className="border border-black p-5 sm:flex sm:items-center sm:justify-between sm:gap-6" key={result.course.id}>
            <div>
              <p className="mb-2 text-xs font-semibold uppercase tracking-wide text-neutral-600">{result.course.subject}</p>
              <h2 className="text-xl font-bold">{result.course.title}</h2>
              <p className="mt-2 text-sm text-neutral-700">
                {result.page ? `Best matching page: ${result.page}` : 'Page match unavailable'}
                {' · '}{result.course.page_count} pages
                {' · '}Cosine similarity: {result.score}
              </p>
            </div>
            <a
              className="mt-4 inline-block shrink-0 bg-black px-5 py-3 text-center font-semibold text-white hover:bg-neutral-700 sm:mt-0"
              href={getCoursePdfUrl(result.course.id, result.page)}
              target="_blank"
              rel="noreferrer"
            >
              Open course
            </a>
          </article>
        ))}
      </div>
    </section>
  )
}
