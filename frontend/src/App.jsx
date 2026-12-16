
import { useState } from 'react'
import './App.css'

const API = 'http://127.0.0.1:8000'

function formatDate(value) {
  if (!value) return 'Not available'

  const date = new Date(value)
  return Number.isNaN(date.getTime())
    ? value
    : date.toLocaleString()
}

function getDescription(item) {
  return item.content || item.snippet || 'No description is available for this source.'
}

function ReportSection({ title, children }) {
  return (
    <section className="report-section">
      <h3>{title}</h3>
      {children}
    </section>
  )
}

function ResearchReport({ result }) {
  const findings = Array.isArray(result.results) ? result.results : []
  const sources = Array.isArray(result.sources) ? result.sources : []

  const summary =
    result.summary ||
    result.executive_summary ||
    result.analysis?.summary ||
    ''

  return (
    <div className="report-content">
      <div className="report-heading">
        <span className="report-label">GENERATED INTELLIGENCE</span>
        <h2>Intelligence Report</h2>
        <p>{result.question || 'Research results'}</p>
      </div>

      <ReportSection title="Executive Summary">
        {summary ? (
          <p>{summary}</p>
        ) : (
          <p>
            Research has retrieved {findings.length} source
            {findings.length === 1 ? '' : 's'} relevant to your question.
            The findings below present the available information from those
            sources. This summary is a description of the retrieved evidence,
            not an independently generated conclusion.
          </p>
        )}
      </ReportSection>

      <ReportSection title="Key Findings">
        {findings.length > 0 ? (
          <div className="findings-list">
            {findings.map((item, index) => (
              <article
                className="finding-card"
                key={item.url || index}
              >
                <span className="finding-number">
                  FINDING {String(index + 1).padStart(2, '0')}
                </span>

                <h4>{item.title || `Research finding ${index + 1}`}</h4>
                <p>{getDescription(item)}</p>

                {item.url && (
                  <a
                    className="source-link"
                    href={item.url}
                    target="_blank"
                    rel="noopener noreferrer"
                  >
                    Read original source <span aria-hidden="true">↗</span>
                  </a>
                )}
              </article>
            ))}
          </div>
        ) : (
          <p>
            No individual findings were returned. Try running the Research
            agent again.
          </p>
        )}
      </ReportSection>

      {result.analysis && (
        <ReportSection title="Analysis">
          {typeof result.analysis === 'string' ? (
            <p>{result.analysis}</p>
          ) : (
            <div className="analysis-details">
              {Object.entries(result.analysis).map(([key, value]) => (
                <div className="analysis-item" key={key}>
                  <strong>
                    {key.replaceAll('_', ' ')}
                  </strong>
                  <p>
                    {typeof value === 'string' ||
                    typeof value === 'number' ||
                    typeof value === 'boolean'
                      ? String(value)
                      : Array.isArray(value)
                        ? value.map((entry) =>
                            typeof entry === 'string'
                              ? entry
                              : JSON.stringify(entry)
                          ).join(' · ')
                        : value == null
                          ? 'Not available'
                          : JSON.stringify(value)}
                  </p>
                </div>
              ))}
            </div>
          )}
        </ReportSection>
      )}

      {(sources.length > 0 || findings.length > 0) && (
        <ReportSection title="Sources and References">
          <p className="section-intro">
            Review the original pages to verify facts and read the complete
            context.
          </p>

          <ol className="sources-list">
            {(sources.length > 0
              ? sources.map((source) =>
                  typeof source === 'string'
                    ? { title: source, url: source }
                    : source
                )
              : findings
            ).map((source, index) => (
              <li key={source.url || index}>
                {source.url ? (
                  <a
                    href={source.url}
                    target="_blank"
                    rel="noopener noreferrer"
                  >
                    {source.title || source.url}
                  </a>
                ) : (
                  <span>{source.title || `Source ${index + 1}`}</span>
                )}
              </li>
            ))}
          </ol>
        </ReportSection>
      )}

      {result.critical_review && (
        <ReportSection title="Critical Review">
          {typeof result.critical_review === 'string' ? (
            <p>{result.critical_review}</p>
          ) : Array.isArray(result.critical_review) ? (
            <ul>
              {result.critical_review.map((item, index) => (
                <li key={index}>
                  {typeof item === 'string' ? item : JSON.stringify(item)}
                </li>
              ))}
            </ul>
          ) : (
            <div className="analysis-details">
              {Object.entries(result.critical_review).map(([key, value]) => (
                <div className="analysis-item" key={key}>
                  <strong>{key.replaceAll('_', ' ')}</strong>
                  <p>
                    {typeof value === 'string'
                      ? value
                      : JSON.stringify(value)}
                  </p>
                </div>
              ))}
            </div>
          )}
        </ReportSection>
      )}

      <ReportSection title="Research Details">
        <div className="report-metadata">
          <div>
            <span>Research status</span>
            <strong>{result.status || 'Completed'}</strong>
          </div>
          <div>
            <span>Sources retrieved</span>
            <strong>{result.result_count ?? findings.length}</strong>
          </div>
          <div>
            <span>Sources with content</span>
            <strong>{result.sources_with_content ?? 'Not available'}</strong>
          </div>
          <div>
            <span>Research date</span>
            <strong>{formatDate(result.searched_at)}</strong>
          </div>
        </div>

        {result.notice && (
          <p className="research-notice">{result.notice}</p>
        )}
      </ReportSection>
    </div>
  )
}

function App() {
  const [question, setQuestion] = useState('')
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [activeAgent, setActiveAgent] = useState('report')

  async function runAgent(agent) {
    if (!question.trim()) {
      setError('Please enter a research question first.')
      return
    }

    setLoading(true)
    setError('')
    setResult(null)
    setActiveAgent(agent)

    try {
      const endpoint = agent === 'report' ? 'report' : agent
      const url = `${API}/${endpoint}?question=${encodeURIComponent(
        question.trim()
      )}`

      const response = await fetch(url)
      const data = await response.json().catch(() => ({}))

      if (!response.ok) {
        throw new Error(
          data.detail ||
          data.message ||
          `The server returned error ${response.status}.`
        )
      }

      if (data.status === 'error') {
        throw new Error(data.message || 'The agent could not complete the request.')
      }

      setResult(data)
    } catch (err) {
      setError(
        `${err.message}. Check that the FastAPI backend is running at ${API} and that the requested endpoint is working.`
      )
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">M</div>
          <div>
            <h2>Multi-Agent</h2>
            <span>INTELLIGENCE SYSTEM</span>
          </div>
        </div>

        <div className="sidebar-label">WORKSPACE</div>

        <button
          className="nav-item active"
          onClick={() => {
            setResult(null)
            setError('')
          }}
        >
          <span>◈</span> Intelligence Dashboard
        </button>

        <div className="sidebar-label">SPECIALIZED AGENTS</div>

        <button
          className={`nav-item ${activeAgent === 'research' ? 'selected' : ''}`}
          onClick={() => runAgent('research')}
        >
          <span>⌕</span> Research Agent
        </button>

        <button
          className={`nav-item ${activeAgent === 'analyze' ? 'selected' : ''}`}
          onClick={() => runAgent('analyze')}
        >
          <span>▥</span> Analysis Agent
        </button>

        <button
          className={`nav-item ${activeAgent === 'challenge' ? 'selected' : ''}`}
          onClick={() => runAgent('challenge')}
        >
          <span>◇</span> Devil's Advocate
        </button>

        <div className="sidebar-bottom">
          <div className="status-dot" />
          <span>Intelligence workspace</span>
          <small>v1.0</small>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div>
            <span className="breadcrumb">Workspace / </span>
            <span>Intelligence Dashboard</span>
          </div>
          <span className="system-status">
            <span className="status-dot" /> SYSTEM READY
          </span>
        </header>

        <section className="welcome-section">
          <div className="eyebrow">
            <span className="eyebrow-line" />
            MULTI-AGENT RESEARCH PLATFORM
          </div>

          <h1>
            Turn questions into
            <br />
            <span>actionable intelligence.</span>
          </h1>

          <p className="welcome-description">
            Coordinate specialized research, analysis, and critical review
            agents to explore a topic and organize the available evidence
            into a readable report.
          </p>
        </section>

        <section className="agent-grid">
          <button
            className="agent-card"
            onClick={() => runAgent('research')}
            disabled={loading}
          >
            <div className="agent-icon research-icon">⌕</div>
            <div className="agent-card-title">Research Agent</div>
            <p>Find relevant webpages and collect source material.</p>
            <span className="agent-action">RUN RESEARCH ↗</span>
          </button>

          <button
            className="agent-card"
            onClick={() => runAgent('analyze')}
            disabled={loading}
          >
            <div className="agent-icon analysis-icon">▥</div>
            <div className="agent-card-title">Analysis Agent</div>
            <p>Organize retrieved information and identify key points.</p>
            <span className="agent-action">RUN ANALYSIS ↗</span>
          </button>

          <button
            className="agent-card"
            onClick={() => runAgent('challenge')}
            disabled={loading}
          >
            <div className="agent-icon challenge-icon">◇</div>
            <div className="agent-card-title">Devil's Advocate</div>
            <p>Review findings for gaps and claims needing verification.</p>
            <span className="agent-action">CHALLENGE FINDINGS ↗</span>
          </button>
        </section>

        <section className="question-panel">
          <div className="panel-heading">
            <div>
              <span className="section-kicker">START AN INVESTIGATION</span>
              <h2>What would you like to understand?</h2>
            </div>
            <span className="input-counter">
              {question.length} characters
            </span>
          </div>

          <textarea
            value={question}
            onChange={(event) => setQuestion(event.target.value)}
            placeholder="Example: What are the major components of Artificial Intelligence, and what are their real-world applications, benefits, limitations, and risks?"
            rows={4}
            onKeyDown={(event) => {
              if (
                event.key === 'Enter' &&
                !event.shiftKey &&
                !event.nativeEvent.isComposing
              ) {
                event.preventDefault()
                runAgent('report')
              }
            }}
          />

          <div className="question-footer">
            <span>Press Enter to generate · Shift + Enter for a new line</span>

            <button
              className="generate-button"
              onClick={() => runAgent('report')}
              disabled={loading}
            >
              {loading ? 'Generating report...' : 'Generate intelligence report'}
              {!loading && <span>↗</span>}
            </button>
          </div>
        </section>

        {error && (
          <div className="error-message" role="alert">
            <strong>Something went wrong</strong>
            <p>{error}</p>
          </div>
        )}

        {loading && (
          <div className="loading-panel" role="status">
            <div className="loading-spinner" />
            <div>
              <strong>Working on your investigation</strong>
              <p>
                The selected agent is processing your question. This may take
                a little while.
              </p>
            </div>
          </div>
        )}

        {result && !loading && (
          <ResearchReport result={result} />
        )}

        <footer className="page-footer">
          <span>Multi-Agent Intelligence</span>
          <span>Research · Analysis · Critical Review</span>
        </footer>
      </main>
    </div>
  )
}

export default App
