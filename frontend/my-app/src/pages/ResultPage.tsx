import { Link } from 'react-router-dom'

function ResultPage() {
  return (
    <main className="page">
      <section className="result-shell">
        <h2>Your best fit is ready</h2>
        <p>
          This page is now linked in the app structure and can hold your final AI outfit
          recommendations.
        </p>

        <div className="result-card" aria-hidden="true">
          Recommended piece: T-Shirt 3
        </div>
      </section>

      <div className="page-actions">
        <Link to="/edit" className="button button-secondary">
          Back to edit
        </Link>
        <Link to="/" className="button button-primary">
          Back to home
        </Link>
      </div>
    </main>
  )
}

export default ResultPage
