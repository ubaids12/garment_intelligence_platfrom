import { useEffect, useState } from 'react'
import { Activity, AlertTriangle, MessageSquareText, Sparkles } from 'lucide-react'
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import { useSearchParams } from 'react-router-dom'
import { DatasetPicker } from '../components/DataControls'
import { EmptyState, ErrorNotice, LoadingState } from '../components/FeedbackStates'
import { PageHeader } from '../components/PageHeader'
import { useDatasets } from '../hooks/useDatasets'
import { api, getApiErrorMessage } from '../services/api'
import type { AnalyticsReport } from '../types/api'
import { formatPercent } from '../utils/format'

const sentimentColors: Record<string, string> = {
  positive: '#3e8b6f',
  neutral: '#d8a34c',
  negative: '#d26c59',
}

export function AnalyticsPage() {
  const { datasets, loading: datasetsLoading, error: datasetsError, reload } = useDatasets()
  const [searchParams, setSearchParams] = useSearchParams()
  const [preferredDatasetId, setPreferredDatasetId] = useState('')
  const [reportState, setReportState] = useState<{
    datasetId: string
    report?: AnalyticsReport
    error?: string
  }>({ datasetId: '' })
  const requestedId = searchParams.get('dataset')
  const datasetId = datasets.some((dataset) => dataset.id === requestedId)
    ? requestedId ?? ''
    : datasets.some((dataset) => dataset.id === preferredDatasetId)
      ? preferredDatasetId
      : datasets[0]?.id ?? ''

  useEffect(() => {
    if (!datasetId) return
    let active = true
    api
      .get<{ analytics: AnalyticsReport }>(`/analytics/${datasetId}`)
      .then(({ data }) => {
        if (active) setReportState({ datasetId, report: data.analytics })
      })
      .catch((requestError: unknown) => {
        if (active) setReportState({ datasetId, error: getApiErrorMessage(requestError) })
      })
    return () => {
      active = false
    }
  }, [datasetId])

  function chooseDataset(nextId: string) {
    setPreferredDatasetId(nextId)
    setSearchParams(nextId ? { dataset: nextId } : {}, { replace: true })
  }

  const report = reportState.datasetId === datasetId
    ? reportState.report ?? null
    : null
  const error = reportState.datasetId === datasetId
    ? reportState.error ?? ''
    : ''
  const loading = Boolean(datasetId) && reportState.datasetId !== datasetId
  const sentimentRows = report?.sentiment?.chart_data ?? []
  const attributeRows = (report?.attribute_sentiment?.chart_data ?? [])
    .filter((row) => row.total_mentions > 0)
    .map((row) => ({
      ...row,
      Positive: row.counts.positive,
      Neutral: row.counts.neutral,
      Negative: row.counts.negative,
    }))
  const categoryRows = (report?.categories?.chart_data ?? []).map((row) => ({
    ...row,
    Positive: row.counts.positive,
    Neutral: row.counts.neutral,
    Negative: row.counts.negative,
  }))
  const trendRows = report?.trends?.chart_data ?? []
  const quality = report?.quality
  const noData = !loading && !error && !datasetsLoading && datasets.length > 0 && !report

  return (
    <>
      <PageHeader
        eyebrow="Patterns in the details"
        title="Analytics"
        description="Explore sentiment, garment attributes and common complaints across your customer feedback."
        action={
          datasets.length ? (
            <DatasetPicker
              datasets={datasets}
              value={datasetId}
              onChange={chooseDataset}
              disabled={datasetsLoading}
            />
          ) : null
        }
      />

      {datasetsLoading ? <LoadingState label="Loading datasets" /> : null}
      {datasetsError ? <ErrorNotice message={datasetsError} onRetry={() => void reload()} /> : null}
      {!datasetsLoading && !datasetsError && datasets.length === 0 ? (
        <EmptyState title="No analytics yet" description="Upload a feedback CSV to start exploring customer signals." />
      ) : null}
      {error ? <ErrorNotice message={error} /> : null}
      {loading ? <LoadingState label="Loading analytics" /> : null}
      {noData ? <EmptyState title="No analytics returned" description="The selected dataset does not have an analytics report yet." /> : null}

      {!loading && report ? (
        <>
          <section className="stat-grid analytics-stat-grid">
            <article className="stat-card">
              <div className="stat-card-top"><span className="stat-icon stat-icon-blue"><MessageSquareText size={18} /></span><span className="stat-trend">All reviews</span></div>
              <span className="stat-label">Total analyzed</span>
              <strong className="stat-value">{report.sentiment?.total_reviews.toLocaleString() ?? '—'}</strong>
              <span className="stat-note">In this dataset</span>
            </article>
            <article className="stat-card">
              <div className="stat-card-top"><span className="stat-icon stat-icon-green"><Activity size={18} /></span><span className="stat-trend">Overall</span></div>
              <span className="stat-label">Positive sentiment</span>
              <strong className="stat-value">{formatPercent(report.sentiment?.percentages.positive)}</strong>
              <span className="stat-note">Across all processed reviews</span>
            </article>
            <article className="stat-card">
              <div className="stat-card-top"><span className="stat-icon stat-icon-peach"><AlertTriangle size={18} /></span><span className="stat-trend">Needs attention</span></div>
              <span className="stat-label">Negative reviews</span>
              <strong className="stat-value">{report.sentiment?.counts.negative.toLocaleString() ?? '—'}</strong>
              <span className="stat-note">{formatPercent(report.sentiment?.percentages.negative)} of feedback</span>
            </article>
            <article className="stat-card">
              <div className="stat-card-top"><span className="stat-icon stat-icon-lilac"><Sparkles size={18} /></span><span className="stat-trend">Quality engine</span></div>
              <span className="stat-label">Average quality</span>
              <strong className="stat-value">
                {quality?.average_score == null ? '—' : <>{Math.round(quality.average_score)}<span>/100</span></>}
              </strong>
              <span className="stat-note">{quality?.total_scored_reviews ?? 0} reviews scored</span>
            </article>
          </section>

          <section className="analytics-grid">
            <article className="panel chart-panel analytics-sentiment-panel">
              <div className="panel-heading">
                <div><h3>Sentiment distribution</h3><p>How customers feel across the full dataset</p></div>
                <span className="panel-kicker">REVIEW LEVEL</span>
              </div>
              {sentimentRows.some((row) => row.count > 0) ? (
                <div className="sentiment-chart-wrap sentiment-chart-large">
                  <div className="donut-chart">
                    <ResponsiveContainer width="100%" height="100%">
                      <PieChart>
                        <Pie data={sentimentRows} dataKey="count" nameKey="sentiment" innerRadius="68%" outerRadius="92%" paddingAngle={4} stroke="none">
                          {sentimentRows.map((entry) => <Cell key={entry.sentiment} fill={sentimentColors[entry.sentiment]} />)}
                        </Pie>
                        <Tooltip />
                      </PieChart>
                    </ResponsiveContainer>
                    <div className="donut-center"><strong>{report.sentiment?.total_reviews ?? 0}</strong><span>reviews</span></div>
                  </div>
                  <div className="sentiment-legend">
                    {sentimentRows.map((item) => (
                      <div className="legend-row" key={item.sentiment}>
                        <span className="legend-dot" style={{ backgroundColor: sentimentColors[item.sentiment] }} />
                        <span className="legend-name">{item.sentiment.charAt(0).toUpperCase() + item.sentiment.slice(1)}</span>
                        <strong>{formatPercent(item.percentage)}</strong>
                        <span className="legend-count">{item.count}</span>
                      </div>
                    ))}
                  </div>
                </div>
              ) : <EmptyState title="No reviews to chart" description="Sentiment appears after valid reviews are processed." />}
            </article>

            <article className="panel chart-panel">
              <div className="panel-heading">
                <div><h3>Attribute sentiment</h3><p>Review mentions grouped by garment attribute</p></div>
                <span className="panel-kicker">ASPECT LEVEL</span>
              </div>
              {attributeRows.length ? (
                <>
                  <div className="chart-area chart-area-tall">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={attributeRows} margin={{ top: 8, right: 12, bottom: 4, left: 0 }} barCategoryGap={16}>
                        <CartesianGrid stroke="#edf0ed" vertical={false} />
                        <XAxis dataKey="attribute" axisLine={false} tickLine={false} tick={{ fill: '#66736b', fontSize: 12 }} />
                        <YAxis allowDecimals={false} axisLine={false} tickLine={false} tick={{ fill: '#87918a', fontSize: 11 }} />
                        <Tooltip />
                        <Bar dataKey="Positive" stackId="a" fill={sentimentColors.positive} radius={[4, 4, 0, 0]} />
                        <Bar dataKey="Neutral" stackId="a" fill={sentimentColors.neutral} />
                        <Bar dataKey="Negative" stackId="a" fill={sentimentColors.negative} />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                  <div className="chart-legend-inline">
                    <span><i className="legend-dot" style={{ backgroundColor: sentimentColors.positive }} />Positive</span>
                    <span><i className="legend-dot" style={{ backgroundColor: sentimentColors.neutral }} />Neutral</span>
                    <span><i className="legend-dot" style={{ backgroundColor: sentimentColors.negative }} />Negative</span>
                  </div>
                </>
              ) : <EmptyState title="No attribute mentions" description="There are no detected attribute-level signals in this dataset." />}
            </article>

            <article className="panel chart-panel analytics-wide">
              <div className="panel-heading">
                <div><h3>Category comparison</h3><p>Sentiment volume by garment category</p></div>
                <span className="panel-kicker">PRODUCT VIEW</span>
              </div>
              {report.categories?.available && categoryRows.length ? (
                <div className="chart-area chart-area-tall">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={categoryRows} margin={{ top: 8, right: 14, bottom: 4, left: 0 }} barCategoryGap={22}>
                      <CartesianGrid stroke="#edf0ed" vertical={false} />
                      <XAxis dataKey="category" axisLine={false} tickLine={false} tick={{ fill: '#66736b', fontSize: 12 }} />
                      <YAxis allowDecimals={false} axisLine={false} tickLine={false} tick={{ fill: '#87918a', fontSize: 11 }} />
                      <Tooltip />
                      <Bar dataKey="Positive" stackId="a" fill={sentimentColors.positive} />
                      <Bar dataKey="Neutral" stackId="a" fill={sentimentColors.neutral} />
                      <Bar dataKey="Negative" stackId="a" fill={sentimentColors.negative} radius={[4, 4, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              ) : <EmptyState title="Category data unavailable" description="Add a category column to your CSV to compare garment types." />}
            </article>

            <article className="panel chart-panel">
              <div className="panel-heading">
                <div><h3>Feedback quality</h3><p>How useful and actionable reviews are</p></div>
                <span className="panel-kicker">QUALITY ENGINE</span>
              </div>
              {quality?.available ? (
                <>
                  <div className="quality-overview">
                    <div><strong>{quality.average_score ?? '—'}<small>/100</small></strong><span>Average score</span></div>
                    <div className="quality-counts">
                      <span><i className="quality-dot quality-dot-high" />High <strong>{quality.category_counts.High}</strong></span>
                      <span><i className="quality-dot quality-dot-medium" />Medium <strong>{quality.category_counts.Medium}</strong></span>
                      <span><i className="quality-dot quality-dot-low" />Low <strong>{quality.category_counts.Low}</strong></span>
                    </div>
                  </div>
                  {Object.entries(quality.dimension_averages).length ? (
                    <div className="dimension-bars">
                      {Object.entries(quality.dimension_averages).map(([name, value]) => (
                        <div className="dimension-bar-row" key={name}>
                          <span>{name}</span><div className="progress-track"><span style={{ width: `${Math.min(100, Math.max(0, value))}%` }} /></div><strong>{Math.round(value)}</strong>
                        </div>
                      ))}
                    </div>
                  ) : null}
                </>
              ) : <EmptyState title="Quality scores unavailable" description="Quality insights will appear for scored reviews." />}
            </article>

            <article className="panel complaint-panel">
              <div className="panel-heading">
                <div><h3>Common complaints</h3><p>Issues surfaced in attribute-level feedback</p></div>
                <span className="complaint-total">{report.common_complaints?.total_complaints ?? 0} signals</span>
              </div>
              {report.common_complaints?.chart_data.length ? (
                <div className="complaint-list">
                  {report.common_complaints.chart_data.map((item, index) => (
                    <div className="complaint-row" key={`${item.complaint}-${index}`}>
                      <span className="complaint-rank">{String(index + 1).padStart(2, '0')}</span>
                      <span className="complaint-text">
                        <strong>{item.complaint}</strong>
                        <span>{item.attributes.join(' · ') || 'Garment attribute'}</span>
                      </span>
                      <span className="complaint-count">{item.count}<small>mentions</small></span>
                    </div>
                  ))}
                </div>
              ) : <EmptyState title="No common complaints" description="Negative attribute evidence will be grouped here as it appears." />}
            </article>

            <article className="panel chart-panel analytics-wide">
              <div className="panel-heading">
                <div><h3>Satisfaction over time</h3><p>Positive sentiment by review date</p></div>
                <span className="panel-kicker">TREND ANALYSIS</span>
              </div>
              {report.trends?.available && trendRows.length ? (
                <div className="chart-area chart-area-tall">
                  <ResponsiveContainer width="100%" height="100%">
                    <LineChart data={trendRows} margin={{ top: 12, right: 16, bottom: 4, left: 0 }}>
                      <CartesianGrid stroke="#edf0ed" vertical={false} />
                      <XAxis dataKey="date" axisLine={false} tickLine={false} tick={{ fill: '#66736b', fontSize: 11 }} />
                      <YAxis domain={[0, 100]} unit="%" axisLine={false} tickLine={false} tick={{ fill: '#87918a', fontSize: 11 }} />
                      <Tooltip />
                      <Line type="monotone" dataKey="positive_percentage" name="Positive sentiment" stroke="#3e8b6f" strokeWidth={3} dot={{ r: 3, fill: '#3e8b6f', strokeWidth: 0 }} activeDot={{ r: 5 }} />
                    </LineChart>
                  </ResponsiveContainer>
                </div>
              ) : <EmptyState title="Trend data unavailable" description="Include valid dates in your CSV to view satisfaction over time." />}
              {report.trends && !report.trends.available ? (
                <p className="chart-footnote">We look for date, review_date, created_at, timestamp or datetime columns.</p>
              ) : null}
            </article>
          </section>
        </>
      ) : null}
    </>
  )
}
