import React, { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'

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

/** Live, interactive pasted image on the overlay layer */
interface PastedImageObj {
  id: string
  src: string
  /** position & size in canvas-pixel space */
  x: number
  y: number
  w: number
  h: number
  rotation: number   // degrees
  selected: boolean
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
      { id: 'crew-neck-tshirt', name: 'Crew Neck T-Shirt', image: '/templates/tshirt.png', mask: '/masks/crew-neck-t-shirt-mask.png' },
      { id: 'v-neck-tshirt', name: 'V-Neck T-Shirt', image: '/templates/v-neck-tshirt.png', mask: '/masks/v-neck-tshirt-mask.png' },
    ],
  },
  {
    id: 'shirt',
    name: 'Shirt',
    image: '/templates/polo-shirt.png',
    subtypes: [{ id: 'polo-shirt', name: 'Polo Shirt', image: '/templates/polo-shirt.png', mask: '/masks/polo-shirt-mask.png' }],
  },
  {
    id: 'long-sleeve',
    name: 'Long Sleeve',
    image: '/templates/long-sleeve.png',
    subtypes: [
      { id: 'crew-neck-long-sleeve', name: 'Crew Neck Long-sleeve', image: '/templates/long-sleeve.png', mask: '/masks/crew-neck-long-sleeve-mask.png' },
      { id: 'v-neck-long-sleeve', name: 'V-Neck Long-sleeve', image: '/templates/v-neck-long-sleeve.png', mask: '/masks/v-neck-long-sleeve-mask.png' },
      { id: 'zip-jacket', name: 'Zip Jacket', image: '/templates/zip-jacket.jpg', mask: '/masks/zip-jacket-mask.png' },
    ],
  },
  {
    id: 'sweater',
    name: 'Sweater',
    image: '/templates/sweater.jpg',
    subtypes: [{ id: 'crew-neck-sweater', name: 'Crew Neck Sweater', image: '/templates/sweater.jpg', mask: '/masks/crew-neck-sweater-mask.png' }],
  },
  {
    id: 'pants',
    name: 'Pants',
    image: '/templates/pants.jpg',
    subtypes: [
      { id: 'straight-leg-pants', name: 'Straight-Leg Pants', image: '/templates/pants.jpg', mask: '/masks/straight-leg-pants-mask.png' },
      { id: 'wide-leg-pants', name: 'Wide-Leg Pants', image: '/templates/wide-leg-pants.jpg', mask: '/masks/wide-leg-pants-mask.png' },
      { id: 'tapered-pants', name: 'Tapered Pants', image: '/templates/tapered-pants.jpg', mask: '/masks/tapered-leg-pants-mask.png' },
    ],
  },
  {
    id: 'dress',
    name: 'Dress',
    image: '/templates/dress.jpg',
    subtypes: [
      { id: 'short-sleeve-dress', name: 'Short-Sleeve Dress', image: '/templates/dress.jpg', mask: '/masks/short-sleeve-dress-mask.png' },
      { id: 'ruffle-dress', name: 'Ruffle Dress', image: '/templates/ruffle-dress.jpg', mask: '/masks/ruffle-dress-mask.png' },
      { id: 'halter-maxi-dress', name: 'Halter Maxi Dress', image: '/templates/halter-maxi-dress.jpg', mask: '/masks/halter-maxi-dress-mask.png' },
    ],
  },
]

const BRUSH_SIZES = [3, 6, 12]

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
              aria-label="Custom color picker"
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

  const [audience, setAudience] = useState<'Adult' | 'Child'>('Adult')
  const [includeOtherCategories, setIncludeOtherCategories] = useState(false)

  const navigate = useNavigate()
  const canvasRef = useRef<HTMLCanvasElement>(null)
  /**
   * Holds a pre-processed version of the active mask where white pixels have
   * been converted to fully opaque and black pixels to fully transparent.
   * Built once when the subtype changes; null when no mask is active.
   */
  const maskCanvasRef = useRef<HTMLCanvasElement | null>(null)
  // Alpha-converted blob URL of the mask — used as CSS mask-image on the pasted-images overlay
  const [maskAlphaBlobUrl, setMaskAlphaBlobUrl] = useState<string | null>(null)
  const [isDrawing, setIsDrawing] = useState(false)
  const [drawColor, setDrawColor] = useState('#000000')
  const [brushSize, setBrushSize] = useState(BRUSH_SIZES[1])
  const [tool, setTool] = useState<'pen' | 'eraser'>('pen')
  const lastPoint = useRef<Point | null>(null)

  const [history, setHistory] = useState<{ snap: ImageData; pasted: PastedImageObj[] }[]>([])
  const [historyIndex, setHistoryIndex] = useState(-1)
  // Always-current ref so callbacks can read pastedImages without stale closure
  const pastedImagesRef = useRef<PastedImageObj[]>([])

  const [canvasError, setCanvasError] = useState(false)
  const [toast, setToast] = useState<string | null>(null)
  const [isSubmitting, setIsSubmitting] = useState(false)
  // Eraser cursor position (CSS px relative to canvas wrapper) for the custom circle cursor
  const [eraserCursor, setEraserCursor] = useState<{ x: number; y: number } | null>(null)

    // Pasted images live as interactive overlay objects until submit
  const [pastedImages, setPastedImages] = useState<PastedImageObj[]>([])
  useEffect(() => { pastedImagesRef.current = pastedImages }, [pastedImages])
  const overlayRef = useRef<HTMLDivElement>(null)

  // Drag/resize/rotate interaction state
  const interactRef = useRef<{
    mode: 'drag' | 'resize' | 'rotate'
    id: string
    startX: number
    startY: number
    origX: number
    origY: number
    origW: number
    origH: number
    origR: number
    cx: number   // centre of image in client px at gesture start
    cy: number
  } | null>(null)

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

  // Clear canvas whenever the selected garment changes (template OR subtype)
  useEffect(() => {
    const canvas = canvasRef.current
    const ctx = canvas?.getContext('2d')
    if (!canvas || !ctx) return
    ctx.clearRect(0, 0, canvas.width, canvas.height)
    setPastedImages([])
    const snap = ctx.getImageData(0, 0, canvas.width, canvas.height)
    setHistory([{ snap, pasted: [] }])
    setHistoryIndex(0)
  }, [previewImage])

  const saveSnapshot = useCallback((pastedOverride?: PastedImageObj[]) => {
    const canvas = canvasRef.current
    const ctx = getCtx()
    if (!canvas || !ctx) return
    const snap = ctx.getImageData(0, 0, canvas.width, canvas.height)
    const pasted = pastedOverride ?? pastedImagesRef.current
    setHistory(prev => {
      const next = prev.slice(0, historyIndex + 1)
      next.push({ snap, pasted })
      return next
    })
    setHistoryIndex(prev => prev + 1)
  }, [historyIndex])

  const isCanvasBlank = useCallback(() => {
    const canvas = canvasRef.current
    const ctx = getCtx()
    if (!canvas || !ctx) return true
    // If there are pasted images, canvas is definitely not blank
    if (pastedImages.length > 0) return false
    const data = ctx.getImageData(0, 0, canvas.width, canvas.height).data
    for (let i = 3; i < data.length; i += 4) {
      if (data[i] > 0) return false
    }
    return true
  }, [pastedImages])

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
    setHistory([{ snap, pasted: [] }])
    setHistoryIndex(0)
  }, [])

  // ─── Mask ────────────────────────────────────────────────────────────────────

  /**
   * Load the mask image, convert its brightness to alpha (white→opaque,
   * black→transparent), and store the result as an offscreen canvas.
   * This conversion happens once per subtype change, not on every stroke.
   */
  useEffect(() => {
    const maskPath = activeSubtype?.mask ?? null
    if (!maskPath) {
      maskCanvasRef.current = null
      setMaskAlphaBlobUrl(prev => { if (prev) URL.revokeObjectURL(prev); return null })
      return
    }
    const img = new Image()
    img.onload = () => {
      const mc = document.createElement('canvas')
      mc.width  = img.naturalWidth
      mc.height = img.naturalHeight
      const mCtx = mc.getContext('2d')!

      // Draw the B&W image
      mCtx.drawImage(img, 0, 0)

      // Convert brightness → alpha in-place.
      // For each pixel: alpha = average of R, G, B (white=255→opaque, black=0→transparent)
      const id = mCtx.getImageData(0, 0, mc.width, mc.height)
      const d  = id.data
      for (let i = 0; i < d.length; i += 4) {
        const brightness = (d[i] + d[i + 1] + d[i + 2]) / 3
        d[i]     = 255  // R — set to white so destination-in yields clean whites
        d[i + 1] = 255  // G
        d[i + 2] = 255  // B
        d[i + 3] = brightness  // A — the actual clip value
      }
      mCtx.putImageData(id, 0, 0)

      maskCanvasRef.current = mc

      // Also produce a blob URL from the alpha-converted canvas so it can be
      // used as a CSS mask-image on the pasted-images overlay div.
      // Using a blob URL means the browser never treats it as cross-origin.
      mc.toBlob(blob => {
        if (!blob) return
        setMaskAlphaBlobUrl(prev => {
          if (prev) URL.revokeObjectURL(prev)
          return URL.createObjectURL(blob)
        })
      }, 'image/png')
    }
    img.src = maskPath
  }, [activeSubtype])

  /**
   * Clip the drawing canvas to the mask shape.
   * Uses destination-in on an offscreen composite so only pixels inside the
   * white mask region survive. Called after every stroke/undo/redo/clear/paste.
   */
  const applyMask = useCallback(() => {
    const mc     = maskCanvasRef.current
    const canvas = canvasRef.current
    const ctx    = canvas?.getContext('2d')
    if (!canvas || !ctx || !mc) return

    // Compute the same "object-fit: contain, centered" rect used by the ghost
    // template image (maxWidth: 320px, maxHeight: 340px), translated into
    // canvas pixel space via the CSS→pixel scale ratio.
    const rect   = canvas.getBoundingClientRect()
    const scaleX = canvas.width  / (rect.width  || canvas.width)
    const scaleY = canvas.height / (rect.height || canvas.height)
    const maxWpx = 320 * scaleX
    const maxHpx = 340 * scaleY
    const aspect = mc.width / mc.height
    let drawW = maxWpx
    let drawH = drawW / aspect
    if (drawH > maxHpx) { drawH = maxHpx; drawW = drawH * aspect }
    const drawX = (canvas.width  - drawW) / 2
    const drawY = (canvas.height - drawH) / 2

    const tmp   = document.createElement('canvas')
    tmp.width   = canvas.width
    tmp.height  = canvas.height
    const tCtx  = tmp.getContext('2d')!

    // 1. Copy current drawing
    tCtx.drawImage(canvas, 0, 0)

    // 2. Clip to mask alpha at the correct position and size
    tCtx.globalCompositeOperation = 'destination-in'
    tCtx.drawImage(mc, drawX, drawY, drawW, drawH)
    tCtx.globalCompositeOperation = 'source-over'

    // 3. Write result back
    ctx.clearRect(0, 0, canvas.width, canvas.height)
    ctx.drawImage(tmp, 0, 0)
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
    if (!selectedTemplateId) {
      setToast('Please select a template first.')
      return
    }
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
    applyMask()
    saveSnapshot()
  }

  const ctx_reset = () => {
    const ctx = getCtx()
    if (ctx) ctx.globalCompositeOperation = 'source-over'
  }

// UNDO / REDO
  const undo = useCallback(() => {
    if (historyIndex <= 0) return
    const entry = history[historyIndex - 1]
    const ctx = getCtx()
    if (!ctx || !entry) return
    ctx.putImageData(entry.snap, 0, 0)
    applyMask()
    setPastedImages(entry.pasted)
    setHistoryIndex(i => i - 1)
  }, [history, historyIndex, applyMask])

  const redo = useCallback(() => {
    if (historyIndex >= history.length - 1) return
    const entry = history[historyIndex + 1]
    const ctx = getCtx()
    if (!ctx || !entry) return
    ctx.putImageData(entry.snap, 0, 0)
    applyMask()
    setPastedImages(entry.pasted)
    setHistoryIndex(i => i + 1)
  }, [history, historyIndex, applyMask])

  const clear = useCallback(() => {
    const canvas = canvasRef.current
    const ctx = getCtx()
    if (!canvas || !ctx) return
    ctx.clearRect(0, 0, canvas.width, canvas.height)
    setPastedImages([])
    applyMask()
    saveSnapshot([])
  }, [saveSnapshot, applyMask])

  const saveSnapshotRef = useRef<(p?: PastedImageObj[]) => void>(() => {})
  useEffect(() => { saveSnapshotRef.current = saveSnapshot }, [saveSnapshot])

  useEffect(() => {
    const handler = (e: KeyboardEvent) => {
      const mod = e.ctrlKey || e.metaKey
      if (mod && e.key === 'z' && !e.shiftKey) { e.preventDefault(); undo() }
      if (mod && (e.key === 'y' || (e.key === 'z' && e.shiftKey))) { e.preventDefault(); redo() }
      if (e.key === 'Delete' || e.key === 'Backspace') {
        const current = pastedImagesRef.current
        if (!current.some(p => p.selected)) return
        e.preventDefault()
        const next = current.filter(p => !p.selected)
        setPastedImages(next)
        setTimeout(() => saveSnapshotRef.current(next), 0)
      }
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
            if (!canvas) return
            // Compute the template region in canvas-pixel space (mirrors applyMask logic)
            const rect   = canvas.getBoundingClientRect()
            const scaleX = canvas.width  / (rect.width  || canvas.width)
            const scaleY = canvas.height / (rect.height || canvas.height)
            const mc = maskCanvasRef.current
            const aspect = mc ? mc.width / mc.height : 320 / 340
            const maxWpx = 320 * scaleX
            const maxHpx = 340 * scaleY
            let tW = maxWpx; let tH = tW / aspect
            if (tH > maxHpx) { tH = maxHpx; tW = tH * aspect }
            const tX = (canvas.width  - tW) / 2
            const tY = (canvas.height - tH) / 2
            // Fit pasted image to 70% of the template area
            const maxW = tW * 0.7
            const maxH = tH * 0.7
            const scale = Math.min(1, maxW / img.width, maxH / img.height)
            const w = img.width * scale
            const h = img.height * scale
            const x = tX + (tW - w) / 2
            const y = tY + (tH - h) / 2
            // Convert blob URL → dataURL so we can draw it to canvas later
            const tmpCanvas = document.createElement('canvas')
            tmpCanvas.width = img.width
            tmpCanvas.height = img.height
            tmpCanvas.getContext('2d')!.drawImage(img, 0, 0)
            const src = tmpCanvas.toDataURL('image/png')
            URL.revokeObjectURL(url)
            const newPasted = [
              ...pastedImagesRef.current.map(p => ({ ...p, selected: false })),
              { id: crypto.randomUUID(), src, x, y, w, h, rotation: 0, selected: true },
            ]
            setPastedImages(newPasted)
            setCanvasError(false)
            setTimeout(() => saveSnapshotRef.current(newPasted), 0)
          }
          img.src = url
          break
        }
      }
    }
    window.addEventListener('paste', handler)
    return () => window.removeEventListener('paste', handler)
  }, [])

  /** Flatten all pasted images onto the canvas (called before submit) */
  const compositeImages = useCallback((): Promise<void> => {
    return new Promise(resolve => {
      const canvas = canvasRef.current
      const ctx = getCtx()
      if (!canvas || !ctx || pastedImages.length === 0) { resolve(); return }
      let loaded = 0
      if (pastedImages.length === 0) { resolve(); return }
      const imgs: HTMLImageElement[] = pastedImages.map(pi => {
        const img = new Image()
        img.onload = () => {
          loaded++
          if (loaded === pastedImages.length) {
            // Draw each image in order
            pastedImages.forEach((pi, i) => {
              ctx.save()
              const cx = pi.x + pi.w / 2
              const cy = pi.y + pi.h / 2
              ctx.translate(cx, cy)
              ctx.rotate((pi.rotation * Math.PI) / 180)
              ctx.drawImage(imgs[i], -pi.w / 2, -pi.h / 2, pi.w, pi.h)
              ctx.restore()
            })
            setPastedImages([])
            applyMask()
            resolve()
          }
        }
        img.src = pi.src
        return img
      })
    })
  }, [pastedImages, applyMask])

  // Pointer handlers for drag / resize / rotate on overlay images
  const startInteract = useCallback((
    e: React.PointerEvent,
    id: string,
    mode: 'drag' | 'resize' | 'rotate',
  ) => {
    e.stopPropagation()
    e.currentTarget.setPointerCapture(e.pointerId)
    const pi = pastedImages.find(p => p.id === id)
    if (!pi) return
    setPastedImages(prev => prev.map(p => ({ ...p, selected: p.id === id })))
    const canvas = canvasRef.current!
    const rect = canvas.getBoundingClientRect()
    const scaleX = canvas.width / rect.width
    const scaleY = canvas.height / rect.height
    // centre of image in client space
    const cx = rect.left + (pi.x + pi.w / 2) / scaleX
    const cy = rect.top  + (pi.y + pi.h / 2) / scaleY
    interactRef.current = {
      mode, id,
      startX: e.clientX, startY: e.clientY,
      origX: pi.x, origY: pi.y, origW: pi.w, origH: pi.h, origR: pi.rotation,
      cx, cy,
    }
  }, [pastedImages])

  const onPointerMove = useCallback((e: React.PointerEvent) => {
    const st = interactRef.current
    if (!st) return
    const canvas = canvasRef.current!
    const rect = canvas.getBoundingClientRect()
    const scaleX = canvas.width / rect.width
    const scaleY = canvas.height / rect.height
    const dx = (e.clientX - st.startX) * scaleX
    const dy = (e.clientY - st.startY) * scaleY

    setPastedImages(prev => prev.map(p => {
      if (p.id !== st.id) return p
      if (st.mode === 'drag') {
        return { ...p, x: st.origX + dx, y: st.origY + dy }
      }
      if (st.mode === 'resize') {
        const newW = Math.max(20, st.origW + dx)
        const newH = Math.max(20, st.origH + dy)
        return { ...p, w: newW, h: newH }
      }
      if (st.mode === 'rotate') {
        // angle from centre to current pointer vs. centre to start pointer
        const startAngle = Math.atan2(st.startY - st.cy, st.startX - st.cx)
        const currAngle  = Math.atan2(e.clientY  - st.cy, e.clientX  - st.cx)
        const delta = ((currAngle - startAngle) * 180) / Math.PI
        return { ...p, rotation: st.origR + delta }
      }
      return p
    }))
  }, [])

  const onPointerUp = useCallback(() => {
    if (interactRef.current) {
      saveSnapshotRef.current()
    }
    interactRef.current = null
  }, [])

  // Click on canvas background → deselect all images
  const deselectAll = useCallback(() => {
    setPastedImages(prev => prev.map(p => ({ ...p, selected: false })))
  }, [])

// SUBMIT
  const handleSubmit = async () => {
    // Validate: sketch must not be blank
    if (isCanvasBlank()) {
      setCanvasError(true)
      return
    }

    // Validate: template must be selected
    if (!selectedTemplateId) {
      setToast('Please select a clothing template.')
      return
    }

    const canvas = canvasRef.current
    if (!canvas) return

    try {
      console.log('1. Starting submit...')
      setIsSubmitting(true)

      console.log('2. Flattening pasted images...')
      await compositeImages()

      console.log('3. Converting canvas to blob...')

      const blob: Blob = await new Promise(
        (resolve, reject) => {
          canvas.toBlob((b) => {
            if (b) resolve(b)
            else reject(
              new Error(
                'Failed to convert canvas to blob',
              ),
            )
          }, 'image/png')
        },
      )

      console.log('4. Blob created')

      const file = new File(
        [blob],
        'sketch.png',
        {
          type: 'image/png',
        },
      )

      console.log('5. File created:', file)

      const formData = new FormData()

      formData.append('image', file)

      formData.append(
        'clothing_type',
        activeTemplate?.name || 'T-Shirt',
      )

      formData.append('audience', audience)

      formData.append(
        'include_other_categories',
        includeOtherCategories ? 'true' : 'false',
      )

      console.log(
        '6. Sending request to backend...',
      )

      const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

      const res = await fetch(
        `${API_BASE_URL}/api/submit/`,
        {
          method: 'POST',
          body: formData,
        },
      )

      console.log(
        '7. Backend response received',
      )

      const result = await res.json()

      console.log('8. Parsed result:', result)

      if (!res.ok) {
        throw new Error(
          result?.error ||
            `Server error (${res.status})`,
        )
      }

      const rect   = canvas.getBoundingClientRect()
      const scaleX = canvas.width  / (rect.width  || canvas.width)
      const scaleY = canvas.height / (rect.height || canvas.height)
      const mc = maskCanvasRef.current
      const aspect = mc ? mc.width / mc.height : 320 / 340
      const maxWpx = 320 * scaleX
      const maxHpx = 340 * scaleY
      let drawW = maxWpx; let drawH = drawW / aspect
      if (drawH > maxHpx) { drawH = maxHpx; drawW = drawH * aspect }
      const drawX = (canvas.width  - drawW) / 2
      const drawY = (canvas.height - drawH) / 2

      // Crop to just the template region for the preview
      const cropCanvas = document.createElement('canvas')
      cropCanvas.width  = Math.round(drawW)
      cropCanvas.height = Math.round(drawH)
      cropCanvas.getContext('2d')!.drawImage(
        canvas,
        drawX, drawY, drawW, drawH,   // source: template region
        0, 0, cropCanvas.width, cropCanvas.height  // dest: full crop canvas
      )
      const finalSketch = cropCanvas.toDataURL('image/png')

      navigate('/result', {
        state: {
          result,
          finalSketch,
          subtypeId: selectedSubtypeId,
        },
      })
    } catch (err) {
      console.error('SUBMIT ERROR:', err)

      if (err instanceof Error) {
        setToast(err.message)
      } else {
        setToast('Unexpected submit error')
      }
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
                    // AC3: auto-select first subtype by default
                    setSelectedSubtypeId(item.subtypes[0]?.id ?? null)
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
                        border: isSelected ? '2px solid #e42727' : undefined,
                        backgroundColor: isSelected ? '#ffffff' : undefined,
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

            {/* Brush sizes — dots for pen, slider for eraser (AC4) */}
            {tool === 'eraser' ? (
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                <span style={{ fontSize: '12px', color: '#555', whiteSpace: 'nowrap' }}>Size</span>
                <input
                  type="range"
                  min={3}
                  max={60}
                  value={brushSize}
                  onChange={e => setBrushSize(Number(e.target.value))}
                  aria-label="Eraser size"
                  style={{ width: '90px', accentColor: '#2f6fed', cursor: 'pointer' }}
                />
              </div>
            ) : (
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
            )}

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
              overflow: 'visible',
              transition: 'border-color 0.2s',
              cursor: tool === 'eraser' ? 'none' : 'crosshair',
            }}
            onPointerMove={e => {
              onPointerMove(e)
              if (tool === 'eraser') {
                const wrapper = e.currentTarget.getBoundingClientRect()
                setEraserCursor({ x: e.clientX - wrapper.left, y: e.clientY - wrapper.top })
              }
            }}
            onPointerLeave={() => setEraserCursor(null)}
            onPointerUp={onPointerUp}
          >
            {/* Custom eraser cursor circle — scaled to match actual eraser size */}
            {tool === 'eraser' && eraserCursor && (() => {
              const canvas = canvasRef.current
              const scaleX = canvas ? canvas.getBoundingClientRect().width / canvas.width : 1
              // eraser actual radius in CSS px: brushSize * 2 (canvas px) * scaleX / 2
              const radiusCss = brushSize * scaleX
              const diameter = radiusCss * 2
              return (
                <div
                  style={{
                    position: 'absolute',
                    left: eraserCursor.x - radiusCss,
                    top: eraserCursor.y - radiusCss,
                    width: diameter,
                    height: diameter,
                    borderRadius: '50%',
                    border: '1.5px solid rgba(0,0,0,0.55)',
                    background: 'rgba(255,255,255,0.25)',
                    pointerEvents: 'none',
                    zIndex: 10,
                    boxSizing: 'border-box',
                  }}
                />
              )
            })()}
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
              role="img"
              aria-label="Design canvas"
              style={{ display: 'block', width: '100%', height: '100%', touchAction: 'none',
                cursor: !selectedTemplateId ? 'not-allowed' : tool === 'eraser' ? 'none' : 'crosshair' }}
              onMouseDown={e => { deselectAll(); startDraw(e) }}
              onMouseMove={draw}
              onMouseUp={stopDraw}
              onMouseLeave={stopDraw}
              onMouseEnter={e => {
                // Resume as a brand-new stroke if the mouse button is still held —
                // lastPoint is set to the entry position so there's no line connecting
                // the exit point to the entry point.
                if (e.buttons === 1 && selectedTemplateId) {
                  const pos = getPos(e)
                  if (pos) { setIsDrawing(true); lastPoint.current = pos }
                }
              }}
              onTouchStart={startDraw}
              onTouchMove={draw}
              onTouchEnd={stopDraw}
            />

            {/* ── Pasted-image overlay (two-layer approach for AC1 & AC2) ──────────
                Layer 1 (masked): image pixels clipped to the garment outline.
                Layer 2 (unmasked): selection border + handles rendered above the
                mask so they are always fully visible, even at the garment edge. */}

            {pastedImages.map(pi => {
              const canvas = canvasRef.current
              if (!canvas) return null
              const rect = canvas.getBoundingClientRect()
              const scaleX = rect.width  / canvas.width
              const scaleY = rect.height / canvas.height
              // Compute template origin in CSS px (mirrors ghost image centering)
              const mc = maskCanvasRef.current
              const aspect = mc ? mc.width / mc.height : 320 / 340
              const boxW = Math.min(320, rect.width)
              const boxH = Math.min(340, rect.height)
              let tW = boxW; let tH = tW / aspect
              if (tH > boxH) { tH = boxH; tW = tH * aspect }
              const tOriginX = (rect.width  / 2) - (tW / 2)
              const tOriginY = (rect.height / 2) - (tH / 2)
              const absX = pi.x * scaleX
              const absY = pi.y * scaleY
              const cssW = pi.w * scaleX
              const cssH = pi.h * scaleY

              // Issue 1 fix: the mask must NOT be on the rotated element, because
              // CSS masks live in the element's local (pre-transform) coordinate
              // space, so they rotate with the element and misalign.
              // Solution: wrap the rotated image in an unrotated positioned shell
              // that carries the mask. The shell covers the full canvas area so
              // the mask coordinates stay stable regardless of image rotation.
              return (
                <React.Fragment key={pi.id}>
                  {/* Layer 1 – static masked shell (full canvas size, no rotation)
                      containing the rotated image positioned within it. */}
                  <div
                    style={{
                      position: 'absolute',
                      inset: 0,             // cover entire canvas wrapper
                      pointerEvents: 'none',
                      zIndex: 1,
                      // Mask applied once here in stable canvas coordinates
                      ...(maskAlphaBlobUrl ? {
                        maskImage: `url(${maskAlphaBlobUrl})`,
                        maskSize: `${tW}px ${tH}px`,
                        maskRepeat: 'no-repeat',
                        maskPosition: `${tOriginX}px ${tOriginY}px`,
                        WebkitMaskImage: `url(${maskAlphaBlobUrl})`,
                        WebkitMaskSize: `${tW}px ${tH}px`,
                        WebkitMaskRepeat: 'no-repeat',
                        WebkitMaskPosition: `${tOriginX}px ${tOriginY}px`,
                      } : {}),
                    }}
                  >
                    {/* Rotated image — positioned & rotated inside the static shell */}
                    <div
                      style={{
                        position: 'absolute',
                        left: absX,
                        top: absY,
                        width: cssW,
                        height: cssH,
                        transform: `rotate(${pi.rotation}deg)`,
                        transformOrigin: 'center center',
                        cursor: 'move',
                        touchAction: 'none',
                        userSelect: 'none',
                        pointerEvents: 'all',
                      }}
                      onPointerDown={e => startInteract(e, pi.id, 'drag')}
                    >
                      <img
                        src={pi.src}
                        draggable={false}
                        style={{ width: '100%', height: '100%', display: 'block', pointerEvents: 'none' }}
                        alt="pasted"
                      />
                    </div>
                  </div>

                  {/* Layer 2 – selection border + handles, no mask, always visible */}
                  {pi.selected && (
                    <div
                      style={{
                        position: 'absolute',
                        left: absX,
                        top: absY,
                        width: cssW,
                        height: cssH,
                        transform: `rotate(${pi.rotation}deg)`,
                        transformOrigin: 'center center',
                        boxSizing: 'border-box',
                        border: '2px solid #2f6fed',
                        borderRadius: '3px',
                        pointerEvents: 'none',
                        zIndex: 2,
                      }}
                    >
                      {/* Resize handle — bottom-right (AC1) */}
                      <div
                        title="Resize"
                        style={{
                          position: 'absolute', bottom: -8, right: -8,
                          width: 16, height: 16, background: '#2f6fed',
                          borderRadius: '50%', cursor: 'se-resize',
                          pointerEvents: 'all',
                          boxShadow: '0 1px 4px rgba(0,0,0,0.3)',
                        }}
                        onPointerDown={e => startInteract(e, pi.id, 'resize')}
                      />
                      {/* Rotate handle — top-centre (AC1) */}
                      <div
                        title="Rotate"
                        style={{
                          position: 'absolute', top: -26, left: '50%',
                          transform: 'translateX(-50%)',
                          width: 18, height: 18, background: '#ff8c00',
                          borderRadius: '50%', cursor: 'grab',
                          display: 'flex', alignItems: 'center', justifyContent: 'center',
                          fontSize: 10, color: '#fff',
                          pointerEvents: 'all',
                          boxShadow: '0 1px 4px rgba(0,0,0,0.3)',
                        }}
                        onPointerDown={e => startInteract(e, pi.id, 'rotate')}
                      >↻</div>
                      {/* Delete button — top-right (AC1) */}
                      <div
                        title="Delete"
                        style={{
                          position: 'absolute', top: -10, right: -10,
                          width: 20, height: 20, background: '#e42727',
                          borderRadius: '50%', cursor: 'pointer',
                          display: 'flex', alignItems: 'center', justifyContent: 'center',
                          fontSize: 12, color: '#fff', fontWeight: 700, lineHeight: 1,
                          pointerEvents: 'all',
                          boxShadow: '0 1px 4px rgba(0,0,0,0.3)',
                        }}
                        onPointerDown={e => {
                          e.stopPropagation()
                          const next = pastedImagesRef.current.filter(p => p.id !== pi.id)
                          setPastedImages(next)
                          setTimeout(() => saveSnapshotRef.current(next), 0)
                        }}
                      >×</div>
                    </div>
                  )}
                </React.Fragment>
              )
            })}
          </div>

          {canvasError && (
            <p style={{ color: '#e42727', fontSize: '13px', margin: '6px 0 0', fontWeight: 500 }}>
              ⚠️ Please draw something on the canvas before submitting.
            </p>
          )}
        </section>
      </div>

      {/* ── Filters ── */}
      <section
        className="filters"
        aria-label="Filters"
      >
        <div className="filter-group">
          <span>Category</span>

          {['Adult', 'Child'].map(
            (type) => (
              <label key={type}>
                <input
                  type="radio"
                  name="audience"
                  value={type}
                  checked={
                    audience === type
                  }
                  onChange={() =>
                    setAudience(
                      type as
                        | 'Adult'
                        | 'Child',
                    )
                  }
                />

                {type}
              </label>
            ),
          )}
        </div>
        <div className="filter-group">
          <span>Additional Categories</span>

          <label>
            <input
              type="checkbox"
              checked={includeOtherCategories}
              onChange={(e) =>
                setIncludeOtherCategories(
                  e.target.checked,
                )
              }
            />

            Include:
            Other / Not Sure / Skip /
            Skirt / Hat / Shoes / Body
          </label>
        </div>
      </section>

      {/* ── Page actions ── */}
      <div className="page-actions page-actions-right">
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