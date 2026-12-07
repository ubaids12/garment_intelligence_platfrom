import { useEffect, useState } from 'react'
import { ArrowLeft, ArrowRight, ChevronRight, MessageCircle, X } from 'lucide-react'
import { useSearchParams } from 'react-router-dom'
import { DatasetPicker, QualityBadge, SentimentBadge } from '../components/DataControls'
import { EmptyState, ErrorNotice, LoadingState } from '../components/FeedbackStates'
import { PageHeader } from '../components/PageHeader'
import { useDatasets } from '../hooks/useDatasets'
import { api, getApiErrorMessage } from '../services/api'
import type { DatasetReviewsResponse, ReviewDetail } from '../types/api'
import { formatDate } from '../utils/format'

const pageSize = 20

export function FeedbackPage() {
  const { datasets, loading: datasetsLoading, error: datasetsError, reload } = useDatasets()
  const [searchParams, setSearchParams] = useSearchParams()
  const [preferredDatasetId, setPreferredDatasetId] = useState('')
  const [offset, setOffset] = useState(0)
  const [reviewPageState, setReviewPageState] = useState<{
    key: string
    result?: DatasetReviewsResponse
    error?: string
  }>({ key: '' })
  const [selectedReview, setSelectedReview] = useState<ReviewDetail | null>(null)
  const [detailLoading, setDetailLoading] = useState(false)
  const [detailError, setDetailError] = useState('')
  const requestedId = searchParams.get('dataset')
  const datasetId = datasets.some((dataset) => dataset.id === requestedId)
    ? requestedId ?? ''
    : datasets.some((dataset) => dataset.id === preferredDatasetId)
      ? preferredDatasetId
      : datasets[0]?.id ?? ''
  const requestKey = `${datasetId}:${offset}`

  useEffect(() => {
    if (!datasetId) return
    let active = true
    api
      .get<DatasetReviewsResponse>(`/datasets/${datasetId}/reviews`, {
        params: { limit: pageSize, offset },
      })
      .then(({ data }) => {
        if (active) setReviewPageState({ key: requestKey, result: data })
      })
      .catch((requestError: unknown) => {
        if (active) {
          setReviewPageState({
            key: requestKey,
            error: getApiErrorMessage(requestError),
          })
        }
      })
    return () => {
      active = false
    }
  }, [datasetId, offset, requestKey])

  async function openReview(reviewId: string) {
    setDetailLoading(true)
    setDetailError('')
    setSelectedReview(null)
    try {
      const { data } = await api.get<ReviewDetail>(`/reviews/${reviewId}`)
      setSelectedReview(data)
    } catch (requestError) {
      setDetailError(getApiErrorMessage(requestError))
    } finally {
      setDetailLoading(false)
    }
  }

  function chooseDataset(nextId: string) {
    setPreferredDatasetId(nextId)
    setOffset(0)
    setSelectedReview(null)
    setDetailLoading(false)
    setDetailError('')
    setSearchParams(nextId ? { dataset: nextId } : {}, { replace: true })
  }

  const result = reviewPageState.key === requestKey
    ? reviewPageState.result ?? null
    : null
  const reviewsError = reviewPageState.key === requestKey
    ? reviewPageState.error ?? ''
    : ''
  const reviewsLoading = Boolean(datasetId) && reviewPageState.key !== requestKey
  const visibleReview = selectedReview?.dataset_id === datasetId ? selectedReview : null
  const currentPage = Math.floor(offset / pageSize) + 1
  const totalPages = result ? Math.max(1, Math.ceil(result.total_reviews / pageSize)) : 1
  const dimensions = visibleReview?.quality_score?.dimensions
  const sentimentByAttribute = new Map(
    (visibleReview?.sentiment_results ?? []).map((item) => [item.attribute_name, item]),
  )

  return (
    <>
      <PageHeader
        eyebrow="The voice behind every detail"
        title="Feedback analysis"
        description="Read individual reviews alongside the attributes, sentiment and quality signals extracted from each one."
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
        <EmptyState title="No feedback to explore" description="Upload a CSV dataset to browse its reviews and analysis." />
      ) : null}
      {reviewsError ? <ErrorNotice message={reviewsError} /> : null}
      {detailError ? <ErrorNotice message={detailError} /> : null}

      {!datasetsLoading && datasets.length > 0 ? (
        <div className={`feedback-workspace ${visibleReview ? 'feedback-workspace-detail' : ''}`}>
          <section className="panel feedback-list-panel">
            <div className="panel-heading">
              <div>
                <h3>Customer reviews</h3>
                <p>
                  {result
                    ? `${result.total_reviews.toLocaleString()} processed reviews`
                    : 'Review-level analysis from your dataset'}
                </p>
              </div>
              <span className="panel-kicker">PAGE {currentPage} OF {totalPages}</span>
            </div>
            {reviewsLoading ? <LoadingState label="Loading reviews" /> : null}
            {!reviewsLoading && result?.reviews.length ? (
              <>
                <div className="review-list">
                  {result.reviews.map((review) => (
                    <button
                      type="button"
                      key={review.id}
                      className={`review-row ${visibleReview?.id === review.id ? 'review-row-selected' : ''}`}
                      onClick={() => void openReview(review.id)}
                    >
                      <span className="review-row-icon"><MessageCircle size={17} /></span>
                      <span className="review-row-content">
                        <span className="review-row-meta">
                          <span>{review.category || 'Uncategorized'}</span>
                          {review.reviewer_id ? <span>· Reviewer {review.reviewer_id}</span> : null}
                        </span>
                        <span className="review-row-text">{review.feedback}</span>
                      </span>
                      <span className="review-row-end">
                        <SentimentBadge sentiment={review.review_sentiment} />
                        <ChevronRight className="review-chevron" size={16} />
                      </span>
                    </button>
                  ))}
                </div>
                <div className="pagination">
                  <span>
                    Showing {offset + 1}–{Math.min(offset + pageSize, result.total_reviews)} of {result.total_reviews}
                  </span>
                  <div>
                    <button
                      type="button"
                      className="pagination-button"
                      disabled={offset === 0}
                      aria-label="Previous page"
                      onClick={() => setOffset(Math.max(0, offset - pageSize))}
                    >
                      <ArrowLeft size={15} />
                    </button>
                    <span className="pagination-current">{currentPage}</span>
                    <button
                      type="button"
                      className="pagination-button"
                      disabled={offset + pageSize >= result.total_reviews}
                      aria-label="Next page"
                      onClick={() => setOffset(offset + pageSize)}
                    >
                      <ArrowRight size={15} />
                    </button>
                  </div>
                </div>
              </>
            ) : null}
            {!reviewsLoading && result && result.reviews.length === 0 ? (
              <EmptyState title="No reviews in this dataset" description="Try another dataset or upload a CSV with valid feedback rows." />
            ) : null}
          </section>

          <aside className={`review-detail ${selectedReview || detailLoading ? 'review-detail-open' : ''}`}>
            {detailLoading ? <LoadingState label="Loading review analysis" /> : null}
            {!detailLoading && visibleReview ? (
              <>
                <div className="detail-heading">
                  <div>
                    <p className="eyebrow">Review detail</p>
                    <span className="detail-id">ID {visibleReview.id.slice(0, 10)}</span>
                  </div>
                  <button
                    type="button"
                    className="icon-button detail-close"
                    aria-label="Close review details"
                    onClick={() => setSelectedReview(null)}
                  >
                    <X size={18} />
                  </button>
                </div>
                <div className="detail-review-quote">
                  <span className="quote-mark">“</span>
                  <p>{visibleReview.feedback}</p>
                  <div className="detail-review-meta">
                    <SentimentBadge sentiment={visibleReview.review_sentiment} />
                    {visibleReview.category ? <span>{visibleReview.category}</span> : null}
                    {visibleReview.review_date ? <span>{formatDate(visibleReview.review_date)}</span> : null}
                  </div>
                </div>

                <div className="detail-section">
                  <div className="detail-section-title"><h4>Attribute signals</h4><span>{visibleReview.attributes.length}</span></div>
                  {visibleReview.attributes.length ? (
                    <div className="attribute-signal-list">
                      {visibleReview.attributes.map((attribute, index) => {
                        const sentiment = sentimentByAttribute.get(attribute.name)
                        return (
                          <div className="attribute-signal" key={`${attribute.name}-${attribute.source}-${index}`}>
                            <div className="attribute-signal-top">
                              <strong>{attribute.name}</strong>
                              {sentiment ? <SentimentBadge sentiment={sentiment.sentiment} /> : null}
                            </div>
                            <span className="attribute-source">
                              {attribute.source === 'semantic' ? 'Semantic match' : 'Keyword match'}
                              {attribute.similarity != null ? ` · ${Math.round(attribute.similarity * 100)}% similarity` : ''}
                            </span>
                            {sentiment?.evidence ? <p className="attribute-evidence">“{sentiment.evidence}”</p> : null}
                          </div>
                        )
                      })}
                    </div>
                  ) : (
                    <p className="detail-muted">No garment attributes were detected in this review.</p>
                  )}
                </div>

                <div className="detail-section">
                  <div className="detail-section-title"><h4>Feedback quality</h4></div>
                  {visibleReview.quality_score ? (
                    <>
                      <div className="quality-score-overview">
                        <strong>{visibleReview.quality_score.overall_score}<small>/100</small></strong>
                        <QualityBadge category={visibleReview.quality_score.category} />
                      </div>
                      <div className="quality-dimension-list">
                        {Object.entries(dimensions ?? {}).map(([name, dimension]) => (
                          <div className="quality-dimension" key={name}>
                            <div><span>{name}</span><strong>{dimension.score}</strong></div>
                            <div className="progress-track"><span style={{ width: `${Math.min(100, Math.max(0, dimension.score))}%` }} /></div>
                            <p>{dimension.explanation}</p>
                          </div>
                        ))}
                      </div>
                    </>
                  ) : (
                    <p className="detail-muted">Quality scoring is not available for this review.</p>
                  )}
                </div>
              </>
            ) : null}
            {!detailLoading && !visibleReview ? (
              <div className="detail-placeholder">
                <span className="detail-placeholder-icon"><MessageCircle size={19} /></span>
                <h3>Select a review</h3>
                <p>Choose any review to see its extracted attributes, sentiment evidence and feedback quality.</p>
              </div>
            ) : null}
          </aside>
        </div>
      ) : null}
    </>
  )
}
