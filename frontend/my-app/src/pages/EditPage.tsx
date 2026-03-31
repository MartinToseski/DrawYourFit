import { useMemo, useState } from 'react'
import { Link } from 'react-router-dom'

const templates = [
  {
    id: 'tshirt',
    name: 'T-Shirt',
    image: '/templates/tshirt.png',
    subtypes: [
      { id: 'crew-neck-tshirt', name: 'Crew Neck T-Shirt', image: '/templates/tshirt.png' },
      { id: 'v-neck-tshirt', name: 'V-Neck T-Shirt', image: '/templates/v-neck-tshirt.png' },
    ],
  },
  {
    id: 'shirt',
    name: 'Shirt',
    image: '/templates/polo-shirt.png',
    subtypes: [{ id: 'polo-shirt', name: 'Polo Shirt', image: '/templates/polo-shirt.png' }],
  },
  {
    id: 'long-sleeve',
    name: 'Long-sleeve',
    image: '/templates/long-sleeve.png',
    subtypes: [
      { id: 'crew-neck-long-sleeve', name: 'Crew Neck Long-sleeve', image: '/templates/long-sleeve.png' },
      { id: 'v-neck-long-sleeve', name: 'V-Neck Long-sleeve', image: '/templates/v-neck-long-sleeve.png' },
      { id: 'zip-jacket', name: 'Zip Jacket', image: '/templates/zip-jacket.jpg' },
    ],
  },
  {
    id: 'sweater',
    name: 'Sweater',
    image: '/templates/sweater.jpg',
    subtypes: [{ id: 'crew-neck-sweater', name: 'Crew Neck Sweater', image: '/templates/sweater.jpg' }],
  },
  {
    id: 'pants',
    name: 'Pants',
    image: '/templates/pants.jpg',
    subtypes: [
      { id: 'straight-leg-pants', name: 'Straight-Leg Pants', image: '/templates/pants.jpg' },
      { id: 'wide-leg-pants', name: 'Wide-Leg Pants', image: '/templates/wide-leg-pants.jpg' },
      { id: 'tapered-pants', name: 'Tapered Pants', image: '/templates/tapered-pants.jpg' },
    ],
  },
  {
    id: 'dress',
    name: 'Dress',
    image: '/templates/dress.jpg',
    subtypes: [
      { id: 'short-sleeve-dress', name: 'Short-Sleeve Dress', image: '/templates/dress.jpg' },
      { id: 'ruffle-dress', name: 'Ruffle Dress', image: '/templates/ruffle-dress.jpg' },
      { id: 'halter-maxi-dress', name: 'Halter Maxi Dress', image: '/templates/halter-maxi-dress.jpg' },
    ],
  },
]

function EditPage() {
  const [selectedTemplateId, setSelectedTemplateId] = useState<string | null>(null)
  const [selectedSubtypeId, setSelectedSubtypeId] = useState<string | null>(null)

  const activeTemplate = useMemo(
    () => templates.find((item) => item.id === selectedTemplateId) ?? null,
    [selectedTemplateId],
  )

  const activeSubtype = useMemo(
    () => activeTemplate?.subtypes.find((item) => item.id === selectedSubtypeId) ?? null,
    [activeTemplate, selectedSubtypeId],
  )

  const previewImage = activeSubtype?.image || activeTemplate?.image || null
 

  return (
    <main className="page">
      <div className="editor-layout">
        <aside className="template-panel" aria-label="Templates">
          <h2>Templates</h2>

          <div className="template-grid">
            {templates.map((item) => {
              const isSelected = selectedTemplateId === item.id

              return (
                <button
                  key={item.id}
                  type="button"
                  className="template-item"
                  aria-pressed={isSelected}
                  onClick={() => {
                    setSelectedTemplateId(item.id)
                    setSelectedSubtypeId(null)
                  }}
                  style={{
                    border: isSelected ? '2px solid #e42727' : undefined,
                    backgroundColor: isSelected ? '#ffffff' : undefined,
                  }}
                >
                  <img
                    src={item.image}
                    alt={item.name}
                    style={{
                      width: '72px',
                      height: '72px',
                      objectFit: 'contain',
                      display: 'block',
                      margin: '0 auto 0.5rem',
                    }}
                  />
                  <span>{item.name}</span>
                </button>
              )
            })}
          </div>

          {activeTemplate && (
            <div style={{ marginTop: '1rem' }}>
              <h3>{activeTemplate.name} options</h3>

              <div className="template-grid">
                {activeTemplate.subtypes.map((subtype) => {
                  const isSelected = selectedSubtypeId === subtype.id

                  return (
                    <button
                      key={subtype.id}
                      type="button"
                      className="template-item"
                      aria-pressed={isSelected}
                      onClick={() => setSelectedSubtypeId(subtype.id)}
                      style={{
                        border: isSelected ? '2px solid #2f6fed' : undefined,
                        backgroundColor: isSelected ? '#eef4ff' : undefined,
                      }}
                    >
                      <img
                        src={subtype.image}
                        alt={subtype.name}
                        style={{
                          width: '72px',
                          height: '72px',
                          objectFit: 'contain',
                          display: 'block',
                          margin: '0 auto 0.5rem',
                        }}
                      />
                      <span>{subtype.name}</span>
                    </button>
                  )
                })}
              </div>
            </div>
          )}
        </aside>

        <section className="canvas-panel" aria-label="Drawing area">
          <div className="toolbar">
            <button type="button">Tt</button>
            <button type="button">Fill</button>
            <button type="button">Undo</button>
            <button type="button">Redo</button>
            <button type="button">Clear</button>
          </div>

          <div
            className="canvas"
            style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              flexDirection: 'column',
              gap: '1rem',
            }}
          >
            {previewImage ? (
              <>
                <img
                  src={previewImage}
                  style={{
                    maxWidth: '350px',
                    maxHeight: '350px',
                    objectFit: 'contain',
                  }}
                />
              </>
            ) : (
              <p style={{ margin: 0, color: '#ffffff' }}>Select a template to preview it here</p>
            )}
          </div>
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