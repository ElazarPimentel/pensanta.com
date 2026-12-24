(function () {
  const navToggle = document.querySelector('.nav-toggle')
  const navLinks = document.querySelector('.nav-links')
  const navBackdrop = document.querySelector('.nav-backdrop')

  if (navToggle && navLinks && navBackdrop) {
    const openLabel = navToggle.getAttribute('aria-label') || 'Open menu'
    const closeLabel = navBackdrop.getAttribute('aria-label') || 'Close menu'

    const setMenuOpen = isOpen => {
      navLinks.classList.toggle('open', isOpen)
      navBackdrop.classList.toggle('show', isOpen)
      navToggle.setAttribute('aria-expanded', String(isOpen))
      navToggle.setAttribute('aria-label', isOpen ? closeLabel : openLabel)
      document.body.style.overflow = isOpen ? 'hidden' : ''
    }

    navToggle.addEventListener('click', () => {
      setMenuOpen(!navLinks.classList.contains('open'))
    })

    navBackdrop.addEventListener('click', () => setMenuOpen(false))

    navLinks.querySelectorAll('a').forEach(link => {
      link.addEventListener('click', () => setMenuOpen(false))
    })
  }

  document.querySelectorAll('[data-track-whatsapp]').forEach(link => {
    link.addEventListener('click', () => {
      if (typeof window.trackWhatsAppConversion === 'function') {
        window.trackWhatsAppConversion()
      }
    })
  })

  document.querySelectorAll('[data-portfolio-name]').forEach(link => {
    link.addEventListener('click', () => {
      if (typeof window.trackPortfolioClick === 'function') {
        window.trackPortfolioClick(link.dataset.portfolioName)
      }
    })
  })

  document.querySelectorAll('[data-track-tool]').forEach(btn => {
    btn.addEventListener('click', () => {
      if (typeof window.trackToolUsage === 'function') {
        window.trackToolUsage(btn.dataset.trackTool)
      }
    })
  })

  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)')
  const hero = document.querySelector('.hero-laptop')
  const preview = hero?.querySelector('.hero-laptop-video')
  const label = hero?.querySelector('.showcase-label')
  const projects = Array.from(document.querySelectorAll('.portfolio-item[data-portfolio-name]'))
    .map(card => ({ card, video: card.querySelector('video.portfolio-video[src]') }))
    .filter(({ video }) => video)

  if (preview && label && projects.length) {
    // Keep the static link as a fallback, but avoid consecutive repeats on reload.
    let previous
    try {
      previous = sessionStorage.getItem('lastHeroVideo')
    } catch { /* Storage may be disabled. */ }
    const others = projects.filter(({ video }) => video.src !== previous)
    const choices = others.length ? others : projects
    const { card: project, video } = choices[Math.floor(Math.random() * choices.length)]
    const url = new URL(project.href)
    url.searchParams.set('utm_medium', 'hero')
    url.searchParams.set('utm_campaign', 'showcase')
    hero.href = url.href
    hero.dataset.portfolioName = project.dataset.portfolioName
    hero.setAttribute('aria-label', project.getAttribute('aria-label'))
    label.textContent = project.dataset.portfolioName
    preview.preload = 'metadata'
    preview.src = video.src
    try {
      sessionStorage.setItem('lastHeroVideo', preview.src)
    } catch { /* Random selection still works without storage. */ }
  }

  const updateMotion = () => {
    document.querySelectorAll('.hero-laptop-video, .portfolio-video').forEach(video => {
      video.autoplay = !reducedMotion.matches
      video.loop = !reducedMotion.matches
      if (reducedMotion.matches) video.pause()
      else video.play().catch(() => { /* Leave the poster if playback is blocked. */ })
    })
  }
  updateMotion()
  reducedMotion.addEventListener('change', updateMotion)
})()
