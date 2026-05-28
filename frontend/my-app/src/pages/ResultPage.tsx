import { useMemo } from 'react'
import {
  Navigate,
  useLocation,
} from 'react-router-dom'

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ||
  'http://localhost:8000'

type SearchResult = {
  id: string
  label: string
  kids: boolean
  image_url?: string
  score?: number
}

const displayLabels: Record<
  string,
  string
> = {
  Longsleeve: 'Long Sleeve',
}

const templateImages: Record<
  string,
  string
> = {
  'crew-neck-tshirt':
    '/templates/tshirt.png',

  'v-neck-tshirt':
    '/templates/v-neck-tshirt.png',

  'polo-shirt':
    '/templates/polo-shirt.png',

  'crew-neck-long-sleeve':
    '/templates/long-sleeve.png',

  'v-neck-long-sleeve':
    '/templates/v-neck-long-sleeve.png',

  'zip-jacket':
    '/templates/zip-jacket.jpg',

  'crew-neck-sweater':
    '/templates/sweater.jpg',

  'straight-leg-pants':
    '/templates/pants.jpg',

  'wide-leg-pants':
    '/templates/wide-leg-pants.jpg',

  'tapered-pants':
    '/templates/tapered-pants.jpg',

  'short-sleeve-dress':
    '/templates/dress.jpg',

  'ruffle-dress':
    '/templates/ruffle-dress.jpg',

  'halter-maxi-dress':
    '/templates/halter-maxi-dress.jpg',
}

function ResultPage() {
  const location = useLocation()

  const state = location.state as {
    result?: SearchResult[]
    finalSketch?: string
    subtypeId?: string
  }

  if (!state?.result) {
    return <Navigate to="/edit" replace />
  }

  const templateImage =
    templateImages[
      state.subtypeId ||
        'crew-neck-tshirt'
    ]

  const results = useMemo(() => {
    if (Array.isArray(state.result)) {
      return state.result
    }

    return []
  }, [state.result])

  return (
    <main className="page result-page">
      <section className="result-layout">
        {/* LEFT PANEL */}
        <aside className="sketch-panel">
          <h3>Your Design</h3>

          <div
            className="sketch-frame"
            style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              minHeight: '420px',
            }}
          >
            <div
              style={{
                position: 'relative',
                width: '320px',
                height: '340px',
              }}
            >
              {/* TEMPLATE */}
              <img
                src={templateImage}
                alt="Template"
                style={{
                  position: 'absolute',
                  inset: 0,
                  width: '100%',
                  height: '100%',
                  objectFit: 'contain',
                }}
              />

              {/* SKETCH */}
              {state.finalSketch && (
                <img
                  src={state.finalSketch}
                  alt="Sketch"
                  style={{
                    position: 'absolute',
                    inset: 0,
                    width: '100%',
                    height: '100%',
                    objectFit: 'contain',
                  }}
                />
              )}
            </div>
          </div>
        </aside>

        {/* RIGHT PANEL */}
        <section className="catalog-panel">
          <div className="catalog-summary">
            <strong>
              {results.length} matches
            </strong>
          </div>

          <ul className="result-grid">
            {results.map((item) => {
              const imageUrl =
                item.image_url ||
                `${API_BASE_URL}/images_compressed/${item.id}.jpg`

              return (
                <li
                  key={item.id}
                  className="result-grid-item"
                >
                  <div className="result-link">
                    <img
                      src={imageUrl}
                      alt={item.label}
                      onError={(e) => {
                        e.currentTarget.src =
                          'https://via.placeholder.com/300x400?text=Image+Missing'
                      }}
                    />

                    <div className="result-info">
                      <h4>
                        {displayLabels[
                          item.label
                        ] || item.label}
                      </h4>

                      <p>
                        {item.kids
                          ? 'Child'
                          : 'Adult'}
                      </p>

                      {item.score && (
                        <p>
                          Similarity:{' '}
                          {Math.round(
                            item.score *
                              100,
                          )}
                          %
                        </p>
                      )}
                    </div>
                  </div>
                </li>
              )
            })}
          </ul>
        </section>
      </section>
    </main>
  )
}

export default ResultPage