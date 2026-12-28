export async function fetchHealth() {
  const response = await fetch('/api/health')
  return response.json()
}