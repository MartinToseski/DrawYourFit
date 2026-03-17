import { NavLink, Route, Routes } from 'react-router-dom'
import './App.css'
import HomePage from './pages/HomePage.jsx'
import EditPage from './pages/EditPage.jsx'
import ResultPage from './pages/ResultPage.jsx'

function App() {
  return (
    <div className="site-shell">
      <header className="site-header">
        <div>
          <p className="eyebrow">DrawYourFit</p>
          <h1>Frontend</h1>
        </div>
        <nav className="site-nav" aria-label="Main navigation">
          <NavLink to="/" end>
            Home
          </NavLink>
          <NavLink to="/edit">Edit</NavLink>
          <NavLink to="/result">Result</NavLink>
        </nav>
      </header>

      <main className="site-main">
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/edit" element={<EditPage />} />
          <Route path="/result" element={<ResultPage />} />
        </Routes>
      </main>
    </div>
  )
}

export default App
