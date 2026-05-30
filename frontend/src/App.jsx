import Dashboard from './pages/Dashboard'
import './index.css'

export default function App() {
  return (
    <div className="app">
      <header>
        <h1>Nutri App</h1>
        <p>Seguí tus macros diarios</p>
      </header>
      <main>
        <Dashboard />
      </main>
    </div>
  )
}
