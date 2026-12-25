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

  document.querySelectorAll('[data-demo]').forEach(link => {
    link.addEventListener('click', () => {
      window.gtag?.('event', 'demo_click', { app_name: link.dataset.demo })
    })
  })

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
    .map(card => ({ card, video: card.querySelector('video.portfolio-video[data-hero-src]') }))
    .filter(({ video }) => video)

  if (preview && label && projects.length) {
    // Keep the static link as a fallback, but avoid consecutive repeats on reload.
    let previous
    try {
      previous = sessionStorage.getItem('lastHeroVideo')
    } catch { /* Storage may be disabled. */ }
    const others = projects.filter(({ video }) => video.dataset.heroSrc !== previous)
    const choices = others.length ? others : projects
    const { card: project, video } = choices[Math.floor(Math.random() * choices.length)]
    const url = new URL(project.dataset.clientUrl || project.href)
    url.searchParams.set('utm_medium', 'hero')
    url.searchParams.set('utm_campaign', 'showcase')
    hero.href = url.href
    hero.dataset.portfolioName = project.dataset.portfolioName
    const verb = document.documentElement.lang.startsWith('es') ? 'Visitar sitio' : 'Visit site'
    hero.setAttribute('aria-label', verb + ': ' + project.dataset.portfolioName)
    label.textContent = project.dataset.portfolioName
    preview.preload = 'metadata'
    preview.poster = video.poster
    preview.src = video.dataset.heroSrc
    try {
      sessionStorage.setItem('lastHeroVideo', video.dataset.heroSrc)
    } catch { /* Random selection still works without storage. */ }
  }

  const videos = document.querySelectorAll('.hero-laptop-video, .portfolio-video')
  const visible = new Set()
  let paused = reducedMotion.matches
  const controls = document.querySelectorAll('.video-toggle')
  const updateVideo = video => {
    if (paused || !visible.has(video)) video.pause()
    else video.play().catch(() => { /* Leave the poster if playback is blocked. */ })
  }
  const observer = new IntersectionObserver(entries => {
    for (const { target, isIntersecting } of entries) {
      if (isIntersecting) visible.add(target)
      else visible.delete(target)
      updateVideo(target)
    }
  })
  videos.forEach(video => observer.observe(video))
  // Browser media selection runs on load, not on every viewport resize.
  const cardSource = document.querySelector('.portfolio-video source[media]')
  if (cardSource) {
    window.matchMedia(cardSource.media).addEventListener('change', () => {
      for (const { video } of projects) {
        video.load()
        updateVideo(video)
      }
    })
  }
  const setPaused = value => {
    paused = value
    controls.forEach(button => {
      button.textContent = paused ? button.dataset.resume : button.dataset.pause
    })
    videos.forEach(updateVideo)
  }
  controls.forEach(button => {
    button.dataset.pause = button.textContent
    button.hidden = false
    button.addEventListener('click', () => setPaused(!paused))
  })
  setPaused(paused)
  reducedMotion.addEventListener('change', () => setPaused(reducedMotion.matches))
})()
