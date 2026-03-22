import { useEffect, useMemo, useState } from 'react'
import { Link } from 'react-router-dom'

type Size = 'XS' | 'S' | 'M' | 'L' | 'XL'
type SortDirection = 'asc' | 'desc'

type ResultItem = {
  id: number
  name: string
  price: number
  size: Size
  colour: string
  brand: string
  material: string
  availableColours: string[]
  imageUrl: string
  itemUrl: string
}

const PAGE_SIZE = 6
const MAX_RESULTS = 30

const allItems: ResultItem[] = Array.from({ length: 34 }, (_, index) => {
  const itemIndex = index + 1
  const sizes: Size[] = ['XS', 'S', 'M', 'L', 'XL']
  const colours = ['Black', 'White', 'Blue', 'Green', 'Red', 'Beige']
  const brands = ['Zara', 'H&M', 'Mango', 'Reserved', 'Uniqlo']
  const materials = ['Cotton', 'Linen', 'Denim', 'Wool', 'Viscose']

  const size = sizes[index % sizes.length]
  const colour = colours[index % colours.length]
  const brand = brands[index % brands.length]
  const material = materials[index % materials.length]

  return {
    id: itemIndex,
    name: `${brand} Essential ${material} Top ${itemIndex}`,
    price: 24 + (index % 10) * 5,
    size,
    colour,
    brand,
    material,
    availableColours: [
      colour,
      colours[(index + 1) % colours.length],
      colours[(index + 2) % colours.length],
    ],
    imageUrl: `https://picsum.photos/seed/drawfit-${itemIndex}/360/420`,
    itemUrl: `https://example.com/item/${itemIndex}`,
  }
})

function ResultPage() {
  const [sizeFilter, setSizeFilter] = useState<string>('All')
  const [minPrice, setMinPrice] = useState<number>(0)
  const [maxPrice, setMaxPrice] = useState<number>(999)
  const [colourFilter, setColourFilter] = useState<string>('All')
  const [brandFilter, setBrandFilter] = useState<string>('All')
  const [materialFilter, setMaterialFilter] = useState<string>('All')
  const [sortDirection, setSortDirection] = useState<SortDirection>('asc')
  const [currentPage, setCurrentPage] = useState(1)

  const topResults = useMemo(() => allItems.slice(0, MAX_RESULTS), [])

  const uniqueValues = useMemo(() => {
    return {
      sizes: [...new Set(topResults.map((item) => item.size))],
      colours: [...new Set(topResults.map((item) => item.colour))],
      brands: [...new Set(topResults.map((item) => item.brand))],
      materials: [...new Set(topResults.map((item) => item.material))],
    }
  }, [topResults])

  const filteredAndSortedResults = useMemo(() => {
    const filtered = topResults.filter((item) => {
      const matchesSize = sizeFilter === 'All' || item.size === sizeFilter
      const matchesColour = colourFilter === 'All' || item.colour === colourFilter
      const matchesBrand = brandFilter === 'All' || item.brand === brandFilter
      const matchesMaterial = materialFilter === 'All' || item.material === materialFilter

      const matchesPrice = item.price >= minPrice && item.price <= maxPrice

      return matchesSize && matchesColour && matchesBrand && matchesMaterial && matchesPrice
    })

    const sorted = [...filtered].sort((a, b) => {
      const comparison = a.price - b.price

      return sortDirection === 'asc' ? comparison : -comparison
    })

    return sorted
  }, [
    topResults,
    sizeFilter,
    minPrice,
    maxPrice,
    colourFilter,
    brandFilter,
    materialFilter,
    sortDirection,
  ])

  useEffect(() => {
    setCurrentPage(1)
  }, [sizeFilter, minPrice, maxPrice, colourFilter, brandFilter, materialFilter, sortDirection])

  const totalPages = Math.max(1, Math.ceil(filteredAndSortedResults.length / PAGE_SIZE))

  const paginatedResults = useMemo(() => {
    const start = (currentPage - 1) * PAGE_SIZE
    const end = start + PAGE_SIZE
    return filteredAndSortedResults.slice(start, end)
  }, [filteredAndSortedResults, currentPage])

  return (
    <main className="page">
      <section className="result-shell">
        <h2>Your best fit is ready</h2>
        <p>
          Showing up to 30 matched items with filters, sorting, and pagination by 6 results
          per page.
        </p>
      </section>

      <section className="result-layout" aria-label="Sketch and recommendation results">
        <aside className="sketch-panel" aria-label="Your sketch preview">
          <h3>Your sketch</h3>
          <div className="sketch-frame" aria-hidden="true">
            <div className="shirt-outline">Sketch</div>
          </div>
        </aside>

        <section className="catalog-panel" aria-label="Recommendation results">
          <div className="catalog-summary">
            <strong>
              {filteredAndSortedResults.length} results (maximum {MAX_RESULTS})
            </strong>
          </div>

          <div className="result-controls" aria-label="Filters and sorting controls">
            <label>
              Size
              <select value={sizeFilter} onChange={(event) => setSizeFilter(event.target.value)}>
                <option value="All">All</option>
                {uniqueValues.sizes.map((size) => (
                  <option key={size} value={size}>
                    {size}
                  </option>
                ))}
              </select>
            </label>

            <label>
              Min price
              <input
                type="number"
                min={0}
                value={minPrice}
                onChange={(event) => setMinPrice(Number(event.target.value) || 0)}
              />
            </label>

            <label>
              Max price
              <input
                type="number"
                min={0}
                value={maxPrice}
                onChange={(event) => setMaxPrice(Number(event.target.value) || 0)}
              />
            </label>

            <label>
              Colour
              <select value={colourFilter} onChange={(event) => setColourFilter(event.target.value)}>
                <option value="All">All</option>
                {uniqueValues.colours.map((colour) => (
                  <option key={colour} value={colour}>
                    {colour}
                  </option>
                ))}
              </select>
            </label>

            <label>
              Brand
              <select value={brandFilter} onChange={(event) => setBrandFilter(event.target.value)}>
                <option value="All">All</option>
                {uniqueValues.brands.map((brand) => (
                  <option key={brand} value={brand}>
                    {brand}
                  </option>
                ))}
              </select>
            </label>

            <label>
              Material
              <select
                value={materialFilter}
                onChange={(event) => setMaterialFilter(event.target.value)}
              >
                <option value="All">All</option>
                {uniqueValues.materials.map((material) => (
                  <option key={material} value={material}>
                    {material}
                  </option>
                ))}
              </select>
            </label>

            <label>
              Sort price
              <select
                value={sortDirection}
                onChange={(event) => setSortDirection(event.target.value as SortDirection)}
              >
                <option value="asc">Ascending</option>
                <option value="desc">Descending</option>
              </select>
            </label>
          </div>

          <ul className="result-grid" aria-label="Result items">
            {paginatedResults.map((item) => (
              <li key={item.id} className="result-grid-item">
                <a
                  className="result-link"
                  href={item.itemUrl}
                  target="_blank"
                  rel="noopener noreferrer"
                  aria-label={`Open ${item.name} on source website`}
                >
                  <img src={item.imageUrl} alt={item.name} loading="lazy" />
                  <div className="result-info">
                    <h4>{item.name}</h4>
                    <p>${item.price}</p>
                    <p>Available colours: {item.availableColours.join(', ')}</p>
                  </div>
                </a>
              </li>
            ))}
          </ul>

          <nav className="pagination" aria-label="Pagination">
            <button
              type="button"
              onClick={() => setCurrentPage((page) => Math.max(1, page - 1))}
              disabled={currentPage === 1}
            >
              Previous
            </button>

            {Array.from({ length: totalPages }, (_, index) => {
              const pageNumber = index + 1

              return (
                <button
                  key={pageNumber}
                  type="button"
                  onClick={() => setCurrentPage(pageNumber)}
                  className={pageNumber === currentPage ? 'active' : ''}
                  aria-current={pageNumber === currentPage ? 'page' : undefined}
                >
                  {pageNumber}
                </button>
              )
            })}

            <button
              type="button"
              onClick={() => setCurrentPage((page) => Math.min(totalPages, page + 1))}
              disabled={currentPage === totalPages}
            >
              Next
            </button>
          </nav>
        </section>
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
