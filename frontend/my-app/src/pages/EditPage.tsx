import { Link } from 'react-router-dom'

const templates = ['T-Shirt', 'Shirt', 'Long-sleeve', 'Sweater', 'Pants', 'Dress']

function EditPage() {
  return (
    <main className="page">
      <div className="editor-layout">
        <aside className="template-panel" aria-label="Templates">
          <h2>Templates</h2>
          <div className="template-grid">
            {templates.map((item) => (
              <button key={item} type="button" className="template-item">
                <span className="template-icon" aria-hidden="true">
                  TS
                </span>
                <span>{item}</span>
              </button>
            ))}
          </div>
        </aside>

        <section className="canvas-panel" aria-label="Drawing area">
          <div className="toolbar">
            <button type="button">Tt</button>
            <button type="button">Fill</button>
            <button type="button">Undo</button>
            <button type="button">Redo</button>
            <button type="button">Clear</button>
          </div>
          <div className="canvas" aria-hidden="true" />
        </section>
      </div>

      <section className="filters" aria-label="Filters">
        <div className="filter-group">
          <span>Select sex</span>
          <label>
            <input type="radio" name="sex" defaultChecked /> Male
          </label>
          <label>
            <input type="radio" name="sex" /> Female
          </label>
          <label>
            <input type="radio" name="sex" /> Unisex
          </label>
        </div>

        <div className="filter-group">
          <span>Select size</span>
          <label>
            <input type="radio" name="size" /> XS
          </label>
          <label>
            <input type="radio" name="size" defaultChecked /> S
          </label>
          <label>
            <input type="radio" name="size" /> M
          </label>
          <label>
            <input type="radio" name="size" /> L
          </label>
          <label>
            <input type="radio" name="size" /> XL
          </label>
        </div>
      </section>

      <div className="page-actions">
        <Link to="/" className="button button-secondary">
          Home
        </Link>
        <Link to="/result" className="button button-primary">
          Submit
        </Link>
      </div>
    </main>
  )
}

export default EditPage
