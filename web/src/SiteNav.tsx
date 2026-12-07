import {useEffect, useRef, useState} from 'react'
import {pages, type Page} from './Portal'
import './site-nav.css'

export default function SiteNav({page}: {page: Page}) {
  const [open, setOpen] = useState(false)
  const toggle = useRef<HTMLButtonElement>(null)

  useEffect(() => {
    const close = () => setOpen(false)
    const compact = window.matchMedia('(max-width: 1100px)')
    window.addEventListener('hashchange', close)
    compact.addEventListener('change', close)
    return () => {
      window.removeEventListener('hashchange', close)
      compact.removeEventListener('change', close)
    }
  }, [])

  return <nav className="site-nav" aria-label="Điều hướng chính"
    onKeyDown={event => {
      if (event.key === 'Escape' && open) {
        setOpen(false)
        toggle.current?.focus()
      }
    }}>
    <div className="site-nav-inner">
      <a className="site-brand" href="#home" aria-label="Draft Lab · Trang chủ" onClick={() => setOpen(false)}>
        <span className="site-mark" aria-hidden="true"><i/><i/><i/></span>
        Draft <b>Lab</b>
      </a>
      <button className="site-nav-toggle" ref={toggle} aria-expanded={open} aria-controls="site-links"
        aria-label={open ? 'Đóng điều hướng' : 'Mở điều hướng'} onClick={() => setOpen(!open)}>
        {pages[page]} <span className="menu-bars" aria-hidden="true"/>
      </button>
      <div id="site-links" className="site-links" data-open={open}>
        {Object.entries(pages).map(([id, label]) =>
          <a key={id} href={'#' + id} aria-current={page === id ? 'page' : undefined}
            onClick={() => setOpen(false)}>{label}</a>)}
      </div>
    </div>
  </nav>
}
