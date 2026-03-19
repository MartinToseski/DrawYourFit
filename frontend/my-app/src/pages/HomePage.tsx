import { Link } from 'react-router-dom'

const productRows = Array.from({ length: 5 }, (_, index) => ({
  id: index + 1,
  title: `T-Shirt ${index + 1}`,
  price: '35$ Website: Zara',
}))

function HomePage() {
  return (
    <main className="page">
      <div className="content-grid">
        <section className="preview-card" aria-label="Design preview">
          <div className="shirt-outline" aria-hidden="true">T-Shirt</div>
        </section>

        <section className="results-panel" aria-label="Suggested products">
          <div className="panel-tools" aria-hidden="true">
            <button type="button" className="icon-button" title="Expand">
              +
            </button>
            <button type="button" className="icon-button" title="Filter">
              f
            </button>
          </div>

          <ul className="product-list">
            {productRows.map((product) => (
              <li key={product.id} className="product-row">
                <div className="avatar">A</div>
                <div>
                  <h3>{product.title}</h3>
                  <p>Price: {product.price}</p>
                </div>
                <div className="thumb" aria-hidden="true">
                  TS
                </div>
              </li>
            ))}
          </ul>
        </section>
      </div>

      <div className="page-actions">
        <Link to="/edit" className="button button-secondary">
          Back to drawing
        </Link>
        <Link to="/result" className="button button-primary">
          Open result page
        </Link>
      </div>
    </main>
  )
}

export default HomePage
