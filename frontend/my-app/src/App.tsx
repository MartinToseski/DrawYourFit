import { Link, Route, Routes } from 'react-router-dom'
import EditPage from './pages/EditPage'
import HomePage from './pages/HomePage'
import ResultPage from './pages/ResultPage'

function App() {
  return (
    <div className="app-shell">
      <header className="topbar">
        <h1>Draw Your Fit</h1>
        <nav aria-label="Main navigation">
          <Link to="/">Home</Link>
          <Link to="/edit">Edit</Link>
          <Link to="/result">Result</Link>
        </nav>
      </header>

      <Routes>
        <Route path="/" element={<HomePage />} />
        <Route path="/edit" element={<EditPage />} />
        <Route path="/result" element={<ResultPage />} />
      </Routes>

      <footer className="footer">KTU 2026</footer>
    </div>
  )
}

export default App
