import { useEffect, useState } from 'react'
import { fetchHealth } from './services/api'

export default function App() {
  const [health, setHealth] = useState(null)
  const [failed, setFailed] = useState(false)

  useEffect(() => {
    fetchHealth()
      .then(setHealth)
      .catch(() => setFailed(true))
  }, [])

  let message = 'Checking the API…'
  if (failed) message = 'API: not reachable'
  if (health) message = `API: ok, database: ${health.database}`

  return (
    <main>
      <h1>CrewSync</h1>
      <p>{message}</p>
    </main>
  )
}