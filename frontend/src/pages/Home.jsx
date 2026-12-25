import { useEffect, useState } from 'react'
import { getCourses, getCoursePdfUrl, getSubjects } from '../api.js'

export default function Home() {
  const [subjects, setSubjects] = useState([])
  const [courses, setCourses] = useState([])
  const [selectedSubject, setSelectedSubject] = useState('')
  const [error, setError] = useState('')

  useEffect(() => {
    getSubjects()
      .then((data) => setSubjects(data.subjects))
      .catch(() => setError('Could not load subjects. Start the API and database first.'))
  }, [])

  useEffect(() => {
    getCourses(selectedSubject || undefined)
      .then((data) => setCourses(data.courses))
      .catch(() => setError('Could not load courses. Start the API and database first.'))
  }, [selectedSubject])

  return (
    <section>
      <div className="mb-10 border-b border-black pb-8">
        <p className="mb-3 text-sm font-semibold uppercase tracking-[0.2em]">University course library</p>
        <h1 className="text-4xl font-bold tracking-tight sm:text-5xl">Find what you need to study.</h1>
        <p className="mt-4 max-w-2xl text-neutral-700">
          Search inside course PDFs or browse materials by subject.
        </p>
      </div>

      <div className="mb-6 flex flex-col justify-between gap-3 sm:flex-row sm:items-center">
        <h2 className="text-2xl font-bold">Browse courses</h2>
        <select
          className="border border-black bg-white px-3 py-2"
          aria-label="Filter courses by subject"
          value={selectedSubject}
          onChange={(event) => setSelectedSubject(event.target.value)}
        >
          <option value="">All subjects</option>
          {subjects.map((subject) => (
            <option key={subject.id} value={subject.id}>{subject.name}</option>
          ))}
        </select>
      </div>

      {error && <p className="border border-black p-4" role="status">{error}</p>}
      {!error && courses.length === 0 && (
        <p className="border border-neutral-300 p-6 text-neutral-700">No courses indexed yet. Add PDFs under pdfs/&lt;subject&gt; and run the indexer.</p>
      )}
      <div className="grid gap-3 sm:grid-cols-2">
        {courses.map((course) => (
          <article className="border border-black p-5" key={course.id}>
            <p className="mb-2 text-xs font-semibold uppercase tracking-wide text-neutral-600">{course.subject}</p>
            <h3 className="text-lg font-bold">{course.title}</h3>
            <p className="mt-2 text-sm text-neutral-600">{course.page_count} pages</p>
            <a className="mt-4 inline-block font-semibold underline underline-offset-4" href={getCoursePdfUrl(course.id)} target="_blank" rel="noreferrer">
              Open PDF
            </a>
          </article>
        ))}
      </div>
    </section>
  )
}

