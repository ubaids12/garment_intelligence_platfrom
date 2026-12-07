import { ChevronDown } from 'lucide-react'
import type { DatasetSummary } from '../types/api'

export function DatasetPicker({
  datasets,
  value,
  onChange,
  disabled = false,
}: {
  datasets: DatasetSummary[]
  value: string
  onChange: (value: string) => void
  disabled?: boolean
}) {
  return (
    <label className="dataset-picker">
      <span>Dataset</span>
      <div className="select-wrap">
        <select
          aria-label="Select dataset"
          value={value}
          onChange={(event) => onChange(event.target.value)}
          disabled={disabled || datasets.length === 0}
        >
          {datasets.length === 0 ? <option value="">No datasets yet</option> : null}
          {datasets.map((dataset) => (
            <option key={dataset.id} value={dataset.id}>
              {dataset.filename}
            </option>
          ))}
        </select>
        <ChevronDown size={15} aria-hidden="true" />
      </div>
    </label>
  )
}

export function SentimentBadge({ sentiment }: { sentiment: string }) {
  const normalized = sentiment.toLowerCase()
  const label = normalized
    ? normalized.charAt(0).toUpperCase() + normalized.slice(1)
    : 'Unknown'
  return <span className={`sentiment-badge sentiment-${normalized}`}>{label}</span>
}

export function QualityBadge({ category }: { category: string }) {
  return (
    <span className={`quality-badge quality-${category.toLowerCase()}`}>
      {category} quality
    </span>
  )
}

