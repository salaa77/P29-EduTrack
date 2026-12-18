import { useState, useEffect } from 'react'
import { errorMessage } from '../api/api'

export default function useResource(load, id) {
  const [version, setVersion] = useState(0)
  const [result, setResult] = useState(null)
  useEffect(() => {
    let active = true
    load(id)
      .then((data) => {
        if (active) setResult({ data, id, version })
      })
      .catch((error) => {
        if (active) setResult({ error: errorMessage(error), id, version })
      })
    return () => {
      active = false
    }
  }, [load, id, version])
  const loading = !result || result.id !== id || result.version !== version
  return {
    loading,
    ...(loading ? {} : result),
    refresh: () => setVersion((v) => v + 1),
  }
}
