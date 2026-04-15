import { describe, it, expect } from 'vitest'
import { render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { BrowserRouter } from 'react-router-dom'
import ResultPage from './ResultPage'

function renderResultPage() {
  return render(
    <BrowserRouter>
      <ResultPage />
    </BrowserRouter>,
  )
}

describe('ResultPage', () => {
  it('renders without crashing', () => {
    renderResultPage()
  })

  it('renders main Result page elements correctly', () => {
    renderResultPage()

    expect(screen.getByText('Your sketch')).toBeInTheDocument()
    expect(screen.getByText(/results \(maximum 30\)/i)).toBeInTheDocument()
    expect(screen.getByLabelText('Recommendation results')).toBeInTheDocument()
    expect(screen.getByLabelText('Filters and sorting controls')).toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'Back to edit' })).toBeInTheDocument()
  })

  it('each result card displays product name, likeness, price, and available colours', () => {
    renderResultPage()

    const resultList = screen.getByRole('list', { name: 'Result items' })
    const cards = within(resultList).getAllByRole('listitem')
    expect(cards.length).toBeGreaterThan(0)

    const firstCard = cards[0]

    expect(within(firstCard).getByRole('heading')).toBeInTheDocument()
    expect(within(firstCard).getByText(/Likeness:/i)).toBeInTheDocument()
    expect(within(firstCard).getByText(/\$/i)).toBeInTheDocument()
    expect(within(firstCard).getByText(/Available colours:/i)).toBeInTheDocument()
  })

  it('clickable result card is rendered as a link that opens in a new browser tab', () => {
    renderResultPage()

    const productLinks = screen.getAllByRole('link', {
      name: /open .* on source website/i,
    })

    expect(productLinks.length).toBeGreaterThan(0)

    const firstLink = productLinks[0]
    expect(firstLink).toHaveAttribute('target', '_blank')
    expect(firstLink).toHaveAttribute('rel', expect.stringContaining('noopener'))
    expect(firstLink).toHaveAttribute('href')
    expect(firstLink.getAttribute('href')).toContain('https://example.com/item/')
  })

  it('validates min and max price input behaviour', async () => {
    const user = userEvent.setup()
    renderResultPage()

    const minPriceInput = screen.getByRole('textbox', { name: /min price/i })
    const maxPriceInput = screen.getByRole('textbox', { name: /max price/i })

    expect(screen.getByText(/30 results/i)).toBeInTheDocument()

    await user.clear(minPriceInput)
    await user.type(minPriceInput, '-100')
    expect(minPriceInput).toHaveValue('100')

    await user.clear(minPriceInput)
    await user.type(minPriceInput, '50')
    await user.clear(maxPriceInput)
    await user.type(maxPriceInput, '50')
    expect(minPriceInput).toHaveValue('50')
    expect(maxPriceInput).toHaveValue('50')
    expect(screen.getByText(/0 results/i)).toBeInTheDocument()

    await user.clear(minPriceInput)
    await user.type(minPriceInput, '80')
    await user.clear(maxPriceInput)
    await user.type(maxPriceInput, '40')
    expect(screen.getByText(/0 results/i)).toBeInTheDocument()

    await user.clear(minPriceInput)
    await user.type(minPriceInput, '60')
    await user.clear(maxPriceInput)
    expect(screen.getByText(/6 results/i)).toBeInTheDocument()

    await user.clear(minPriceInput)
    await user.clear(maxPriceInput)
    await user.type(maxPriceInput, '24')
    expect(screen.getByText(/3 results/i)).toBeInTheDocument()

    await user.clear(minPriceInput)
    await user.type(minPriceInput, '0')
    await user.clear(maxPriceInput)
    await user.type(maxPriceInput, '999999')
    expect(screen.getByText(/30 results/i)).toBeInTheDocument()
  })

  it('validates filter functionality', async () => {
    const user = userEvent.setup()
    renderResultPage()

    const sizeSelect = screen.getByRole('combobox', { name: /size/i })
    const colourSelect = screen.getByRole('combobox', { name: /colour/i })
    const brandSelect = screen.getByRole('combobox', { name: /brand/i })
    const materialSelect = screen.getByRole('combobox', { name: /material/i })

    await user.selectOptions(sizeSelect, 'XS')
    expect(screen.getByText(/6 results/i)).toBeInTheDocument()

    await user.selectOptions(colourSelect, 'Black')
    expect(screen.getByText(/1 results/i)).toBeInTheDocument()

    await user.selectOptions(brandSelect, 'Zara')
    expect(screen.getByText(/1 results/i)).toBeInTheDocument()

    await user.selectOptions(materialSelect, 'Cotton')
    expect(screen.getByText(/1 results/i)).toBeInTheDocument()

    await user.selectOptions(sizeSelect, 'S')
    expect(screen.getByText(/0 results/i)).toBeInTheDocument()
  })

  it('supports pagination controls', async () => {
    const user = userEvent.setup()
    renderResultPage()

    const previousButton = screen.getByRole('button', { name: 'Previous' })
    const nextButton = screen.getByRole('button', { name: 'Next' })

    expect(previousButton).toBeDisabled()
    expect(nextButton).toBeEnabled()

    await user.click(nextButton)
    expect(previousButton).toBeEnabled()
  })

  it('simulates random user behaviour with monkey-style interactions', async () => {
    const user = userEvent.setup()
    renderResultPage()

    const sizeSelect = screen.getByRole('combobox', { name: /size/i })
    const colourSelect = screen.getByRole('combobox', { name: /colour/i })
    const brandSelect = screen.getByRole('combobox', { name: /brand/i })
    const materialSelect = screen.getByRole('combobox', { name: /material/i })
    const sortSelect = screen.getByRole('combobox', { name: /sort/i })
    const minPriceInput = screen.getByRole('textbox', { name: /min price/i })
    const maxPriceInput = screen.getByRole('textbox', { name: /max price/i })
    const nextButton = screen.getByRole('button', { name: 'Next' })

    const sizeOptions = ['All', 'XS', 'S', 'M', 'L', 'XL']
    const colourOptions = ['All', 'Black', 'White', 'Blue', 'Green', 'Red', 'Beige']
    const brandOptions = ['All', 'Zara', 'H&M', 'Mango', 'Reserved', 'Uniqlo']
    const materialOptions = ['All', 'Cotton', 'Linen', 'Denim', 'Wool', 'Viscose']
    const sortValues = [
      'likeness-desc',
      'brand-asc',
      'brand-desc',
      'price-asc',
      'price-desc',
    ]

    for (let i = 0; i < 5; i += 1) {
      await user.selectOptions(
        sizeSelect,
        sizeOptions[Math.floor(Math.random() * sizeOptions.length)],
      )
      await user.selectOptions(
        colourSelect,
        colourOptions[Math.floor(Math.random() * colourOptions.length)],
      )
      await user.selectOptions(
        brandSelect,
        brandOptions[Math.floor(Math.random() * brandOptions.length)],
      )
      await user.selectOptions(
        materialSelect,
        materialOptions[Math.floor(Math.random() * materialOptions.length)],
      )
      await user.selectOptions(
        sortSelect,
        sortValues[Math.floor(Math.random() * sortValues.length)],
      )

      await user.clear(minPriceInput)
      await user.type(minPriceInput, String(Math.floor(Math.random() * 120)))

      await user.clear(maxPriceInput)
      await user.type(maxPriceInput, String(Math.floor(Math.random() * 120)))

      if (!nextButton.hasAttribute('disabled')) {
        await user.click(nextButton)
      }
    }

    expect(screen.getByLabelText('Recommendation results')).toBeInTheDocument()
  })
})