import { useState } from 'react'
import { ArrowRight, Check, SlidersHorizontal, UserRound, UsersRound } from 'lucide-react'
import { ErrorNotice, EmptyState } from '../components/FeedbackStates'
import { PageHeader } from '../components/PageHeader'
import { api, getApiErrorMessage } from '../services/api'
import type { MatchingResponse } from '../types/api'

const componentLabels: Record<string, string> = {
  fit: 'Fit compatibility',
  category: 'Category match',
  preference: 'Fabric preference',
  experience: 'Testing experience',
}

export function MatchingPage() {
  const [garmentCategory, setGarmentCategory] = useState('')
  const [requiredFit, setRequiredFit] = useState('')
  const [fabric, setFabric] = useState('')
  const [result, setResult] = useState<MatchingResponse | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  async function submitRequirements(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setLoading(true)
    setError('')
    setResult(null)
    try {
      const { data } = await api.post<MatchingResponse>('/matching', {
        garment_category: garmentCategory.trim(),
        required_fit: requiredFit.trim(),
        fabric: fabric.trim(),
      })
      setResult(data)
    } catch (requestError) {
      setError(getApiErrorMessage(requestError))
    } finally {
      setLoading(false)
    }
  }

  return (
    <>
      <PageHeader
        eyebrow="Find the right people for the right test"
        title="Reviewer matching"
        description="Describe the garment you’re testing and rank suitable reviewers by fit, category, fabric and experience."
      />

      <div className="matching-layout">
        <section className="panel matching-form-panel">
          <div className="panel-heading">
            <div><h3>Testing requirements</h3><p>Tell us what your product team needs to learn.</p></div>
            <span className="matching-form-icon"><SlidersHorizontal size={17} /></span>
          </div>
          <form onSubmit={(event) => void submitRequirements(event)} className="matching-form">
            <label className="field-label" htmlFor="garment-category">Garment category</label>
            <input
              id="garment-category"
              className="text-input"
              value={garmentCategory}
              onChange={(event) => setGarmentCategory(event.target.value)}
              placeholder="e.g. Jeans, T-shirt, Dress"
              required
              maxLength={100}
            />
            <p className="field-hint">The type of garment being tested.</p>

            <label className="field-label" htmlFor="required-fit">Required fit</label>
            <input
              id="required-fit"
              className="text-input"
              value={requiredFit}
              onChange={(event) => setRequiredFit(event.target.value)}
              placeholder="e.g. Slim, Regular, Oversized"
              required
              maxLength={100}
            />
            <p className="field-hint">The fit profile you want feedback on.</p>

            <label className="field-label" htmlFor="fabric">Fabric</label>
            <input
              id="fabric"
              className="text-input"
              value={fabric}
              onChange={(event) => setFabric(event.target.value)}
              placeholder="e.g. Denim, Cotton, Linen"
              required
              maxLength={100}
            />
            <p className="field-hint">The material or fabric preference.</p>

            {error ? <ErrorNotice message={error} /> : null}
            <button type="submit" className="button button-primary matching-submit" disabled={loading}>
              {loading ? <span className="button-spinner" /> : <UsersRound size={16} />}
              {loading ? 'Finding reviewers…' : 'Find matching reviewers'}
              {!loading ? <ArrowRight size={16} /> : null}
            </button>
          </form>

          <div className="matching-form-foot">
            <span className="matching-lock"><Check size={14} /></span>
            <span>Matches are ranked from the reviewer profiles currently stored in your workspace.</span>
          </div>
        </section>

        <section className="matching-results">
          {!result && !loading ? (
            <div className="matching-intro panel">
              <span className="matching-intro-icon"><UserRound size={21} /></span>
              <p className="eyebrow">A better test starts here</p>
              <h2>Find the perspective your product needs.</h2>
              <p>Reviewer rankings include a clear score breakdown, so your team can understand why someone is a good fit.</p>
              <div className="matching-weight-list">
                <span>Fit compatibility <strong>35%</strong></span>
                <span>Category match <strong>25%</strong></span>
                <span>Fabric preference <strong>20%</strong></span>
                <span>Testing experience <strong>20%</strong></span>
              </div>
            </div>
          ) : null}

          {loading ? (
            <div className="panel matching-loading">
              <span className="matching-loading-orbit"><UsersRound size={22} /></span>
              <h3>Finding your best-fit reviewers</h3>
              <p>Comparing requirements with reviewer profiles and relevant experience…</p>
            </div>
          ) : null}

          {result ? (
            <div className="panel results-panel">
              <div className="results-heading">
                <div>
                  <p className="eyebrow">Ranked recommendations</p>
                  <h2>{result.reviewer_count} reviewers matched</h2>
                  <p>
                    {result.requirements.garment_category} · {result.requirements.required_fit} fit · {result.requirements.fabric}
                  </p>
                </div>
                <span className="results-run-id">RUN {result.match_run_id.slice(0, 8).toUpperCase()}</span>
              </div>
              {result.matches.length ? (
                <div className="match-list">
                  {result.matches.map((match) => (
                    <article className={`match-card ${match.rank === 1 ? 'match-card-top' : ''}`} key={match.reviewer_id}>
                      <div className="match-card-topline">
                        <div className="match-reviewer">
                          <span className="match-rank">{String(match.rank).padStart(2, '0')}</span>
                          <span className="reviewer-avatar"><UserRound size={18} /></span>
                          <div><strong>Reviewer {match.reviewer_id}</strong><span>{match.rank === 1 ? 'Top match' : `Ranked #${match.rank}`}</span></div>
                        </div>
                        <div className="match-score"><strong>{Math.round(match.match_score)}<small>%</small></strong><span>match score</span></div>
                      </div>
                      <div className="match-score-track"><span style={{ width: `${Math.min(100, Math.max(0, match.match_score))}%` }} /></div>
                      <div className="match-components">
                        {Object.entries(match.components).map(([name, component]) => (
                          <div className="match-component" key={name}>
                            <div className="match-component-heading"><span>{componentLabels[name] ?? name}</span><strong>{Math.round(component.score)}%</strong></div>
                            <div className="match-component-track"><span style={{ width: `${Math.min(100, Math.max(0, component.score))}%` }} /></div>
                            <p>{component.explanation}</p>
                          </div>
                        ))}
                      </div>
                    </article>
                  ))}
                </div>
              ) : (
                <EmptyState title="No reviewers matched" description="There are no reviewer profiles available for these requirements." />
              )}
            </div>
          ) : null}
        </section>
      </div>
    </>
  )
}
