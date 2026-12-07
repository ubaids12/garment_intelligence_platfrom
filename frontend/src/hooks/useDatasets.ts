import { useCallback, useEffect, useState } from 'react'
import { api, getApiErrorMessage } from '../services/api'
import type { DatasetSummary } from '../types/api'

export function useDatasets() {
  const [datasets, setDatasets] = useState<DatasetSummary[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [refreshKey, setRefreshKey] = useState(0)

  useEffect(() => {
    let active = true
    api
      .get<DatasetSummary[]>('/datasets', {
        params: { limit: 200, offset: 0 },
      })
      .then(({ data }) => {
        if (active) setDatasets(data)
      })
      .catch((requestError: unknown) => {
        if (active) setError(getApiErrorMessage(requestError))
      })
      .finally(() => {
        if (active) setLoading(false)
      })
    return () => {
      active = false
    }
  }, [refreshKey])

  const reload = useCallback(() => {
    setError('')
    setLoading(true)
    setRefreshKey((key) => key + 1)
  }, [])

  return { datasets, loading, error, reload }
}
