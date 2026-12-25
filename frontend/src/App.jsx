import { useEffect, useState } from 'react'
import { Link, Route, Routes, useNavigate } from 'react-router'
import { getSubjects } from './api.js'
import Home from './pages/Home.jsx'
import Results from './pages/Results.jsx'

export default function App() {
  const navigate = useNavigate()
  const [query, setQuery] = useState('')
  const [subjectId, setSubjectId] = useState('')
  const [subjects, setSubjects] = useState([])

  useEffect(() => {
    getSubjects()
      .then((data) => setSubjects(data.subjects))
      .catch(() => setSubjects([]))
  }, [])

  function submitSearch(event) {
    event.preventDefault()
    const parameters = new URLSearchParams({ q: query })
    if (subjectId) parameters.set('subject_id', subjectId)
    navigate(`/results?${parameters.toString()}`)
  }

  return (
    <div className="min-h-screen bg-white text-black">
      <header className="border-b border-black">
        <div className="mx-auto flex max-w-5xl flex-col gap-5 px-5 py-5 md:flex-row md:items-center">
          <Link className="shrink-0 text-lg font-bold tracking-tight" to="/">
            COURSE FINDER
          </Link>
          <form className="flex w-full flex-col gap-2 sm:flex-row" onSubmit={submitSearch}>
            <input
              className="min-w-0 flex-1 border border-black px-4 py-3 outline-none focus:ring-2 focus:ring-black"
              aria-label="Search course PDFs"
              placeholder="Search course PDFs"
              value={query}
              onChange={(event) => setQuery(event.target.value)}
            />
            <select
              className="border border-black bg-white px-3 py-3"
              aria-label="Filter by subject"
              value={subjectId}
              onChange={(event) => setSubjectId(event.target.value)}
            >
              <option value="">All subjects</option>
              {subjects.map((subject) => (
                <option key={subject.id} value={subject.id}>{subject.name}</option>
              ))}
            </select>
            <button className="bg-black px-6 py-3 font-semibold text-white hover:bg-neutral-700" type="submit">
              Search
            </button>
          </form>
        </div>
      </header>
      <main className="mx-auto max-w-5xl px-5 py-10">
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/results" element={<Results />} />
        </Routes>
      </main>
      <footer className="border-t border-neutral-300 px-5 py-5 text-center text-sm text-neutral-600">
        Search your course PDFs
      </footer>
    </div>
  )
}
