import { useRef, useState } from 'react'
import { ArrowRight, Check, FileSpreadsheet, ShieldCheck, Upload, X } from 'lucide-react'
import { Link } from 'react-router-dom'
import { ErrorNotice } from '../components/FeedbackStates'
import { PageHeader } from '../components/PageHeader'
import { api, getApiErrorMessage } from '../services/api'
import type { UploadResponse } from '../types/api'

export function UploadPage() {
  const fileInput = useRef<HTMLInputElement>(null)
  const [file, setFile] = useState<File | null>(null)
  const [dragging, setDragging] = useState(false)
  const [uploading, setUploading] = useState(false)
  const [error, setError] = useState('')
  const [result, setResult] = useState<UploadResponse | null>(null)

  function chooseFile(nextFile?: File) {
    setError('')
    setResult(null)
    if (!nextFile) return
    if (!nextFile.name.toLowerCase().endsWith('.csv')) {
      setFile(null)
      setError('Please choose a CSV file. Other file types are not supported.')
      return
    }
    setFile(nextFile)
  }

  async function submitUpload() {
    if (!file) return
    setUploading(true)
    setError('')
    setResult(null)
    const body = new FormData()
    body.append('file', file)
    try {
      const response = await api.post<UploadResponse>('/upload', body, {
        timeout: 10 * 60 * 1000,
      })
      setResult(response.data)
    } catch (requestError) {
      setError(getApiErrorMessage(requestError))
    } finally {
      setUploading(false)
    }
  }

  const preview = result?.preview ?? []

  return (
    <>
      <PageHeader
        eyebrow="Bring your customer voice"
        title="Upload feedback"
        description="Add a CSV of customer reviews and we’ll turn it into structured product insights."
      />

      <div className="upload-layout">
        <section className="panel upload-panel">
          {!result ? (
            <>
              <div className="panel-heading upload-panel-heading">
                <div>
                  <h3>Choose a dataset</h3>
                  <p>Your file is validated and analyzed before it is saved.</p>
                </div>
                <span className="secure-label"><ShieldCheck size={15} /> Private workspace</span>
              </div>

              <button
                type="button"
                className={`drop-zone ${dragging ? 'drop-zone-active' : ''} ${file ? 'drop-zone-has-file' : ''}`}
                onClick={() => fileInput.current?.click()}
                onDragOver={(event) => {
                  event.preventDefault()
                  setDragging(true)
                }}
                onDragLeave={() => setDragging(false)}
                onDrop={(event) => {
                  event.preventDefault()
                  setDragging(false)
                  chooseFile(event.dataTransfer.files[0])
                }}
                disabled={uploading}
              >
                <span className="drop-zone-icon">
                  {file ? <FileSpreadsheet size={25} /> : <Upload size={24} />}
                </span>
                {file ? (
                  <>
                    <strong>{file.name}</strong>
                    <span>{(file.size / 1024).toFixed(1)} KB · Ready to analyze</span>
                  </>
                ) : (
                  <>
                    <strong>Drop your CSV here, or browse files</strong>
                    <span>CSV format only · Maximum size depends on your API deployment</span>
                  </>
                )}
                <input
                  ref={fileInput}
                  className="visually-hidden"
                  type="file"
                  accept=".csv,text/csv"
                  onChange={(event) => chooseFile(event.target.files?.[0])}
                  disabled={uploading}
                />
              </button>

              {error ? <ErrorNotice message={error} /> : null}

              <div className="upload-guidance">
                <h4>Before you upload</h4>
                <ul>
                  <li><Check size={15} /> Include a <code>feedback</code> or <code>Review Text</code> column with the review text.</li>
                  <li><Check size={15} /> Product category and rating columns add useful context.</li>
                  <li><Check size={15} /> Empty feedback rows and duplicate records are removed automatically.</li>
                </ul>
              </div>

              <div className="upload-actions">
                {file ? (
                  <button
                    type="button"
                    className="button button-quiet"
                    onClick={() => {
                      setFile(null)
                      if (fileInput.current) fileInput.current.value = ''
                    }}
                    disabled={uploading}
                  >
                    <X size={16} /> Remove file
                  </button>
                ) : <span />}
                <button
                  type="button"
                  className="button button-primary"
                  onClick={() => void submitUpload()}
                  disabled={!file || uploading}
                >
                  {uploading ? <span className="button-spinner" /> : <Upload size={16} />}
                  {uploading ? 'Analyzing dataset…' : 'Upload and analyze'}
                </button>
              </div>
              {uploading ? (
                <p className="upload-processing-note">
                  Larger files can take several minutes to analyze. Keep this page open.
                </p>
              ) : null}
            </>
          ) : (
            <div className="upload-success">
              <span className="success-icon"><Check size={22} /></span>
              <p className="eyebrow">Analysis complete</p>
              <h2>{result.filename} is ready</h2>
              <p className="success-description">
                Your feedback has been processed and saved. Explore the review details or open the analytics dashboard.
              </p>
              <div className="upload-result-stats">
                <div><strong>{result.processed_records.toLocaleString()}</strong><span>Reviews analyzed</span></div>
                <div><strong>{result.removed_records.toLocaleString()}</strong><span>Records removed</span></div>
                <div><strong>{result.columns.length}</strong><span>Data fields</span></div>
              </div>
              <div className="success-actions">
                <Link to={`/feedback?dataset=${result.dataset_id}`} className="button button-primary">
                  Explore feedback <ArrowRight size={16} />
                </Link>
                <Link to={`/analytics?dataset=${result.dataset_id}`} className="button button-secondary">
                  View analytics
                </Link>
              </div>
              <button
                type="button"
                className="text-button upload-again"
                onClick={() => {
                  setResult(null)
                  setFile(null)
                }}
              >
                Upload another file
              </button>
            </div>
          )}
        </section>

        <aside className="upload-aside">
          <div className="upload-aside-intro">
            <span className="aside-sparkle"><FileSpreadsheet size={17} /></span>
            <p className="eyebrow">One upload, many signals</p>
            <h2>From raw reviews to a clearer point of view.</h2>
          </div>
          <div className="upload-steps">
            <div className="upload-step">
              <span className="step-number">01</span>
              <div><strong>Validate</strong><p>We check your file and clean invalid or duplicate rows.</p></div>
            </div>
            <div className="upload-step">
              <span className="step-number">02</span>
              <div><strong>Understand</strong><p>Attributes, sentiment and feedback quality are analyzed.</p></div>
            </div>
            <div className="upload-step">
              <span className="step-number">03</span>
              <div><strong>Take action</strong><p>Explore trends and match reviewers for your next test.</p></div>
            </div>
          </div>
          <div className="upload-aside-foot">
            <span className="aside-foot-mark">T</span>
            <span>Designed for the details that make a garment feel right.</span>
          </div>
        </aside>
      </div>

      {result && preview.length ? (
        <section className="panel upload-preview-panel">
          <div className="panel-heading">
            <div><h3>Processed preview</h3><p>First {preview.length} analyzed reviews</p></div>
            <span className="panel-kicker">SAVED TO WORKSPACE</span>
          </div>
          <div className="table-scroll">
            <table className="data-table">
              <thead><tr><th>Customer feedback</th><th>Sentiment</th><th>Quality</th><th>Attributes</th></tr></thead>
              <tbody>
                {preview.map((row, index) => {
                  const quality = row.feedback_quality as { overall_score?: number } | undefined
                  const aspects = row.aspect_sentiment as Record<string, { sentiment?: string }> | undefined
                  const attributes = aspects ? Object.keys(aspects) : []
                  return (
                    <tr key={`${String(row.feedback ?? index)}-${index}`}>
                      <td className="feedback-cell">{String(row.feedback ?? '')}</td>
                      <td><span className={`sentiment-badge sentiment-${String(row.review_sentiment ?? 'neutral')}`}>{String(row.review_sentiment ?? 'Unknown')}</span></td>
                      <td>{quality?.overall_score ?? '—'}{quality?.overall_score != null ? '/100' : ''}</td>
                      <td>{attributes.length ? attributes.join(', ') : 'None detected'}</td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>
        </section>
      ) : null}
    </>
  )
}
