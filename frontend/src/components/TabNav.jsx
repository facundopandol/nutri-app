export default function TabNav({ activeTab, onChange }) {
  const tabs = [
    { id: 'today', label: 'Hoy' },
    { id: 'goals', label: 'Objetivos' },
    { id: 'history', label: 'Historial' },
  ]

  return (
    <nav className="tab-nav" aria-label="Secciones">
      {tabs.map((tab) => (
        <button
          key={tab.id}
          type="button"
          className={activeTab === tab.id ? 'tab active' : 'tab'}
          onClick={() => onChange(tab.id)}
        >
          {tab.label}
        </button>
      ))}
    </nav>
  )
}
