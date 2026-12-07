import { useEffect, useState } from 'react'
import { ArrowUpRight, Boxes, MessageSquareText, Sparkles, ThumbsUp } from 'lucide-react'
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import { Link } from 'react-router-dom'
import { DatasetPicker } from '../components/DataControls'
import { formatDate, formatPercent } from '../utils/format'
import { EmptyState, ErrorNotice, LoadingState } from '../components/FeedbackStates'
import { PageHeader } from '../components/PageHeader'
import { useDatasets } from '../hooks/useDatasets'
import { api, getApiErrorMessage } from '../services/api'
import type { AnalyticsReport } from '../types/api'

const sentimentColors: Record<string, string> = {
  positive: '#3e8b6f',
  neutral: '#d8a34c',
  negative: '#d26c59',
}

export function DashboardPage() {
  const { datasets, loading, error, reload } = useDatasets()
  const [preferredDatasetId, setPreferredDatasetId] = useState('')
  const [reportState, setReportState] = useState<{
    datasetId: string
    report?: AnalyticsReport
    error?: string
  }>({ datasetId: '' })
  const selectedDatasetId = datasets.some((item) => item.id === preferredDatasetId)
    ? preferredDatasetId
    : datasets[0]?.id ?? ''

  useEffect(() => {
    if (!selectedDatasetId) return
    let active = true
    api
      .get<{ analytics: AnalyticsReport }>(`/analytics/${selectedDatasetId}`)
      .then(({ data }) => {
        if (active) setReportState({ datasetId: selectedDatasetId, report: data.analytics })
      })
      .catch((requestError: unknown) => {
        if (active) {
          setReportState({
            datasetId: selectedDatasetId,
            error: getApiErrorMessage(requestError),
          })
        }
      })
    return () => {
      active = false
    }
  }, [selectedDatasetId])

  const report = reportState.datasetId === selectedDatasetId
    ? reportState.report ?? null
    : null
  const reportError = reportState.datasetId === selectedDatasetId
    ? reportState.error ?? ''
    : ''
  const reportLoading = Boolean(selectedDatasetId) && reportState.datasetId !== selectedDatasetId
  const selectedDataset = datasets.find((item) => item.id === selectedDatasetId)
  const sentiment = report?.sentiment
  const quality = report?.quality
  const totalReviews = datasets.reduce(
    (total, dataset) => total + dataset.processed_record_count,
    0,
  )

  return (
    <>
      <PageHeader
        eyebrow="Your product pulse"
        title="Customer insight overview"
        description="A clear view of what customers are saying about the things you make."
        action={
          datasets.length ? (
            <DatasetPicker
              datasets={datasets}
              value={selectedDatasetId}
              onChange={setPreferredDatasetId}
              disabled={loading}
            />
          ) : null
        }
      />

      {loading ? <LoadingState label="Loading your workspace" /> : null}
      {error ? <ErrorNotice message={error} onRetry={() => void reload()} /> : null}
      {!loading && !error && datasets.length === 0 ? (
        <EmptyState
          title="Your workspace is ready"
          description="Upload your first customer feedback CSV to see sentiment, quality and product insights here."
          action={
            <Link to="/upload" className="button button-primary">
              <span>Upload your first dataset</span>
            </Link>
          }
        />
      ) : null}

      {!loading && !error && datasets.length > 0 ? (
        <>
          {reportError ? <ErrorNotice message={reportError} /> : null}
          <section className="stat-grid" aria-label="Workspace metrics">
            <article className="stat-card">
              <div className="stat-card-top">
                <span className="stat-icon stat-icon-lilac"><Boxes size={18} /></span>
                <span className="stat-trend"><ArrowUpRight size={14} /> Live</span>
              </div>
              <span className="stat-label">Datasets uploaded</span>
              <strong className="stat-value">{datasets.length}</strong>
              <span className="stat-note">Most recent 200 uploads</span>
            </article>
            <article className="stat-card">
              <div className="stat-card-top">
                <span className="stat-icon stat-icon-blue"><MessageSquareText size={18} /></span>
                <span className="stat-trend"><ArrowUpRight size={14} /> Processed</span>
              </div>
              <span className="stat-label">Reviews analyzed</span>
              <strong className="stat-value">{totalReviews.toLocaleString()}</strong>
              <span className="stat-note">Across listed datasets</span>
            </article>
            <article className="stat-card">
              <div className="stat-card-top">
                <span className="stat-icon stat-icon-green"><ThumbsUp size={18} /></span>
                <span className="stat-trend">Selected dataset</span>
              </div>
              <span className="stat-label">Positive sentiment</span>
              <strong className="stat-value">
                {formatPercent(sentiment?.percentages.positive)}
              </strong>
              <span className="stat-note">{selectedDataset?.filename ?? 'Loading insights'}</span>
            </article>
            <article className="stat-card">
              <div className="stat-card-top">
                <span className="stat-icon stat-icon-peach"><Sparkles size={18} /></span>
                <span className="stat-trend">Feedback quality</span>
              </div>
              <span className="stat-label">Average quality score</span>
              <strong className="stat-value">
                {quality?.average_score == null ? '—' : <>{Math.round(quality.average_score)}<span>/100</span></>}
              </strong>
              <span className="stat-note">
                {quality?.total_scored_reviews
                  ? `Scored across ${quality.total_scored_reviews.toLocaleString()} reviews`
                  : 'Select a dataset to load quality metrics'}
              </span>
            </article>
          </section>

          <div className="section-title-row">
            <div>
              <p className="eyebrow">At a glance</p>
              <h2>Customer signals</h2>
            </div>
            {selectedDataset ? (
              <span className="selected-dataset-note">
                {reportLoading ? 'Refreshing insights…' : `From ${selectedDataset.filename}`}
              </span>
            ) : null}
          </div>

          {reportLoading ? <LoadingState label="Loading dataset insights" /> : null}
          {!reportLoading && report ? (
            <section className="dashboard-charts">
              <article className="panel chart-panel">
                <div className="panel-heading">
                  <div>
                    <h3>Sentiment breakdown</h3>
                    <p>{sentiment?.total_reviews.toLocaleString() ?? 0} customer reviews</p>
                  </div>
                  <Link to={`/analytics?dataset=${selectedDatasetId}`} className="panel-link">
                    Full analytics <ArrowUpRight size={14} />
                  </Link>
                </div>
                {sentiment?.chart_data.some((row) => row.count > 0) ? (
                  <div className="sentiment-chart-wrap">
                    <div className="donut-chart">
                      <ResponsiveContainer width="100%" height="100%">
                        <PieChart>
                          <Pie
                            data={sentiment.chart_data}
                            dataKey="count"
                            nameKey="sentiment"
                            innerRadius="68%"
                            outerRadius="92%"
                            paddingAngle={4}
                            stroke="none"
                          >
                            {sentiment.chart_data.map((entry) => (
                              <Cell
                                key={entry.sentiment}
                                fill={sentimentColors[entry.sentiment]}
                              />
                            ))}
                          </Pie>
                          <Tooltip />
                        </PieChart>
                      </ResponsiveContainer>
                      <div className="donut-center">
                        <strong>{sentiment.total_reviews}</strong>
                        <span>reviews</span>
                      </div>
                    </div>
                    <div className="sentiment-legend">
                      {sentiment.chart_data.map((item) => (
                        <div className="legend-row" key={item.sentiment}>
                          <span
                            className="legend-dot"
                            style={{ backgroundColor: sentimentColors[item.sentiment] }}
                          />
                          <span className="legend-name">
                            {item.sentiment.charAt(0).toUpperCase() + item.sentiment.slice(1)}
                          </span>
                          <strong>{formatPercent(item.percentage)}</strong>
                          <span className="legend-count">{item.count}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                ) : (
                  <EmptyState title="No sentiment data" description="This dataset has no sentiment results to chart." />
                )}
              </article>

              <article className="panel chart-panel">
                <div className="panel-heading">
                  <div>
                    <h3>Attribute sentiment</h3>
                    <p>What customers think about each detail</p>
                  </div>
                  <span className="panel-kicker">BY ATTRIBUTE</span>
                </div>
                {report.attribute_sentiment?.chart_data.some((row) => row.total_mentions > 0) ? (
                  <div className="chart-area chart-area-medium">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart
                        data={report.attribute_sentiment.chart_data.filter((row) => row.total_mentions > 0)}
                        layout="vertical"
                        margin={{ top: 4, right: 12, bottom: 4, left: 3 }}
                        barCategoryGap={16}
                      >
                        <CartesianGrid stroke="#edf0ed" horizontal={false} />
                        <XAxis type="number" hide />
                        <YAxis
                          type="category"
                          dataKey="attribute"
                          axisLine={false}
                          tickLine={false}
                          width={74}
                          tick={{ fill: '#66736b', fontSize: 12 }}
                        />
                        <Tooltip />
                        <Bar dataKey="counts.positive" name="Positive" stackId="a" fill={sentimentColors.positive} radius={[5, 0, 0, 5]} />
                        <Bar dataKey="counts.neutral" name="Neutral" stackId="a" fill={sentimentColors.neutral} />
                        <Bar dataKey="counts.negative" name="Negative" stackId="a" fill={sentimentColors.negative} radius={[0, 5, 5, 0]} />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                ) : (
                  <EmptyState title="No attribute mentions yet" description="Attribute sentiment will appear once reviews have been analyzed." />
                )}
                <div className="chart-legend-inline">
                  <span><i className="legend-dot" style={{ backgroundColor: sentimentColors.positive }} />Positive</span>
                  <span><i className="legend-dot" style={{ backgroundColor: sentimentColors.neutral }} />Neutral</span>
                  <span><i className="legend-dot" style={{ backgroundColor: sentimentColors.negative }} />Negative</span>
                </div>
              </article>
            </section>
          ) : null}

          <section className="panel recent-panel">
            <div className="panel-heading">
              <div>
                <h3>Recent datasets</h3>
                <p>Your latest uploaded feedback files</p>
              </div>
              <Link to="/feedback" className="panel-link">
                Browse feedback <ArrowUpRight size={14} />
              </Link>
            </div>
            <div className="table-scroll">
              <table className="data-table">
                <thead>
                  <tr>
                    <th>Dataset</th>
                    <th>Uploaded</th>
                    <th>Reviews analyzed</th>
                    <th>Records removed</th>
                    <th />
                  </tr>
                </thead>
                <tbody>
                  {datasets.slice(0, 5).map((dataset) => (
                    <tr key={dataset.id}>
                      <td>
                        <span className="file-name-cell">
                          <span className="file-type-mark">CSV</span>
                          <strong>{dataset.filename}</strong>
                        </span>
                      </td>
                      <td>{formatDate(dataset.uploaded_at)}</td>
                      <td>{dataset.processed_record_count.toLocaleString()}</td>
                      <td>{Math.max(0, dataset.original_record_count - dataset.processed_record_count).toLocaleString()}</td>
                      <td>
                        <Link to={`/feedback?dataset=${dataset.id}`} className="table-action">
                          View reviews <ArrowUpRight size={13} />
                        </Link>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>
        </>
      ) : null}
    </>
  )
}
