import { Route, Routes } from 'react-router-dom'
import EditPage from './pages/EditPage'
import ResultPage from './pages/ResultPage'

function App() {
  return (
    <div className="app-shell">
      <header className="topbar">
        <h1>Draw Your Fit</h1>
      </header>

      <Routes>
        <Route path="/" element={<EditPage />} />
        <Route path="/edit" element={<EditPage />} />
        <Route path="/result" element={<ResultPage />} />
      </Routes>

      <footer className="footer">KTU 2026</footer>
    </div>
  )
}

export default App
