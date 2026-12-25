"""Run from the site root after changing the homepage projects or this bilingual copy."""
from html import escape
from pathlib import Path
from urllib.parse import quote
import json
import re

ORIGIN = 'https://pensanta.com'
routes = {
    'work': ('/proyectos/', '/en/projects/'),
    'web': ('/sitios-web/', '/en/websites/'),
    'apps': ('/aplicaciones-web-a-medida/', '/en/custom-web-apps/'),
}
# Public project artwork, sector, visitor need, design, handoff, action.
cases = {
    'hormigon-acero': (
        'hormigonacero-com-ar', 'Hormigón Acero',
        ('Ingeniería estructural', 'Structural engineering'),
        ('¿Una grieta en la pared requiere un peritaje?', 'Does a crack in the wall need an inspection?'),
        ('Quien ve una grieta en su casa y quien está por construir un edificio necesitan hablar con un ingeniero por motivos distintos. No siempre saben cómo se llama el servicio que necesitan.',
         'A homeowner who spots a crack and a developer planning a building both need an engineer, but they start with very different questions. Neither needs to know the name of the service first.'),
        ('Separamos las consultas sobre obras nuevas de los problemas en estructuras existentes. Una guía sobre grietas ofrece un punto de entrada distinto del catálogo de servicios. La sección de obras permite ver ejemplos antes de contactar al estudio.',
         'We separated new construction from problems in existing buildings. A guide to cracks gives homeowners an alternative to the technical service menu. The project gallery lets visitors inspect the firm’s work before reaching out.'),
        ('Para un estudio técnico, organizamos la navegación por el problema del visitante y mostramos las obras que respaldan cada especialidad.',
         'For a technical practice, we can pair a directory of common problems with examples of the work behind each service.'),
        ('Quiero mostrar las obras de mi estudio', 'Showcase my firm’s projects')),
    'aquilon': (
        'aquilon', 'Aquilón',
        ('Escuela náutica', 'Sailing school'),
        ('¿Aprender a navegar o reservar un paseo?', 'Sailing lesson or day trip?'),
        ('En San Fernando, Aquilón recibe tanto a personas que nunca subieron a un velero como a propietarios que buscan dónde reparar el suyo.',
         'Aquilón in San Fernando serves first-time sailors as well as boat owners looking for repairs.'),
        ('Dimos a la escuela, los paseos y el astillero páginas propias. Quien quiere aprender puede consultar el programa del curso. Quien ya tiene barco puede ir directo al astillero. Los enlaces a WhatsApp indican por qué servicio pregunta cada persona.',
         'We gave sailing courses, day trips and boatyard services separate pages. Students can open a course syllabus while owners go straight to repair services. Each WhatsApp link starts a message about the selected service.'),
        ('En un catálogo de propiedades aplicaríamos el mismo criterio: que el mensaje llegue con la referencia de la propiedad que la persona acaba de ver.',
         'For a real estate catalog, we would follow the same principle: include the listing reference in the initial inquiry.'),
        ('Quiero organizar mis servicios', 'Organize my services')),
    'puia-dental-care': (
        'puia', 'Puia Dental Care',
        ('Odontología', 'Dentistry'),
        ('De una duda sobre un tratamiento a un turno', 'From a treatment question to an appointment'),
        ('Una persona puede conocer el nombre de un tratamiento o simplemente querer saber qué profesional consultar. El sitio necesita acompañar ambos recorridos.',
         'Some visitors know the treatment they want to ask about. Others want to know which professional to see. The website needs to support both paths.'),
        ('En la página de servicios, una sección de orientación reúne preguntas sobre tratamientos y referencias a investigaciones. Las fichas del equipo permiten conocer a los profesionales y consultar publicaciones. Desde el sitio se puede pedir un turno por WhatsApp.',
         'The services page brings treatment questions and research references together. Team profiles let people review professional backgrounds and publications. Visitors can request an appointment via WhatsApp.'),
        ('Usamos HTML, CSS y JavaScript para que la información se pueda leer y compartir con un enlace directo. El paciente puede consultar el contenido antes de escribir.',
         'We built the pages with HTML, CSS and JavaScript. Each topic has a shareable address so visitors can read the information before contacting the practice.'),
        ('Quiero un sitio para mi consultorio', 'Discuss my practice website')),
    'dra-andrea-esparza': (
        'draandreaesparza-com', 'Dra. Andrea Esparza',
        ('Derecho de familia', 'Family law'),
        ('De una pregunta legal a una consulta', 'From a legal question to a consultation'),
        ('Una persona que busca cómo pedir una perimetral suele tener una pregunta concreta antes de saber qué servicio jurídico corresponde.',
         'Someone looking for a protective order often has a specific question before they know which legal service to look for.'),
        ('El artículo “¿Cómo pedir una perimetral?” explica el tema en lenguaje cotidiano. Desde ahí se puede consultar la sección de violencia familiar y contactar a la abogada por WhatsApp. Para quienes viven en otro país, el sitio también reúne información sobre restitución internacional de menores.',
         'A plain-language article on protective orders leads readers to the family violence service page and a WhatsApp consultation option. Visitors abroad can also find information on international child return.'),
        ('Separamos los artículos informativos de las páginas de servicios. Así el estudio puede compartir una respuesta puntual sin enviar al lector a buscarla en la portada.',
         'We separated articles from service pages so the firm can share a specific answer instead of asking someone to find it on the homepage.'),
        ('Quiero un sitio para mi estudio jurídico', 'Discuss my law firm website')),
}

# Public examples on the client sites, in the language of each case study.
walkthroughs = {
    'hormigon-acero': (
        '/grietas-en-paredes',
        ('Una guía que empieza por lo que se ve', 'Starting with what’s visible'),
        ('La guía distingue, por ejemplo, una grieta diagonal que nace en la esquina de una ventana de otra que sigue las juntas de los ladrillos. Los subtítulos permiten ir directo a la descripción que mejor coincide con su pared. Al final, un enlace lleva a la página de peritaje estructural, que explica en qué consiste la visita de un ingeniero.',
         'The guide has separate headings for a diagonal crack starting at a window and a stepped crack along brick joints. A homeowner can jump to the description that matches their wall. A related link leads to the structural inspection page, where the firm explains what happens during a site visit. The visitor has a way to describe the problem when they call.'),
        ('Ver la guía de grietas', 'Read the guide to wall cracks')),
    'aquilon': (
        '/escuela-navegacion.html',
        ('Cómo sabe la escuela qué curso te interesa', 'A course inquiry that names the course'),
        ('En la página de la escuela se pueden comparar los cursos de Conductor Náutico y Timonel de Yate. Cada ficha indica qué habilita el título y tiene su propio botón de consulta. Al elegir Timonel de Yate, WhatsApp abre un mensaje que ya menciona ese curso. El visitante puede editarlo antes de enviarlo. La escuela sabe por qué curso le escriben sin tener que preguntarlo en su primera respuesta.',
         'On the sailing school page, visitors can compare the Conductor Náutico and Timonel de Yate courses. Each course explains what the qualification allows and has its own inquiry button. Choose Timonel de Yate and WhatsApp opens with that course name in the draft. The visitor can edit it before sending. The school can then answer a question about dates or course content without having to ask which course the visitor meant.'),
        ('Comparar los cursos de navegación', 'Compare sailing courses')),
    'puia-dental-care': (
        '/servicios.html#orientacion-tratamientos',
        ('Una respuesta que se puede compartir', 'A direct link to a patient question'),
        ('El equipo puede enviar un enlace que abre la página justo en la sección sobre muelas de juicio y reemplazo de dientes. Así, la persona que recibió el mensaje puede leer la explicación, consultar las referencias y después conocer al profesional antes de pedir un turno.',
         'The team can share a link that opens the services page right at the section on wisdom teeth and tooth replacement. Visitors can read the relevant answer and check its sources. If they want to learn about the clinician, the team directory leads to Dr. Sebastián Puia’s profile, where specialties, academic experience and publications appear under separate headings.'),
        ('Ver la orientación sobre tratamientos', 'See the treatment guide')),
    'dra-andrea-esparza': (
        '/articulos/como-pedir-una-perimetral',
        ('Preguntas distintas, enlaces distintos', 'Separate links for separate questions'),
        ('El título «¿Cuánto cuesta? Patrocinio gratuito» permite encontrar esa respuesta al recorrer la nota desde el celular. Para saber cuánto dura la medida, hay un enlace a una nota específica. La opción de contacto lleva al lector a los datos del estudio sin obligarlo a volver al menú.',
         'The article distinguishes where to apply from how long an order lasts. A reader can go straight to the section on costs and free legal support. A separate link opens a guide on duration. At the end, the contact button takes the reader to the firm’s contact details, so the next step is clear even for someone who arrived directly from a search.'),
        ('Leer el artículo del estudio', 'Read the legal guide')),
}

for key in cases:
    routes[key] = ('/proyectos/' + key + '/', '/en/projects/' + key + '/')

for lang, home in enumerate(('/', '/en/')):
    def t(es, en):
        return en if lang else es

    def url(key):
        return routes[key][lang]

    source = Path('.' + home + 'index.html').read_text()

    def fragment(start, end):
        left = source.index(start)
        return source[left:source.index(end, left) + len(end)]

    fonts = fragment('<link rel="preconnect"', 'href="/styles.css" />')
    tracking = fragment('<script>window.dataLayer', '</script>')
    gtm = fragment('<script>if(\'requestIdleCallback\'', '</script>')
    header = fragment('<header>', '</header>')
    portfolio = fragment('<section id="portfolio"', '      </section>\n      <div class="portfolio-cta">').split('<div class="portfolio-cta">')[0]
    sites = portfolio[portfolio.index('<section id="websites"'):]
    apps = portfolio[portfolio.index('<section id="apps"'):portfolio.index('<section id="websites"')]

    def promote(group):
        return re.sub(r'<(/?)h([34])\b', lambda m: '<' + m[1] + 'h' + str(int(m[2])-1), group)

    sites = promote(sites)
    apps = promote(apps)
    whatsapp = re.search(r'href="(https://wa.me/\d+\?)', source)[1]
    contact = home + t('#contacto', '#contact')

    def consult(label, topic):
        message = t('Hola, quisiera consultar por ', 'Hi, I’d like to discuss ') + topic + '.'
        return f'<a class="btn-primary" data-track-whatsapp href="{whatsapp}text={quote(message)}">{label}</a>'

    def links(*keys):
        names = {'web': t('Sitios web', 'Websites'), 'apps': t('Aplicaciones a medida', 'Custom web apps'),
                 'work': t('Todos los proyectos', 'All projects')}
        return '<div class="work-links">' + ''.join(
            f'<a href="{url(k)}">{names[k]} →</a>' for k in keys) + '</div>'

    def preview(key, level=3):
        video, name, sector, question, *_ = cases[key]
        return f"""<a class="feature" href="{url(key)}">
          <img src="/videos/posters/{video}.webp" width="600" height="338" alt="" />
          <span class="section-label">{sector[lang]}</span>
          <h{level}>{name}</h{level}><p>{question[lang]}</p>
          <span class="read-link">{t('Cómo lo hicimos','How we built it')} →</span>
        </a>"""

    def heading(title, intro, visual=''):
        return f'<div class="work-head"><div><h1>{title}</h1><p>{intro}</p></div>{visual}</div>'

    def page_schema(key, name, desc, canonical):
        page = {
            '@context': 'https://schema.org',
            '@type': 'CollectionPage' if key == 'work' else 'WebPage',
            '@id': canonical + '#page',
            'url': canonical,
            'name': name,
            'description': desc,
            'inLanguage': t('es-AR', 'en'),
            'isPartOf': {'@id': ORIGIN + home + '#website'},
            'publisher': {'@id': ORIGIN + '/#business'},
        }
        if key in ('web', 'apps'):
            page['mainEntity'] = {
                '@type': 'Service', 'name': name, 'url': canonical,
                'provider': {'@id': ORIGIN + '/#business'},
                'serviceType': t('Diseño de sitios web', 'Website design') if key == 'web'
                               else t('Desarrollo de aplicaciones a medida', 'Custom web application development'),
            }
        if key in cases:
            page['primaryImageOfPage'] = {
                '@type': 'ImageObject',
                'url': ORIGIN + '/videos/posters/' + cases[key][0] + '.webp',
            }
        trail = [(t('Inicio', 'Home'), ORIGIN + home)]
        if key in cases:
            trail.append((t('Proyectos', 'Projects'), ORIGIN + url('work')))
        trail.append((cases[key][1] if key in cases else name, canonical))
        page['breadcrumb'] = {
            '@type': 'BreadcrumbList',
            'itemListElement': [
                {'@type': 'ListItem', 'position': i, 'name': label, 'item': address}
                for i, (label, address) in enumerate(trail, 1)
            ],
        }
        return json.dumps(page, ensure_ascii=False, indent=2).replace('<', r'\u003c')

    def publish(key, title, desc, body, cta, topic):
        es, en = routes[key]
        canonical = ORIGIN + url(key)
        other = ORIGIN + routes[key][1-lang]
        nav = header.replace('href="#', f'href="{home}#').replace(home+'#portfolio', url('work'))
        nav = re.sub(r'href="[^"]+" class="nav-lang"', f'href="{other}" class="nav-lang"', nav)
        schema = page_schema(key, title, desc, canonical)
        title = escape(title + ' | Pensanta')
        desc = escape(desc)
        html = f"""<!DOCTYPE html>
<html lang="{t('es-AR','en')}">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{title}</title>
  <meta name="description" content="{desc}" />
  <link rel="canonical" href="{canonical}" />
  <link rel="alternate" hreflang="es" href="{ORIGIN}{es}" />
  <link rel="alternate" hreflang="en" href="{ORIGIN}{en}" />
  <link rel="alternate" hreflang="x-default" href="{ORIGIN}{es}" />
  <meta property="og:url" content="{canonical}" />
  <meta property="og:title" content="{title}" />
  <meta property="og:description" content="{desc}" />
  <meta property="og:type" content="website" />
  <meta property="og:image" content="{ORIGIN}/og-image.jpg" />
  <link rel="icon" href="/favicon.svg" />
  <script type="application/ld+json">{schema}</script>
  {fonts}
  {tracking}
</head>
<body class="work">
{nav}
<main class="section-container">
  <a class="work-home" href="{home}">← {t('Inicio','Home')}</a>
  {body}
  <div class="work-end">
    {consult(cta,topic)}
    <a href="{contact}">{t('Otras formas de contacto','Other ways to reach us')}</a>
  </div>
</main>
<script src="/site.js" defer></script>
{gtm}
</body>
</html>
"""
        path = Path('.' + url(key) + 'index.html')
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(re.sub(r'>(?=<(?:section |div class="(?:work|case)|nav |a class="read-link"))', '>\n  ', html))

    def grid(*names):
        return '<div class="case-grid">' + ''.join(preview(k) for k in names) + '</div>'

    def section(title, paragraph):
        return f'<section class="story"><h2>{title}</h2><p>{paragraph}</p></section>'

    estate = t('¿Cómo reciben y asignan consultas por propiedad?', 'How do you assign inquiries for each listing?')
    website = t('un sitio web para mi empresa', 'a website for my business')
    software = t('una aplicación para mi equipo', 'a custom app for my team')
    body = heading(t('Sitios web para empresas y profesionales', 'Websites for businesses and professionals'),
                   t('¿Qué necesita ver una persona antes de escribirte? En Buenos Aires diseñamos sitios que muestran tu trabajo y le dan al visitante un próximo paso claro.',
                     'We design websites in Buenos Aires around what a customer needs to see before reaching out. Explore the decisions behind four sites.'),
                   preview('hormigon-acero', level=2))
    body += section(t('Una página para cada servicio', 'A page for each service'),
                    t('Organizamos tus servicios según las preguntas que recibís. Definimos qué fotos, textos y ejemplos hacen falta, diseñamos para celular y escritorio y conectamos cada página con tu canal de atención. Al publicar, revisamos qué páginas encuentra Google y medimos los clics de contacto.',
                      'We organize services around the questions customers ask, choose examples and images with you, and design for phones and desktops. We connect each page to the right contact channel, check indexing and measure contact clicks.'))
    body += grid('aquilon', 'dra-andrea-esparza')
    body += section(t('Sitios para consultorios', 'Practice websites'),
                    t('En odontología, medicina y psicología, una primera consulta suele empezar con dudas sobre el profesional, la modalidad o la ubicación. Mirá cómo Puia presenta al equipo y cómo la Lic. Daiana Marino explica sus evaluaciones.',
                      'People looking for a dentist, physician or psychologist often want to know who they’ll see, where and how. Compare Puia’s team profiles with Daiana Marino’s assessment guides.'))
    body += f'<div class="work-links"><a href="{url("puia-dental-care")}">Puia Dental Care →</a><a href="{url("work")}#websites">{t("Ver los sitios","Browse websites")} →</a></div>'
    body += f"""<section id="{t('inmobiliarias','real-estate')}" class="proposal">
      <span class="section-label">{t('Propuesta para inmobiliarias', 'Proposal for real estate agencies')}</span>
      <h2>{estate}</h2>
      <p>{t('Podemos armar un catálogo con filtros por barrio, precio y cantidad de ambientes. Desde cada ficha, el interesado podría consultar por WhatsApp con el código del inmueble ya escrito. Tu equipo podría actualizar el precio, pausar una publicación y asignar la consulta a un agente.',
             'We could build a catalog with neighborhood, price and room filters. Each listing could start a WhatsApp conversation with the property reference already filled in. Your team could update prices, pause listings and assign inquiries to an agent.')}</p>
      {consult(t('Hablemos de mi inmobiliaria','Discuss my agency'),t('un catálogo de propiedades para mi inmobiliaria','a property catalog for my agency'))}
    </section>"""
    body += links('apps', 'work')
    publish('web', t('Diseño de sitios web en Buenos Aires', 'Website design in Buenos Aires'),
            t('Diseño de sitios web para empresas y profesionales. Explorá ejemplos de ingeniería, turismo, salud y derecho y consultá por un catálogo para tu inmobiliaria.',
              'Explore websites for engineers, sailing schools, dental practices and lawyers. Discuss a site or property catalog for your own business.'), body,
            t('Pedir presupuesto para mi sitio', 'Request a website quote'), website)

    body = heading(t('Aplicaciones web a medida', 'Custom web applications'),
                   t('Tu equipo trabaja en simultáneo desde el navegador, a cualquier hora. Si mañana cambia quién aprueba una solicitud, podemos ajustar ese paso sin rehacer el sistema.',
                     'Your team can work together in a browser around the clock. When responsibility for approvals changes, we can update that step without rebuilding the whole system.'))
    body += section(t('Del registro a la revisión', 'From entry to review'),
                    t('En Pluto, cada estudiante registra sus prácticas y cada docente puede consultar el avance de su grupo. Para hacerlo posible, definimos qué datos se piden, quién puede consultarlos y cómo se encuentra un registro anterior.',
                      'In Pluto, students record their clinical work and instructors review their group’s progress. We mapped what each entry needs, who can see it and how to find an earlier record.'))
    body += section(t('Probá las cuatro demos sin iniciar sesión', 'Try the four Spanish demos without signing in'),
                    t('Abrí una práctica y volvé al listado. En “Nueva práctica”, elegí un paciente ficticio, un compañero y un procedimiento. Guardá la práctica para ver cómo cambia la lista. Al recargar, volvés a los tres ejemplos originales.',
                      'Open an entry and return to the list. Choose “Nueva práctica”, select a fictional patient, a classmate and a procedure, then choose “Guardar práctica”. Reload to return to the original three entries.'))

    def illustrate(match):
        slug = match[2]
        return f'<article class="app-project" id="{slug}"><a href="{match[1]}" target="_blank" rel="noopener noreferrer" data-demo="{slug}"><img class="app-shot" src="/videos/posters/demo-{slug}.webp" width="800" height="500" alt="{t("Abrir demo de", "Open demo of")} {slug.title()}" /></a>'

    body += re.sub(r'<article class="app-project">(?=.*?href="([^"]+)"[^>]*data-demo="(\w+)")', illustrate, apps, flags=re.S)
    body += section(t('Cambios después del lanzamiento', 'Changes after launch'),
                    t('Si ahora necesitás distinguir quién realizó una tarea y quién colaboró, revisamos con vos el formulario, los permisos y el informe que usa el supervisor. Acordamos el alcance y el plazo del cambio antes de programarlo.',
                      'Suppose your team needs to distinguish who performed a task from who assisted. We review the form, permissions and supervisor report together, then agree on timing and scope before coding the change.'))
    body += section(t('¿Qué paso te gustaría probar primero?', 'What would you like to try first?'),
                    t('Contanos cómo registran hoy una tarea y quién la revisa. Con ese ejemplo podemos definir una primera versión para tu equipo y conversar sobre tiempos de respuesta, disponibilidad y soporte.',
                      'Tell us how you record a task today and who reviews it. We can use that example to plan the first version and agree on performance, availability and support.'))
    body += links('work','web')
    publish('apps', t('Desarrollo de aplicaciones web a medida en Buenos Aires','Custom web app development in Buenos Aires'),
            t('Aplicaciones multiusuario para registrar tareas, asignar permisos y revisar el trabajo de tu equipo. Conocé cuatro sistemas de seguimiento de prácticas clínicas.',
              'Multi-user software for recording tasks, managing permissions and reviewing work. Explore four clinical education apps built by Pensanta.'),
            body, t('Quiero adaptar un proceso de mi equipo','Discuss my team’s workflow'), software)

    body = heading(t('Proyectos de Pensanta','Pensanta projects'),
                   t('Explorá los sitios en funcionamiento, conocé las decisiones de diseño y mirá cómo trabajan distintos equipos con nuestras aplicaciones.',
                     'Explore live websites, see the design decisions behind them and discover how teams use our applications.'))
    body += f"""<nav class="portfolio-nav" aria-label="{t('Proyectos','Projects')}">
      <a href="#websites">{t('Sitios web','Websites')}</a><a href="#apps">{t('Aplicaciones web','Web apps')}</a></nav>"""
    body += '<h2>' + t('Cómo lo hicimos', 'Behind the projects') + '</h2>' + grid(*cases)
    body += apps + sites + links('web','apps')
    publish('work', t('Portfolio de sitios web y aplicaciones','Website and web app portfolio'),
            t('Conocé los proyectos de Pensanta: sitios web para empresas y profesionales y cuatro aplicaciones para gestionar prácticas clínicas.',
              'Explore websites for businesses and professionals and four web applications for clinical education, designed and built by Pensanta.'),
            body, t('Consultar por un proyecto similar','Discuss a similar project'), t('un proyecto como los del portfolio','a project like those in your portfolio'))

    for key, (video, name, sector, question, need, design, detail, action) in cases.items():
        card = next(a for a in sites.split('<a ') if '/videos/posters/' + video + '.webp' in a)
        live = re.search(r'data-client-url="([^"]+)"',card)[1]
        media = f"""<video controls muted playsinline preload="none" poster="/videos/posters/{video}.webp"
          aria-label="{t('Recorrido por el sitio de','Site walkthrough for')} {name}" src="/videos/hero/{video}.mp4"></video>"""
        body = f'<a class="work-home" href="{url("work")}"> / {t("Proyectos","Projects")}</a>'
        body += heading(name, question[lang], media)
        body += f'<a class="read-link" href="{live}" data-portfolio-name="{name}" target="_blank" rel="noopener noreferrer">{t("Visitar sitio","Visit site")}: {name} ↗</a>'
        body += section(t('La consulta','The visitor’s question'),need[lang])
        body += section(t('Cómo lo hicimos','How we built it'),design[lang])
        path, step, explanation, link = walkthroughs[key]
        body += section(step[lang], explanation[lang])
        example = live.split('?')[0].rstrip('/') + path
        body += f'<a class="read-link" href="{example}" target="_blank" rel="noopener noreferrer">{link[lang]} ↗</a>'
        body += section(t('Para tu proyecto','For your project'),detail[lang])
        body += links('web', 'work')
        intro = question[lang]
        if not intro.endswith(('.', '?', '!')):
            intro += '.'
        publish(key, t('Diseño web para ', 'Website design: ') + name, intro+' '+design[lang].split('. ')[0]+'.',
                body, action[lang], t('un sitio como el de ', 'a website like the one for ') + name)

sitemap = Path('sitemap.xml')
xml = sitemap.read_text().split('</urlset>')[0]
for es, en in routes.values():
    for path in (es, en):
        if f'<loc>{ORIGIN}{path}</loc>' not in xml:
            xml += f"""  <url>
    <loc>{ORIGIN}{path}</loc>
    <xhtml:link rel="alternate" hreflang="es" href="{ORIGIN}{es}" />
    <xhtml:link rel="alternate" hreflang="en" href="{ORIGIN}{en}" />
    <xhtml:link rel="alternate" hreflang="x-default" href="{ORIGIN}{es}" />
  </url>
"""
sitemap.write_text(xml + '</urlset>\n')
