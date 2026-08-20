import { useState, useEffect } from 'react'
import axios from 'axios'
import { Search, MapPin, Briefcase, DollarSign, X, Download, FileText, FileBadge } from 'lucide-react'
import './index.css'

const API_BASE = 'http://localhost:8000/api'

function App() {
  const [concursos, setConcursos] = useState([])
  const [loading, setLoading] = useState(true)
  const [searchTerm, setSearchTerm] = useState('')
  const [searchResults, setSearchResults] = useState(null)
  const [searching, setSearching] = useState(false)
  const [selectedConcurso, setSelectedConcurso] = useState(null)
  const [details, setDetails] = useState(null)
  const [loadingDetails, setLoadingDetails] = useState(false)
  const [downloading, setDownloading] = useState({})

  useEffect(() => {
    fetchConcursos()
  }, [])

  const fetchConcursos = async () => {
    try {
      const res = await axios.get(`${API_BASE}/concursos`)
      setConcursos(res.data.concursos)
      setLoading(false)
    } catch (err) {
      console.error("Failed to fetch concursos", err)
      setLoading(false)
    }
  }

  const openDetails = async (concurso) => {
    setSelectedConcurso(concurso)
    setLoadingDetails(true)
    setDetails(null)
    try {
      const res = await axios.post(`${API_BASE}/concurso-details`, { url: concurso.link })
      setDetails(res.data)
    } catch (err) {
      console.error("Failed to fetch details", err)
    } finally {
      setLoadingDetails(false)
    }
  }

  const downloadPdf = (url, title) => {
    // Como os links do PCI Concursos frequentemente possuem proteo Cloudflare (Captcha)
    // para baixar as provas, o backend no consegue baixar o arquivo diretamente.
    // A soluo ideal abrir a pgina de download/prova numa nova aba para o usurio.
    window.open(url, '_blank')
  }

  const handleSearch = async (e) => {
    e.preventDefault()
    if (!searchTerm.trim()) {
      setSearchResults(null)
      return
    }
    setSearching(true)
    try {
      const res = await axios.get(`${API_BASE}/search?q=${encodeURIComponent(searchTerm)}`)
      setSearchResults(res.data)
    } catch (err) {
      console.error("Search failed", err)
    } finally {
      setSearching(false)
    }
  }

  const handleClearSearch = () => {
    setSearchTerm('')
    setSearchResults(null)
  }

  return (
    <div className="container">
      <header>
        <h1>Concursos Públicos</h1>
        <p>Baixe editais e provas anteriores dos principais concursos do Brasil.</p>
      </header>

      <form className="search-bar" onSubmit={handleSearch}>
        <input 
          type="text" 
          className="search-input"
          placeholder="Pesquisar por órgão (ex: inss, banco do brasil)..." 
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
        />
        {searchTerm && (
           <button type="button" className="btn-clear" onClick={handleClearSearch} style={{background:'transparent', border:'none', color:'var(--text-secondary)', cursor:'pointer', marginRight: '10px'}}>
             <X size={20} />
           </button>
        )}
        <button type="submit" className="btn-search" style={{background:'var(--primary-color)', color:'white', border:'none', padding:'0.5rem 1rem', borderRadius:'0.5rem', cursor:'pointer', display: 'flex', alignItems: 'center', gap: '5px'}}>
          <Search size={18} /> Buscar
        </button>
      </form>

      {loading || searching ? (
        <div className="loader"></div>
      ) : searchResults ? (
        <div className="search-results">
           <h2 className="section-title">Editais Abertos / Andamento</h2>
           {searchResults.open.length === 0 && <p style={{color: 'var(--text-secondary)'}}>Nenhum concurso aberto encontrado para esta pesquisa.</p>}
           <div className="grid" style={{marginBottom: '3rem'}}>
            {searchResults.open.map((c, i) => (
              <div className="card" key={`open-${i}`} onClick={() => openDetails(c)} style={{animationDelay: `${i * 0.05}s`}}>
                <h3>{c.title}</h3>
                <div className="card-info">
                  {c.vagas && <span className="badge"><Briefcase size={14} /> {c.vagas}</span>}
                  {c.salario && <span className="badge"><DollarSign size={14} /> {c.salario}</span>}
                </div>
              </div>
            ))}
           </div>

           <h2 className="section-title">Provas Anteriores (Material de Estudo)</h2>
           {searchResults.provas.length === 0 && <p style={{color: 'var(--text-secondary)'}}>Nenhuma prova anterior encontrada para esta pesquisa.</p>}
           <div className="file-list" style={{display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(300px, 1fr))', gap: '1rem'}}>
             {searchResults.provas.map((prova, i) => (
               <div className="file-item card" key={`prova-${i}`} style={{padding: '1rem', flexDirection: 'column', alignItems: 'flex-start', gap: '1rem', background: 'rgba(255,255,255,0.02)'}}>
                 <span className="file-name" style={{lineHeight: 1.4, fontSize: '0.9rem'}}><FileBadge size={18} color="#8b5cf6" style={{flexShrink: 0}} /> {prova.title}</span>
                 <button 
                   className="btn-download" 
                   onClick={() => downloadPdf(prova.link, prova.title)}
                   disabled={downloading[prova.title]}
                   style={{width: '100%', justifyContent: 'center', marginTop: 'auto'}}
                 >
                   {downloading[prova.title] ? 'Baixando...' : <><Download size={16} /> Baixar</>}
                 </button>
               </div>
             ))}
           </div>
        </div>
      ) : (
        <div className="grid">
          {concursos.map((c, i) => (
            <div className="card" key={i} onClick={() => openDetails(c)} style={{animationDelay: `${i * 0.05}s`}}>
              <h3>{c.title}</h3>
              <div className="card-info">
                {c.vagas && (
                  <span className="badge">
                    <Briefcase size={14} /> {c.vagas}
                  </span>
                )}
                {c.salario && (
                  <span className="badge">
                    <DollarSign size={14} /> {c.salario}
                  </span>
                )}
              </div>
            </div>
          ))}
        </div>
      )}

      {selectedConcurso && (
        <div className="modal-overlay" onClick={() => setSelectedConcurso(null)}>
          <div className="modal-content" onClick={e => e.stopPropagation()}>
            <button className="modal-close" onClick={() => setSelectedConcurso(null)}>
              <X size={24} />
            </button>
            <div className="modal-header">
              <h2>{selectedConcurso.title}</h2>
            </div>
            
            {loadingDetails ? (
              <div className="loader"></div>
            ) : details ? (
              <>
                <h3 className="section-title">Editais</h3>
                {details.editais.length === 0 && <p style={{color: 'var(--text-secondary)'}}>Nenhum edital em PDF encontrado.</p>}
                <div className="file-list">
                  {details.editais.map((edital, i) => (
                    <div className="file-item" key={`ed-${i}`}>
                      <span className="file-name"><FileText size={18} color="var(--accent-color)" /> {edital.title}</span>
                      <button 
                        className="btn-download" 
                        onClick={() => downloadPdf(edital.link, edital.title)}
                        disabled={downloading[edital.title]}
                      >
                        {downloading[edital.title] ? 'Baixando...' : <><Download size={16} /> Baixar</>}
                      </button>
                    </div>
                  ))}
                </div>

                <h3 className="section-title" style={{marginTop: '2rem'}}>Provas Anteriores</h3>
                {details.provas.length === 0 && <p style={{color: 'var(--text-secondary)'}}>Nenhuma prova encontrada nesta página.</p>}
                <div className="file-list">
                  {details.provas.map((prova, i) => (
                    <div className="file-item" key={`pr-${i}`}>
                      <span className="file-name"><FileBadge size={18} color="#8b5cf6" /> {prova.title}</span>
                      <button 
                        className="btn-download" 
                        onClick={() => downloadPdf(prova.link, prova.title)}
                        disabled={downloading[prova.title]}
                      >
                        {downloading[prova.title] ? 'Baixando...' : <><Download size={16} /> Baixar</>}
                      </button>
                    </div>
                  ))}
                </div>
              </>
            ) : (
              <p>Falha ao carregar os detalhes.</p>
            )}
          </div>
        </div>
      )}
    </div>
  )
}

export default App
