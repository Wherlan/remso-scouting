import { BrowserRouter, Routes, Route } from 'react-router-dom'
import { AnimatePresence, motion } from 'framer-motion'
import Navbar from './components/Navbar.jsx'
import Home from './pages/Home.jsx'
import TeamProfile from './pages/TeamProfile.jsx'
import ClashReport from './pages/ClashReport.jsx'
import ArchetypeExplorer from './pages/ArchetypeExplorer.jsx'
import { DriftFeed } from './pages/DriftFeed.jsx'
import LeagueLandscapePage from './pages/LeagueLandscapePage.jsx'

const PageWrap = ({ children }) => (
  <motion.div initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }}
    exit={{ opacity: 0, y: -4 }} transition={{ duration: 0.25 }}>
    {children}
  </motion.div>
)

export default function App() {
  return (
    <BrowserRouter>
      <div className="min-h-screen" style={{ background: 'var(--bg-primary)' }}>
        <Navbar />
        <AnimatePresence mode="wait">
          <Routes>
            <Route path="/" element={<PageWrap><Home /></PageWrap>} />
            <Route path="/team/:slug" element={<PageWrap><TeamProfile /></PageWrap>} />
            <Route path="/clash/:teamA/:teamB" element={<PageWrap><ClashReport /></PageWrap>} />
            <Route path="/archetypes" element={<PageWrap><ArchetypeExplorer /></PageWrap>} />
            <Route path="/drift" element={<PageWrap><DriftFeed /></PageWrap>} />
            <Route path="/league/:slug/landscape" element={<PageWrap><LeagueLandscapePage /></PageWrap>} />
          </Routes>
        </AnimatePresence>
      </div>
    </BrowserRouter>
  )
}
