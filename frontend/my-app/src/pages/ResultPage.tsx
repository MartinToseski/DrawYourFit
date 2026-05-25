import { useEffect, useMemo, useState } from 'react'
import { Link, useLocation } from 'react-router-dom'
import { apiUrl } from '../lib/api'

type Size = 'XS' | 'S' | 'M' | 'L' | 'XL'
type SortOption = 'likeness-desc' | 'brand-asc' | 'brand-desc' | 'price-asc' | 'price-desc'

type ResultItem = {
  id: string | number
  name: string
  price: number
  likeness: number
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

const sortOptions: Array<{ value: SortOption; label: string }> = [
  {
    value: 'likeness-desc',
    label: 'Likeness high to low',
  },
  {
    value: 'brand-asc',
    label: 'Brand A to Z',
  },
  {
    value: 'brand-desc',
    label: 'Brand Z to A',
  },
  {
    value: 'price-asc',
    label: 'Price low to high',
  },
  {
    value: 'price-desc',
    label: 'Price high to low',
  },
]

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
    likeness: 98 - (index % MAX_RESULTS),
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

const controlStyle = {
  height: '40px',
  padding: '8px 12px',
  backgroundColor: '#ffffff',
  border: '1px solid #d1d5db',
  borderRadius: '8px',
  fontSize: '14px',
  fontFamily: 'inherit',
  width: '100%',
  boxSizing: 'border-box' as const,
  appearance: 'none' as const,
  WebkitAppearance: 'none' as const,
};

function ResultPage() {
  const [sizeFilter, setSizeFilter] = useState<string>('All')
  const [minPriceInput, setMinPriceInput] = useState<string>('0')
  const [maxPriceInput, setMaxPriceInput] = useState<string>('999')
  const [colourFilter, setColourFilter] = useState<string>('All')
  const [brandFilter, setBrandFilter] = useState<string>('All')
  const [materialFilter, setMaterialFilter] = useState<string>('All')
  const [sortOption, setSortOption] = useState<SortOption>('likeness-desc')
  const [currentPage, setCurrentPage] = useState(1)

  const minPrice = useMemo(() => {
    if (minPriceInput.trim() === '') {
      return 0
    }

    const parsed = Number(minPriceInput)
    return Number.isFinite(parsed) ? parsed : 0
  }, [minPriceInput])

  const maxPrice = useMemo(() => {
    if (maxPriceInput.trim() === '') {
      return Number.POSITIVE_INFINITY
    }

    const parsed = Number(maxPriceInput)
    return Number.isFinite(parsed) ? parsed : Number.POSITIVE_INFINITY
  }, [maxPriceInput])

  const location = useLocation()
  const [apiItems, setApiItems] = useState<ResultItem[] | null>(null)

  // Map API product -> ResultItem
  const mapApiProduct = (p: any, likeness = 0): ResultItem => {
    const availColours = (p.colours || []).map((c: any) => c.name || c)
    const firstSize = (p.sizes && p.sizes[0] && p.sizes[0].size) || 'M'
    return {
      id: p.id,
      name: p.product_name || p.label || 'Product',
      price: p.price_amount || 0,
      likeness,
      size: firstSize,
      colour: availColours[0] || 'Unknown',
      brand: p.brand || 'Unknown',
      material: p.material || '',
      availableColours: availColours,
      imageUrl: p.image_url || p.image || '',
      itemUrl: p.product_url || p.itemUrl || '#',
    }
  }

  const topResults = useMemo(() => {
    // If navigated from submit, use provided results from location.state
    const nav = (location.state as any)?.result
    if (nav && Array.isArray(nav)) {
      return nav.slice(0, MAX_RESULTS).map((p: any, i: number) => mapApiProduct(p, 100 - i))
    }
    if (apiItems) return apiItems.slice(0, MAX_RESULTS)

    // fallback to static mock data while loading
    return allItems.slice(0, MAX_RESULTS)
  }, [location, apiItems])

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
      if (sortOption === 'likeness-desc') {
        return b.likeness - a.likeness
      }

      if (sortOption === 'brand-asc') {
        return a.brand.localeCompare(b.brand)
      }

      if (sortOption === 'price-asc') {
        return a.price - b.price
      }

      if (sortOption === 'price-desc') {
        return b.price - a.price
      }

      return b.brand.localeCompare(a.brand)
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
    sortOption,
  ])

  useEffect(() => {
    setCurrentPage(1)
  }, [sizeFilter, minPrice, maxPrice, colourFilter, brandFilter, materialFilter, sortOption])

  useEffect(() => {
    // Only fetch a fallback list when there are no submit results.
    const nav = (location.state as any)?.result
    if (nav && Array.isArray(nav) && nav.length > 0) return
    let cancelled = false
    ;(async () => {
      try {
        const res = await fetch(apiUrl('/api/products/?limit=30'))
        if (!res.ok) return
        const json = await res.json()
        const items = (json.results || json).map((p: any) => mapApiProduct(p, 0))
        if (!cancelled) setApiItems(items)
      } catch (e) {
        // ignore — keep nav or mock data
      }
    })()
    return () => { cancelled = true }
  }, [location])

  const totalPages = Math.max(1, Math.ceil(filteredAndSortedResults.length / PAGE_SIZE))

  const paginatedResults = useMemo(() => {
    const start = (currentPage - 1) * PAGE_SIZE
    const end = start + PAGE_SIZE
    return filteredAndSortedResults.slice(start, end)
  }, [filteredAndSortedResults, currentPage])

  return (
    <main className="page result-page">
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
              <select value={sizeFilter}
              onChange={(event) => setSizeFilter(event.target.value)}
              style={{
                  ...controlStyle,
                  backgroundImage: `url("data:image/svg+xml;charset=UTF-8,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='12' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='3' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpolyline points='6 9 12 15 18 9'%3E%3C/polyline%3E%3C/svg%3E")`,
                  backgroundRepeat: 'no-repeat',
                  backgroundPosition: 'right 10px center',
                  paddingRight: '30px'
                }}>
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
                type="text"
                inputMode="numeric"
                style={controlStyle}
                value={minPriceInput}
                onChange={(event) => setMinPriceInput(event.target.value.replace(/[^\d]/g, ''))}
              />
            </label>

            <label>
              Max price
              <input
                type="text"
                inputMode="numeric"
                style={controlStyle}
                value={maxPriceInput}
                onChange={(event) => setMaxPriceInput(event.target.value.replace(/[^\d]/g, ''))}
              />
            </label>

            <label>
              Colour
              <select value={colourFilter}
              onChange={(event) => setColourFilter(event.target.value)}
              style={{
                  ...controlStyle,
                  backgroundImage: `url("data:image/svg+xml;charset=UTF-8,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='12' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='3' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpolyline points='6 9 12 15 18 9'%3E%3C/polyline%3E%3C/svg%3E")`,
                  backgroundRepeat: 'no-repeat',
                  backgroundPosition: 'right 10px center',
                  paddingRight: '30px'
                }}>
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
              <select value={brandFilter}
              onChange={(event) => setBrandFilter(event.target.value)}
              style={{
                  ...controlStyle,
                  backgroundImage: `url("data:image/svg+xml;charset=UTF-8,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='12' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='3' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpolyline points='6 9 12 15 18 9'%3E%3C/polyline%3E%3C/svg%3E")`,
                  backgroundRepeat: 'no-repeat',
                  backgroundPosition: 'right 10px center',
                  paddingRight: '30px'
                }}>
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
              style={{
                  ...controlStyle,
                  backgroundImage: `url("data:image/svg+xml;charset=UTF-8,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='12' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='3' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpolyline points='6 9 12 15 18 9'%3E%3C/polyline%3E%3C/svg%3E")`,
                  backgroundRepeat: 'no-repeat',
                  backgroundPosition: 'right 10px center',
                  paddingRight: '30px'
                }}>
                <option value="All">All</option>
                {uniqueValues.materials.map((material) => (
                  <option key={material} value={material}>
                    {material}
                  </option>
                ))}
              </select>
            </label>

            <label>
              Sort
              <select
                value={sortOption}
                onChange={(event) => setSortOption(event.target.value as SortOption)}
              style={{
                  ...controlStyle,
                  backgroundImage: `url("data:image/svg+xml;charset=UTF-8,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='12' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='3' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpolyline points='6 9 12 15 18 9'%3E%3C/polyline%3E%3C/svg%3E")`,
                  backgroundRepeat: 'no-repeat',
                  backgroundPosition: 'right 10px center',
                  paddingRight: '30px'
                }}>
                {sortOptions.map((option) => (
                  <option key={option.value} value={option.value}>
                    {option.label}
                  </option>
                ))}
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
                    <p>Likeness: {item.likeness}%</p>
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
      </div>
    </main>
  )
}

export default ResultPage
