import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import { BrowserRouter } from 'react-router-dom'
import ResultPage from './ResultPage'

describe('ResultPage', () => {
  it('renders without crashing', () => {
    render(
      <BrowserRouter>
        <ResultPage />
      </BrowserRouter>
    )
  })

  it('renders main result page sections', () => {
    render(
      <BrowserRouter>
        <ResultPage />
      </BrowserRouter>
    )

    expect(screen.getByText('Your sketch')).toBeInTheDocument()
    expect(screen.getByText(/results \(maximum 30\)/i)).toBeInTheDocument()
  })

  it('renders filter controls', () => {
    render(
      <BrowserRouter>
        <ResultPage />
      </BrowserRouter>
    )

    expect(screen.getByText('Size')).toBeInTheDocument()
    expect(screen.getByText('Min price')).toBeInTheDocument()
    expect(screen.getByText('Max price')).toBeInTheDocument()
    expect(screen.getByText('Colour')).toBeInTheDocument()
    expect(screen.getByText('Brand')).toBeInTheDocument()
    expect(screen.getByText('Material')).toBeInTheDocument()
    expect(screen.getByText('Sort')).toBeInTheDocument()
  })

  it('renders pagination controls', () => {
    render(
      <BrowserRouter>
        <ResultPage />
      </BrowserRouter>
    )

    expect(screen.getByRole('button', { name: 'Previous' })).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Next' })).toBeInTheDocument()
  })

  it('renders back to edit link', () => {
    render(
      <BrowserRouter>
        <ResultPage />
      </BrowserRouter>
    )

    expect(screen.getByRole('link', { name: 'Back to edit' })).toBeInTheDocument()
  })
})