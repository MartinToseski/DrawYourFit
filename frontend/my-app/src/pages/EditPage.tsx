import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'

// ***************************************************
// TYPES
// ***************************************************
interface Point {
  x: number
  y: number
}

interface Stroke {
  type: 'draw'
  points: Point[]
  color: string
  size: number
}

interface PasteItem {
  type: 'image'
  dataUrl: string
  x: number
  y: number
  w: number
  h: number
}

type HistoryItem = Stroke | PasteItem

// ***************************************************
// CONSTANTS
// ***************************************************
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

const BRUSH_SIZES = [3, 6, 12, 20]

const PRESET_COLORS = [
  '#000000', '#ffffff', '#e42727', '#ff8c00',
  '#f5d800', '#3dbf3d', '#2f6fed', '#9b30ff',
  '#ff69b4', '#00bcd4', '#795548', '#607d8b',
]

// ***************************************************
// DRAWING FUNCTIONALITY
// ***************************************************
// TOAST MESSAGE
function Toast({ message, onClose }: { message: string; onClose: () => void }) {
  useEffect(() => {
    const t = setTimeout(onClose, 3500)
    return () => clearTimeout(t)
  }, [onClose])

  return (
    <div style={{
      position: 'fixed',
      bottom: '2rem',
      left: '50%',
      transform: 'translateX(-50%)',
      background: '#e42727',
      color: '#fff',
      padding: '12px 24px',
      borderRadius: '999px',
      fontWeight: 600,
      fontSize: '14px',
      zIndex: 9999,
      boxShadow: '0 4px 20px rgba(228,39,39,0.35)',
      display: 'flex',
      alignItems: 'center',
      gap: '10px',
      animation: 'slideUp 0.25s ease',
    }}>
      <span>⚠️</span>
      {message}
      <button
        onClick={onClose}
        style={{ background: 'none', border: 'none', color: '#fff', cursor: 'pointer', fontSize: '16px', padding: 0, marginLeft: '4px' }}
      >×</button>
    </div>
  )
}

// TOOLTIP
function Tooltip({ label, children }: { label: string; children: React.ReactNode }) {
  const [show, setShow] = useState(false)
  return (
    <span
      style={{ position: 'relative', display: 'inline-flex' }}
      onMouseEnter={() => setShow(true)}
      onMouseLeave={() => setShow(false)}
    >
      {children}
      {show && (
        <span style={{
          position: 'absolute',
          bottom: 'calc(100% + 6px)',
          left: '50%',
          transform: 'translateX(-50%)',
          background: '#252126',
          color: '#fff',
          padding: '4px 10px',
          borderRadius: '6px',
          fontSize: '12px',
          whiteSpace: 'nowrap',
          pointerEvents: 'none',
          zIndex: 100,
        }}>
          {label}
        </span>
      )}
    </span>
  )
}

// COLOR WHEEL
function ColorPicker({ color, onChange }: { color: string; onChange: (c: string) => void }) {
  const [open, setOpen] = useState(false)
  const ref = useRef<HTMLDivElement>(null)

  useEffect(() => {
    function handle(e: MouseEvent) {
      if (ref.current && !ref.current.contains(e.target as Node)) setOpen(false)
    }
    document.addEventListener('mousedown', handle)
    return () => document.removeEventListener('mousedown', handle)
  }, [])

  return (
    <div ref={ref} style={{ position: 'relative' }}>
      <Tooltip label="Pick colour">
        <button
          type="button"
          onClick={() => setOpen(o => !o)}
          style={{
            width: '34px',
            height: '34px',
            borderRadius: '50%',
            border: '2px solid var(--line)',
            background: color,
            cursor: 'pointer',
            padding: 0,
            boxShadow: '0 0 0 2px #fff inset',
            flexShrink: 0,
          }}
          aria-label="Open colour picker"
        />
      </Tooltip>

      {open && (
        <div style={{
          position: 'absolute',
          top: 'calc(100% + 8px)',
          left: '50%',
          transform: 'translateX(-50%)',
          background: '#fff',
          border: '1px solid var(--line)',
          borderRadius: '12px',
          padding: '12px',
          zIndex: 200,
          boxShadow: '0 8px 30px rgba(0,0,0,0.15)',
          width: '200px',
        }}>
          {/* Native color wheel */}
          <div style={{ marginBottom: '10px' }}>
            <input
              type="color"
              value={color}
              onChange={e => onChange(e.target.value)}
              style={{ width: '100%', height: '40px', border: 'none', cursor: 'pointer', borderRadius: '8px' }}
            />
          </div>

          {/* Preset swatches */}
          <div style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(6, 1fr)',
            gap: '6px',
          }}>
            {PRESET_COLORS.map(c => (
              <button
                key={c}
                type="button"
                onClick={() => { onChange(c); setOpen(false) }}
                style={{
                  width: '24px',
                  height: '24px',
                  borderRadius: '50%',
                  background: c,
                  border: c === color ? '2px solid #2f6fed' : '1px solid var(--line)',
                  cursor: 'pointer',
                  padding: 0,
                }}
                aria-label={c}
              />
            ))}
          </div>
        </div>
      )}
    </div>
  )
}

// ***************************************************
// MAIN COMPONENT
// ***************************************************
function EditPage() {
  const [selectedTemplateId, setSelectedTemplateId] = useState<string | null>(null)
  const [selectedSubtypeId, setSelectedSubtypeId] = useState<string | null>(null)

  const [gender, setGender] = useState<string>('male')
  const [size, setSize] = useState<string>('S')

  const navigate = useNavigate()
  const canvasRef = useRef<HTMLCanvasElement>(null)
  const [isDrawing, setIsDrawing] = useState(false)
  const [drawColor, setDrawColor] = useState('#000000')
  const [brushSize, setBrushSize] = useState(BRUSH_SIZES[1])
  const [tool, setTool] = useState<'pen' | 'eraser'>('pen')
  const lastPoint = useRef<Point | null>(null)

  const [history, setHistory] = useState<ImageData[]>([])
  const [historyIndex, setHistoryIndex] = useState(-1)

  const [canvasError, setCanvasError] = useState(false)
  const [toast, setToast] = useState<string | null>(null)
  const [isSubmitting, setIsSubmitting] = useState(false)

  const activeTemplate = useMemo(
    () => templates.find((item) => item.id === selectedTemplateId) ?? null,
    [selectedTemplateId],
  )

  const activeSubtype = useMemo(
    () => activeTemplate?.subtypes.find((item) => item.id === selectedSubtypeId) ?? null,
    [activeTemplate, selectedSubtypeId],
  )

  const previewImage = activeSubtype?.image || activeTemplate?.image || null

// CANVAS HELPERS
  const getCtx = () => canvasRef.current?.getContext('2d') ?? null

  const saveSnapshot = useCallback(() => {
    const canvas = canvasRef.current
    const ctx = getCtx()
    if (!canvas || !ctx) return
    const snap = ctx.getImageData(0, 0, canvas.width, canvas.height)
    setHistory(prev => {
      const next = prev.slice(0, historyIndex + 1)
      next.push(snap)
      return next
    })
    setHistoryIndex(prev => prev + 1)
  }, [historyIndex])

  const isCanvasBlank = useCallback(() => {
    const canvas = canvasRef.current
    const ctx = getCtx()
    if (!canvas || !ctx) return true
    const data = ctx.getImageData(0, 0, canvas.width, canvas.height).data
    for (let i = 3; i < data.length; i += 4) {
      if (data[i] > 0) return false
    }
    return true
  }, [])

  useEffect(() => {
    const canvas = canvasRef.current
    if (!canvas) return
    const parent = canvas.parentElement!
    const rect = parent.getBoundingClientRect()
    canvas.width = rect.width
    canvas.height = Math.max(400, rect.height)
    // Save blank initial snapshot
    const ctx = canvas.getContext('2d')!
    const snap = ctx.getImageData(0, 0, canvas.width, canvas.height)
    setHistory([snap])
    setHistoryIndex(0)
  }, [])

  const getPos = (e: React.MouseEvent | React.TouchEvent): Point | null => {
    const canvas = canvasRef.current
    if (!canvas) return null
    const rect = canvas.getBoundingClientRect()
    const scaleX = canvas.width / rect.width
    const scaleY = canvas.height / rect.height

    if ('touches' in e) {
      const touch = e.touches[0]
      return {
        x: (touch.clientX - rect.left) * scaleX,
        y: (touch.clientY - rect.top) * scaleY,
      }
    }
    return {
      x: (e.clientX - rect.left) * scaleX,
      y: (e.clientY - rect.top) * scaleY,
    }
  }

  const startDraw = (e: React.MouseEvent | React.TouchEvent) => {
    e.preventDefault()
    const pos = getPos(e)
    if (!pos) return
    const ctx = getCtx()
    if (!ctx) return

    setIsDrawing(true)
    lastPoint.current = pos
    setCanvasError(false)

    ctx.beginPath()
    ctx.arc(pos.x, pos.y, (tool === 'eraser' ? brushSize * 2 : brushSize) / 2, 0, Math.PI * 2)
    ctx.fillStyle = tool === 'eraser' ? 'rgba(0,0,0,1)' : drawColor
    if (tool === 'eraser') {
      ctx.globalCompositeOperation = 'destination-out'
    } else {
      ctx.globalCompositeOperation = 'source-over'
    }
    ctx.fill()
  }

  const draw = (e: React.MouseEvent | React.TouchEvent) => {
    e.preventDefault()
    if (!isDrawing) return
    const pos = getPos(e)
    if (!pos || !lastPoint.current) return
    const ctx = getCtx()
    if (!ctx) return

    const actualSize = tool === 'eraser' ? brushSize * 2 : brushSize

    ctx.globalCompositeOperation = tool === 'eraser' ? 'destination-out' : 'source-over'
    ctx.strokeStyle = tool === 'eraser' ? 'rgba(0,0,0,1)' : drawColor
    ctx.lineWidth = actualSize
    ctx.lineCap = 'round'
    ctx.lineJoin = 'round'

    ctx.beginPath()
    ctx.moveTo(lastPoint.current.x, lastPoint.current.y)
    ctx.lineTo(pos.x, pos.y)
    ctx.stroke()

    lastPoint.current = pos
  }

  const stopDraw = () => {
    if (!isDrawing) return
    setIsDrawing(false)
    lastPoint.current = null
    ctx_reset()
    saveSnapshot()
  }

  const ctx_reset = () => {
    const ctx = getCtx()
    if (ctx) ctx.globalCompositeOperation = 'source-over'
  }

// UNDO / REDO
  const undo = useCallback(() => {
    if (historyIndex <= 0) return
    const prev = history[historyIndex - 1]
    const ctx = getCtx()
    if (!ctx || !prev) return
    ctx.putImageData(prev, 0, 0)
    setHistoryIndex(i => i - 1)
  }, [history, historyIndex])

  const redo = useCallback(() => {
    if (historyIndex >= history.length - 1) return
    const next = history[historyIndex + 1]
    const ctx = getCtx()
    if (!ctx || !next) return
    ctx.putImageData(next, 0, 0)
    setHistoryIndex(i => i + 1)
  }, [history, historyIndex])

  const clear = useCallback(() => {
    const canvas = canvasRef.current
    const ctx = getCtx()
    if (!canvas || !ctx) return
    ctx.clearRect(0, 0, canvas.width, canvas.height)
    saveSnapshot()
  }, [saveSnapshot])

  useEffect(() => {
    const handler = (e: KeyboardEvent) => {
      const mod = e.ctrlKey || e.metaKey
      if (mod && e.key === 'z' && !e.shiftKey) { e.preventDefault(); undo() }
      if (mod && (e.key === 'y' || (e.key === 'z' && e.shiftKey))) { e.preventDefault(); redo() }
    }
    window.addEventListener('keydown', handler)
    return () => window.removeEventListener('keydown', handler)
  }, [undo, redo])

// PASTE IMAGES
  useEffect(() => {
    const handler = async (e: ClipboardEvent) => {
      const items = e.clipboardData?.items
      if (!items) return
      for (const item of Array.from(items)) {
        if (item.type.startsWith('image/')) {
          const blob = item.getAsFile()
          if (!blob) continue
          const url = URL.createObjectURL(blob)
          const img = new Image()
          img.onload = () => {
            const canvas = canvasRef.current
            const ctx = getCtx()
            if (!canvas || !ctx) return
            // Center pasted image, scale to fit if needed
            const maxW = canvas.width * 0.7
            const maxH = canvas.height * 0.7
            const scale = Math.min(1, maxW / img.width, maxH / img.height)
            const w = img.width * scale
            const h = img.height * scale
            const x = (canvas.width - w) / 2
            const y = (canvas.height - h) / 2
            ctx.globalCompositeOperation = 'source-over'
            ctx.drawImage(img, x, y, w, h)
            URL.revokeObjectURL(url)
            saveSnapshot()
            setCanvasError(false)
          }
          img.src = url
          break
        }
      }
    }
    window.addEventListener('paste', handler)
    return () => window.removeEventListener('paste', handler)
  }, [saveSnapshot])

// SUBMIT
  const handleSubmit = async () => {
    // Validate: sketch must not be blank
    if (isCanvasBlank()) {
      setCanvasError(true)
      setToast('Please draw something before submitting.')
      return
    }

    // Validate: template must be selected
    if (!selectedTemplateId) {
      setToast('Please select a clothing template.')
      return
    }

    const canvas = canvasRef.current
    if (!canvas) return

    // Convert canvas to base64
    const image_base64 = canvas.toDataURL('image/png').split(',')[1]
    const garment_type = activeTemplate!.name
    const garment_subtype = activeSubtype?.name ?? undefined

    setIsSubmitting(true)
    try {
      const res = await fetch('/api/run-pipeline/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          image_base64,
          garment_type,
          garment_subtype: garment_subtype ?? null,
          gender: gender || null,
          size: size || null,
        }),
      })

      if (!res.ok) {
        const err = await res.json()
        throw new Error(err?.error || 'Server error')
      }

      const result = await res.json()
      // Navigate to result page, pass result via location state
      navigate('/result', { state: { result } })
    } catch (err: any) {
      setToast(err.message || 'Something went wrong. Please try again.')
    } finally {
      setIsSubmitting(false)
    }
  }

// RENDER
  return (
    <main className="page">
      <style>{`
        @keyframes slideUp {
          from { transform: translateX(-50%) translateY(20px); opacity: 0; }
          to   { transform: translateX(-50%) translateY(0);    opacity: 1; }
        }
        .toolbar-btn {
          border: 1px solid var(--line);
          border-radius: 8px;
          background: #f7f7f7;
          padding: 7px 11px;
          cursor: pointer;
          font: inherit;
          font-size: 13px;
          transition: background 0.15s;
          display: inline-flex;
          align-items: center;
          gap: 5px;
        }
        .toolbar-btn:hover { background: #e8eef2; }
        .toolbar-btn.active { background: #ddeaf6; border-color: #2f6fed; color: #1a4abf; font-weight: 600; }
        .toolbar-btn:disabled { opacity: 0.45; cursor: not-allowed; }
        .brush-dot {
          width: var(--sz);
          height: var(--sz);
          border-radius: 50%;
          background: currentColor;
          display: inline-block;
        }
      `}</style>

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

        {/* ── Canvas Panel ── */}
        <section className="canvas-panel" aria-label="Drawing area">

          {/* Toolbar */}
          <div className="toolbar" style={{ flexWrap: 'wrap', alignItems: 'center', gap: '8px' }}>
            {/* Pen / Eraser */}
            <Tooltip label="Pen (draw)">
              <button
                type="button"
                className={`toolbar-btn${tool === 'pen' ? ' active' : ''}`}
                onClick={() => setTool('pen')}
              >✏️ Pen</button>
            </Tooltip>

            <Tooltip label="Eraser">
              <button
                type="button"
                className={`toolbar-btn${tool === 'eraser' ? ' active' : ''}`}
                onClick={() => setTool('eraser')}
              >🧽 Eraser</button>
            </Tooltip>

            {/* Brush sizes */}
            <div style={{ display: 'flex', gap: '5px', alignItems: 'center' }}>
              {BRUSH_SIZES.map(s => (
                <Tooltip key={s} label={`Size ${s}px`}>
                  <button
                    type="button"
                    className={`toolbar-btn${brushSize === s ? ' active' : ''}`}
                    style={{ padding: '6px 8px' }}
                    onClick={() => setBrushSize(s)}
                    aria-label={`Brush size ${s}`}
                  >
                    <span
                      className="brush-dot"
                      style={{ '--sz': `${Math.min(s, 20)}px` } as React.CSSProperties}
                    />
                  </button>
                </Tooltip>
              ))}
            </div>

            {/* Color picker */}
            <ColorPicker color={drawColor} onChange={setDrawColor} />

            <div style={{ marginLeft: 'auto', display: 'flex', gap: '6px' }}>
              <Tooltip label="Undo (Ctrl+Z)">
                <button
                  type="button"
                  className="toolbar-btn"
                  onClick={undo}
                  disabled={historyIndex <= 0}
                  aria-label="Undo"
                >↩ Undo</button>
              </Tooltip>

              <Tooltip label="Redo (Ctrl+Y)">
                <button
                  type="button"
                  className="toolbar-btn"
                  onClick={redo}
                  disabled={historyIndex >= history.length - 1}
                  aria-label="Redo"
                >↪ Redo</button>
              </Tooltip>

              <Tooltip label="Clear all">
                <button
                  type="button"
                  className="toolbar-btn"
                  onClick={clear}
                  aria-label="Clear canvas"
                >🗑 Clear</button>
              </Tooltip>
            </div>
          </div>

          {/* Canvas */}
          <div
            style={{
              position: 'relative',
              width: '100%',
              minHeight: '400px',
              borderRadius: '12px',
              border: canvasError ? '2px solid #e42727' : '1px dashed #b7c4cd',
              background: '#fcfcfc',
              overflow: 'hidden',
              transition: 'border-color 0.2s',
              cursor: tool === 'eraser' ? 'cell' : 'crosshair',
            }}
          >
            {/* Template ghost image */}
            {previewImage && (
              <img
                src={previewImage}
                alt="Template"
                draggable={false}
                style={{
                  position: 'absolute',
                  top: '50%',
                  left: '50%',
                  transform: 'translate(-50%, -50%)',
                  maxWidth: '320px',
                  maxHeight: '340px',
                  objectFit: 'contain',
                  opacity: 0.18,
                  pointerEvents: 'none',
                  userSelect: 'none',
                }}
              />
            )}

            {!previewImage && (
              <p style={{
                position: 'absolute',
                top: '50%',
                left: '50%',
                transform: 'translate(-50%, -50%)',
                margin: 0,
                color: '#aab5bc',
                pointerEvents: 'none',
                fontSize: '14px',
                textAlign: 'center',
                lineHeight: 1.6,
              }}>
                Select a template, then draw your design.<br />
                <small>Tip: you can paste images with Ctrl+V</small>
              </p>
            )}

            <canvas
              ref={canvasRef}
              style={{ display: 'block', width: '100%', height: '100%', touchAction: 'none' }}
              onMouseDown={startDraw}
              onMouseMove={draw}
              onMouseUp={stopDraw}
              onMouseLeave={stopDraw}
              onTouchStart={startDraw}
              onTouchMove={draw}
              onTouchEnd={stopDraw}
            />
          </div>

          {canvasError && (
            <p style={{ color: '#e42727', fontSize: '13px', margin: '6px 0 0', fontWeight: 500 }}>
              ⚠️ Please draw something on the canvas before submitting.
            </p>
          )}
        </section>
      </div>

      {/* ── Filters ── */}
      <section className="filters" aria-label="Filters">
        <div className="filter-group">
          <span>Gender</span>
          {['male', 'female', 'unisex'].map(g => (
            <label key={g}>
              <input
                type="radio"
                name="gender"
                value={g}
                checked={gender === g}
                onChange={() => setGender(g)}
              />
              {g.charAt(0).toUpperCase() + g.slice(1)}
            </label>
          ))}
        </div>

        <div className="filter-group">
          <span>Size <small style={{ color: '#aaa' }}>(optional)</small></span>
          {['XS', 'S', 'M', 'L', 'XL'].map(s => (
            <label key={s}>
              <input
                type="radio"
                name="size"
                value={s}
                checked={size === s}
                onChange={() => setSize(s)}
              />
              {s}
            </label>
          ))}
          <label>
            <input
              type="radio"
              name="size"
              value=""
              checked={size === ''}
              onChange={() => setSize('')}
            />
            Any
          </label>
        </div>
      </section>

      {/* ── Page actions ── */}
      <div className="page-actions">
        <Link to="/" className="button button-secondary">
          Home
        </Link>
        <button
          type="button"
          className="button button-primary"
          onClick={handleSubmit}
          disabled={isSubmitting}
          style={{ opacity: isSubmitting ? 0.7 : 1, cursor: isSubmitting ? 'wait' : 'pointer' }}
        >
          {isSubmitting ? 'Submitting…' : 'Submit →'}
        </button>
      </div>

      {/* Toast */}
      {toast && <Toast message={toast} onClose={() => setToast(null)} />}
    </main>
  )
}

export default EditPage