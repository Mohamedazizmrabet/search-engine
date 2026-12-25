const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

/** Fetch and parse one JSON API response. */
async function getJson(path) {
  const response = await fetch(`${API_URL}${path}`)
  if (!response.ok) {
    throw new Error(`API request failed with status ${response.status}`)
  }
  return response.json()
}

/** Search courses by query, with an optional subject filter. */
export function searchCourses(query, subjectId) {
  const parameters = new URLSearchParams({ q: query })
  if (subjectId !== undefined && subjectId !== null) {
    parameters.set('subject_id', String(subjectId))
  }
  return getJson(`/search?${parameters.toString()}`)
}

/** Fetch all available subjects. */
export function getSubjects() {
  return getJson('/subjects')
}

/** Fetch courses, optionally limited to one subject. */
export function getCourses(subjectId) {
  const suffix = subjectId === undefined || subjectId === null
    ? ''
    : `?subject_id=${encodeURIComponent(subjectId)}`
  return getJson(`/courses${suffix}`)
}

/** Return the URL for opening a course PDF at an optional page. */
export function getCoursePdfUrl(courseId, page) {
  let url = `${API_URL}/courses/${encodeURIComponent(courseId)}/pdf`
  if (page !== undefined && page !== null) {
    url += `#page=${encodeURIComponent(page)}`
  }
  return url
}
