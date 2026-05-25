import { describe, it, expect, vi } from 'vitest'
import { render, screen, fireEvent } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { BrowserRouter } from 'react-router-dom'
import EditPage from './EditPage'

Object.defineProperty(HTMLCanvasElement.prototype, 'getContext', {
  value: vi.fn(() => ({
    beginPath: vi.fn(),
    moveTo: vi.fn(),
    lineTo: vi.fn(),
    stroke: vi.fn(),
    clearRect: vi.fn(),
    drawImage: vi.fn(),
    getImageData: vi.fn(() => ({ data: new Uint8ClampedArray() })),
    putImageData: vi.fn(),
    createImageData: vi.fn(),
    setTransform: vi.fn(),
    save: vi.fn(),
    restore: vi.fn(),
  } as unknown as CanvasRenderingContext2D)),
})

function renderEditPage(){
    return render(
        <BrowserRouter>
            <EditPage />
        </BrowserRouter>,
    )
}

describe('EditPage', () => {
    it('renders without crashing', () => {
        renderEditPage()
    })

    it('renders main Edit page elements correctly', () => {
        renderEditPage()

        expect(screen.getByRole('complementary', {name: /templates/i})).toBeInTheDocument()
        expect(screen.getByRole('region', {name: /drawing area/i})).toBeInTheDocument()
        expect(screen.getByRole('region', {name: /filters/i})).toBeInTheDocument()
        expect(screen.getByRole('heading', {name: /templates/i, level:2})).toBeInTheDocument()
    })

    it('renders all drawing tools and buttons', () => {
      renderEditPage()

      expect(screen.getByRole('button', { name: /✏️ Pen/i })).toBeInTheDocument()
      expect(screen.getByRole('button', { name: /🧽 Eraser/i })).toBeInTheDocument()

      expect(screen.getByRole('button', { name: /Undo/i })).toBeInTheDocument()
      expect(screen.getByRole('button', { name: /Redo/i })).toBeInTheDocument()
      expect(screen.getByRole('button', { name: /Clear/i })).toBeInTheDocument()

      expect(screen.getByRole('button', { name: /Submit →/i })).toBeInTheDocument()
    })

    it('switches between brush dots and eraser slider', async () => {
      const user = userEvent.setup()
      renderEditPage()
      expect(screen.getByLabelText(/Brush size 6/i)).toBeInTheDocument()

      const eraserBtn = screen.getByRole('button', { name: /🧽 Eraser/i })
      await user.click(eraserBtn)

      expect(screen.getByLabelText(/Eraser size/i)).toBeInTheDocument()
      expect(screen.queryByLabelText(/Brush size 6/i)).not.toBeInTheDocument()
    })

    it('renders gender and size filters correctly', () => {
      renderEditPage()

      expect(screen.getByLabelText(/^Male$/i)).toBeInTheDocument()
      expect(screen.getByLabelText(/female/i)).toBeInTheDocument()
      expect(screen.getByLabelText(/unisex/i)).toBeInTheDocument()

      const sizes = ['XS', 'S', 'M', 'L', 'XL']
      sizes.forEach(size => {
        expect(screen.getByLabelText(new RegExp(`^${size}$`, 'i'))).toBeInTheDocument()
      })
    })

    it('handles rapid undo/redo without crashing', async () => {
      const user = userEvent.setup()
      renderEditPage()
      const undoBtn = screen.getByRole('button', { name: /undo/i })

      for(let i=0; i<20; i++) {
        await user.click(undoBtn)
      }

      expect(screen.getByText(/templates/i)).toBeInTheDocument()
    })

    it('shows a toast error if submitting without selecting a template', async () => {
      const user = userEvent.setup()
      renderEditPage()

      const submitBtn = screen.getByRole('button', { name: /Submit →/i })
      await user.click(submitBtn)

      const toastMessage = await screen.findByText(/⚠️ Please draw something on the canvas before submitting./i)
      expect(toastMessage).toBeInTheDocument()
    })

    it('updates the color when a preset swatch is clicked', async () => {
      const user = userEvent.setup()
      renderEditPage()

      const pickerBtn = screen.getByRole('button', { name: /open colour picker/i });

      await user.click(pickerBtn);

      const redSwatch = screen.getByRole('button', { name: /#e42727/i });
      await user.click(redSwatch);

      expect(pickerBtn).toHaveStyle({ background: '#e42727' });
    })

    it('updates the color when selecting a shade from the horizontal color bar', async () => {
      const user = userEvent.setup()
      renderEditPage()

      const pickerBtn = screen.getByRole('button', { name: /open colour picker/i });
      await user.click(pickerBtn);

      const colorBar = screen.getByLabelText(/Custom color picker/i, { selector: 'input' });

      const newShade = '#013220';
      fireEvent.input(colorBar, { target: { value: newShade } });

      expect(pickerBtn).toHaveStyle({ background: newShade });
    })

    it('displays subcategories when a main template category is clicked', async () => {
      const user = userEvent.setup()
      renderEditPage()

      const tshirtCategory = screen.getByRole('button', { name: /t-shirt/i });
      await user.click(tshirtCategory);

      const crewNeckBtn = await screen.findByRole('button', { name: /crew neck/i });
      expect(crewNeckBtn).toBeInTheDocument();

      expect(screen.queryByRole('button', { name: /canvas tote/i })).not.toBeInTheDocument();
    })
})