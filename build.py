#!/usr/bin/env python3
"""Generate the static academic website from content/*.json using Python 3."""

import json
import re
from datetime import date
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FAVICON = '<link rel="icon" href="/images/favicon.svg" type="image/svg+xml">'
NAV = [
    ('Home', '/'),
    ('Research', '/research/'),
    ('Publications', '/publications/'),
    ('Patents', '/patents/'),
    ('Honors', '/honors/'),
    ('CV', '/cv/'),
]
PUBLICATION_GROUPS = [
    ('lead', 'lead_articles', 'First / corresponding-author articles', 'First / corresponding'),
    ('coauthored', 'coauthored_articles', 'Co-authored journal articles', 'Co-authored'),
    ('conference', 'conference_papers', 'Conference papers', 'Conference'),
]
ALIASES = {'/about/': '/', '/about.html': '/', '/resume/': '/cv/', '/resume.html': '/cv/'}


def load(filename):
    return json.loads((ROOT / 'content' / filename).read_text(encoding='utf-8'))


PROFILE = load('profile.json')
PUBLICATIONS = sorted(load('publications.json'), key=lambda record: record['date'], reverse=True)
THEMES = load('research.json')
HONORS = load('honors.json')
BY_SLUG = {record['slug']: record for record in PUBLICATIONS}
PATENTS = [record for record in PUBLICATIONS if record['category'] == 'patents']
DEPARTMENT_AND_COLLEGE = f"{PROFILE['department']}, {PROFILE['college']}"
UNIVERSITY_AND_LOCATION = f"{PROFILE['university']}, {PROFILE['location']}"
AFFILIATION = f'{DEPARTMENT_AND_COLLEGE}, {UNIVERSITY_AND_LOCATION}'
CONTACT = 'mailto:' + PROFILE['email']
APPOINTMENT = date.fromisoformat(PROFILE['appointment_start'] + '-01')
PROFILE_DESCRIPTION = f"{PROFILE['name']}, {PROFILE['position']}, {AFFILIATION}."


def esc(value):
    return escape(str(value), quote=True)


def link(text, url, *, external=False):
    attributes = ' target="_blank" rel="noopener noreferrer"' if external else ''
    return f'<a href="{esc(url)}"{attributes}>{esc(text)}</a>'


def affiliation_markup():
    return f'{esc(DEPARTMENT_AND_COLLEGE)},<br>{esc(UNIVERSITY_AND_LOCATION)}'


def original_language(record):
    return f' lang="{esc(record["language"])}"' if record.get('language') else ''


def names(value):
    return re.sub(r'(Qi, Z\.|Zhuoxu Qi|齐卓旭)', r'<strong>\1</strong>', esc(value))


def venue(record):
    return record.get('venue_original', record['venue'])


def journal_details(record):
    note = record.get('pubnote_original', record.get('pubnote'))
    text = esc(venue(record))
    return f'{text}, {esc(note)}' if note else text


def source_link(record):
    url = record.get('paperurl')
    if not url:
        return ''
    label = 'DOI' if url.startswith('https://doi.org/') else 'Source'
    return link(label, url, external=True)


def page_heading(title):
    return f'<h1 class="page-title">{esc(title)}</h1>'


def section(title, content, *, attributes='class="section"'):
    return f'<section {attributes}>\n<h2>{esc(title)}</h2>\n{content}\n</section>'


def shell(title, path, content, *, summary='', current=None, page_class='', extra_head=''):
    description = summary or PROFILE_DESCRIPTION
    canonical = PROFILE['url'] + path
    nav = ''.join(
        f'<a href="{url}"{" aria-current=\"page\"" if (current or path) == url else ""}>{label}</a>'
        for label, url in NAV
    )
    full_title = (
        f"{PROFILE['name']} | {PROFILE['position']}" if path == '/' else f"{title} | {PROFILE['name']}"
    )
    if path == '/':
        data = {
            '@context': 'https://schema.org',
            '@type': 'Person',
            'name': PROFILE['name'],
            'jobTitle': PROFILE['position'],
            'email': PROFILE['email'],
            'affiliation': {
                '@type': 'Organization',
                'name': f"{PROFILE['department']}, {PROFILE['college']}",
                'parentOrganization': {'@type': 'CollegeOrUniversity', 'name': PROFILE['university']},
            },
            'workLocation': {'@type': 'Place', 'name': PROFILE['location']},
            'url': PROFILE['url'],
            'image': PROFILE['url'] + PROFILE['photo'],
            'sameAs': [item['url'] for item in PROFILE['links']],
        }
        encoded = json.dumps(data, ensure_ascii=False).replace('</', '<\\/')
        extra_head = f'<script type="application/ld+json">{encoded}</script>'
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(full_title)}</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{esc(canonical)}">
<meta property="og:title" content="{esc(full_title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{esc(canonical)}">
<meta property="og:image" content="{esc(PROFILE['url'] + PROFILE['photo'])}">
<meta name="theme-color" content="#183a39">
{FAVICON}
<link rel="stylesheet" href="/assets/site.css">
{extra_head}
</head>
<body class="{page_class}">
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
<div class="header-inner">
<a href="/" class="brand">{esc(PROFILE['name'])}</a>
<button class="menu-toggle" type="button" aria-expanded="false" aria-controls="site-nav" hidden>Menu</button>
<nav class="site-nav" id="site-nav" aria-label="Main navigation">{nav}</nav>
</div>
</header>
<main id="main" class="container">
{content}
</main>
<footer class="site-footer">
<div class="footer-inner"><span>© {esc(PROFILE['last_updated'][:4])} {esc(PROFILE['name'])}</span>{link('Contact', CONTACT)}</div>
</footer>
<script src="/assets/site.js" defer></script>
</body>
</html>
'''


def write(path, text):
    output = ROOT / path.lstrip('/')
    if path.endswith('/'):
        output /= 'index.html'
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(text, encoding='utf-8')


def publication(record, *, filterable=False):
    attributes = ''
    if filterable:
        search_text = ' '.join(
            str(record.get(key, ''))
            for key in ('title', 'authors', 'venue', 'authorship', 'year', 'theme')
        )
        attributes = (
            f' data-search="{esc(search_text)}" data-category="{esc(record["category"])}"'
            f' data-year="{record["year"]}"'
        )
    language = original_language(record)
    links = [source_link(record)]
    if filterable:
        links.insert(0, f'<span>{esc(record["authorship"])}</span>')
    links_html = ' '.join(item for item in links if item)
    actions = f'<p class="record-links">{links_html}</p>' if links_html else ''
    return f'''<article class="pub-entry"{attributes}>
<h3{language}>{link(record['title'], record['url'])}</h3>
<p class="record-authors"{language}>{names(record['authors'])}</p>
<p class="record-meta">{record['year']}. <span{language}>{journal_details(record)}</span></p>
{actions}
</article>'''


def patent(record):
    return f'''<article class="patent-entry">
<h2>{link(record['title_en'], record['url'])}</h2>
<p class="record-authors">{names(', '.join(record['inventors_en']))}</p>
<p class="record-meta">{esc(record['patent_no'])} · {esc(record['grant_no'])} · Granted <time datetime="{esc(record['grant_date'])}">{esc(record['grant_date'])}</time></p>
</article>'''


def honor(award, heading='h2'):
    return f'''<article class="honor-entry">
<{heading}>{esc(award['title'])}</{heading}>
<p>{esc(award['project'])}</p>
<p class="record-meta">{esc(award['role'])} · {esc(award['issuer'])} · <time datetime="{esc(award['date'])}">{esc(award['date'])}</time></p>
</article>'''


def bibliography(record):
    language = original_language(record)
    return (
        f'<span{language}>{names(record["authors"])}</span> ({record["year"]}). '
        f'<span{language}>{link(record["title"], record["url"])}</span>. '
        f'<span{language}>{journal_details(record)}</span>. {source_link(record)}'
    )


def home_page():
    profile_links = ''.join(link(item['label'], item['url'], external=True) for item in PROFILE['links'])
    hero = f'''<section class="hero">
<div class="hero-copy">
<h1>{esc(PROFILE['name'])}</h1>
<p class="hero-role">{esc(PROFILE['position'])}</p>
<p class="affiliation">{affiliation_markup()}</p>
<p class="contact">Email: {link(PROFILE['email'], CONTACT)}</p>
<p class="hero-intro">{esc(PROFILE['hero_intro'])}</p>
<div class="profile-links">{profile_links}</div>
</div>
<img class="portrait" src="{esc(PROFILE['photo'])}" alt="Portrait of {esc(PROFILE['name'])}" width="900" height="900">
</section>'''
    appointment = f"I joined {PROFILE['university']} as an {PROFILE['position']} in {APPOINTMENT:%B %Y}."
    about = section(
        'About me',
        f"<p>{esc(PROFILE['background'])}</p>\n<p>{esc(appointment)} {esc(PROFILE['research_methods'])}</p>",
        attributes='class="section reading-width"',
    )
    research_links = ''.join(f'<li>{link(theme["title"], "/research/#" + theme["id"])}</li>' for theme in THEMES)
    research = section('Research interests', f'<ul class="theme-list">{research_links}</ul>')
    selected = '\n'.join(publication(BY_SLUG[slug]) for slug in PROFILE['featured'])
    selected += f'<p class="all-publications">{link("All publications", "/publications/")}</p>'
    return '\n'.join((hero, about, research, section('Selected publications', selected)))


def research_page():
    parts = [page_heading('Research interests')]
    for theme in THEMES:
        related = []
        for record in PUBLICATIONS:
            if record['category'] != 'patents' and record.get('theme') == theme['id']:
                language = original_language(record)
                item = link(record['title'], record['url'])
                related.append(f'<li{language}>{item}</li>')
        content = f'<p class="reading-width">{esc(theme["description"])}</p>'
        if related:
            content += '<h3 class="related-heading">Related publications</h3><ul class="related-list">'
            content += ''.join(related) + '</ul>'
        parts.append(section(theme['title'], content, attributes=f'class="section research-detail" id="{esc(theme["id"])}"'))
    parts.append(section(
        'Research methods',
        '<p class="reading-width">Multi-source spatial data, GIS and spatial analysis, crowdsourced images and text, '
        'semantic segmentation, structural equation modelling, explainable machine learning, and natural language processing.</p>',
    ))
    return '\n'.join(parts)


def publications_page():
    articles = [record for record in PUBLICATIONS if record['category'] != 'patents']
    years = ''.join(f'<option>{year}</option>' for year in sorted({record['year'] for record in articles}, reverse=True))
    roles = ''.join(f'<option value="{category}">{esc(label)}</option>' for _, category, _, label in PUBLICATION_GROUPS)
    jumps = ''.join(link(label, '#' + anchor) for anchor, _, _, label in PUBLICATION_GROUPS)
    parts = [page_heading('Publications'), f'''<div class="pub-toolbar">
<nav class="jump-links" aria-label="Publication groups">{jumps}</nav>
<div class="filters" hidden>
<label class="search-label">Search<input id="pub-search" type="search" placeholder="Title, journal or author" autocomplete="off"></label>
<label>Year<select id="pub-year"><option value="">All years</option>{years}</select></label>
<label>Authorship<select id="pub-role"><option value="">All publications</option>{roles}</select></label>
</div>
<p class="result-count" role="status" hidden></p>
</div>''']
    for anchor, category, heading, _ in PUBLICATION_GROUPS:
        entries = '\n'.join(publication(record, filterable=True) for record in articles if record['category'] == category)
        parts.append(section(heading, entries, attributes=f'class="section pub-group" id="{anchor}"'))
    scholar = next(item['url'] for item in PROFILE['links'] if item['label'] == 'Google Scholar')
    parts.append('<p class="empty-message" hidden>No matching publications. Try a different title, year or authorship filter.</p>')
    parts.append(f'<p class="scholarly-link">{link("Google Scholar", scholar, external=True)}</p>')
    return '\n'.join(parts)


def timeline(period, heading, detail_html=''):
    description = f'<p>{detail_html}</p>' if detail_html else ''
    return f'<div class="timeline-entry"><span class="timeline-date">{esc(period)}</span><div><strong>{esc(heading)}</strong>{description}</div></div>'


def cv_page():
    parts = [page_heading('Curriculum vitae'), f'''<div class="cv-top">
<div><h2>{esc(PROFILE['name'])}</h2><p>{link(PROFILE['email'], CONTACT)}</p></div>
<button class="print-button" type="button" hidden>Print / Save as PDF</button>
</div>''']
    parts.append(section('Academic Appointment', timeline(f'{APPOINTMENT:%b %Y} – Present', PROFILE['position'], affiliation_markup())))
    education = []
    for entry in PROFILE['education']:
        supervisor = f'<p class="record-meta">{esc(entry["detail"])}</p>' if entry['detail'] else ''
        education.append(f'''<div class="timeline-entry">
<span class="timeline-date">{esc(entry['period'])}</span>
<div><strong>{esc(entry['institution'])}</strong><p>{esc(entry['degree'])}</p>{supervisor}</div>
</div>''')
    parts.append(section('Education', '\n'.join(education)))
    parts.append(section('Research Interests', '<ul>' + ''.join(f'<li>{esc(theme["title"])}</li>' for theme in THEMES) + '</ul>'))
    experiences = ''.join(
        f'<li><strong>{esc(entry["organization"])}</strong><p>{esc(entry["description"])} — {esc(entry["role"])}</p></li>'
        for entry in PROFILE['research_experience']
    )
    parts.append(section('Research Experience', f'<ul class="experience-list">{experiences}</ul>'))
    journals = [f'<em>{esc(name)}</em>' for name in sorted(PROFILE['service'], key=str.casefold)]
    if journals:
        journal_list = ', '.join(journals[:-1]) + ', and ' + journals[-1] if len(journals) > 2 else ' and '.join(journals)
        parts.append(section('Academic Service', f'<p>Journal reviewer for selected international journals, including {journal_list}.</p>'))
    parts.append(section('Honors & Awards', '\n'.join(honor(award, heading='h3') for award in HONORS)))
    practice = '\n'.join(
        timeline(f'{date.fromisoformat(item["date"] + "-01"):%b %Y}', item['title'])
        for item in PROFILE['practice'] if item.get('selected')
    )
    parts.append(section('Selected Planning & Design Practice', practice))
    publications = []
    for _, category, heading, _ in PUBLICATION_GROUPS:
        items = ''.join(f'<li>{bibliography(record)}</li>' for record in PUBLICATIONS if record['category'] == category)
        publications.append(f'<h3>{esc(heading)}</h3><ol class="cv-list">{items}</ol>')
    parts.append(section('Publications', '\n'.join(publications)))
    patents = ''.join(
        f'<li>{names(", ".join(record["inventors_en"]))}. {link(record["title_en"], record["url"])}. '
        f'{esc(record["patent_no"])}, {esc(record["grant_no"])}. Granted {esc(record["grant_date"])}.</li>'
        for record in PATENTS
    )
    parts.append(section('Granted Invention Patents', f'<ol class="cv-list">{patents}</ol>'))
    return '\n'.join(parts)


def detail_page(record):
    is_patent = record['category'] == 'patents'
    parent, label = ('/patents/', 'Patents') if is_patent else ('/publications/', 'Publications')
    language = original_language(record)
    title = record['title_en'] if is_patent else record['title']
    authors = ', '.join(record['inventors_en']) if is_patent else record['authors']
    summary = record.get('summary_en', record['summary'])
    body = f'''<article class="detail-page">
<p class="breadcrumb">{link(label, parent)}</p>
<h1{language}>{esc(title)}</h1>
<p class="record-authors"{language}>{names(authors)}</p>
<p class="record-meta">{esc(record['pubtype'])} · {esc(record['authorship'])}</p>'''
    metadata = ''
    if is_patent:
        holders = '; '.join(record['patent_holders_en'])
        body += f'''<dl class="detail-facts">
<dt>Authority</dt><dd>{esc(record['venue'])}</dd>
<dt>Patent number</dt><dd>{esc(record['patent_no'])}</dd>
<dt>Grant publication number</dt><dd>{esc(record['grant_no'])}</dd>
<dt>Grant date</dt><dd><time datetime="{esc(record['grant_date'])}">{esc(record['grant_date'])}</time></dd>
<dt>Patent holders</dt><dd>{esc(holders)}</dd>
</dl>'''
    else:
        body += f'<p class="record-meta">{record["year"]}. <span{language}>{journal_details(record)}</span></p>'
        if record.get('paperurl'):
            body += f'<p class="source-link">{source_link(record)}</p>'
        if record['category'] in ('lead_articles', 'coauthored_articles'):
            metadata = f'''<meta name="citation_title" content="{esc(record['title'])}">
<meta name="citation_publication_date" content="{esc(record['date'])}">
<meta name="citation_journal_title" content="{esc(venue(record))}">'''
            if (record.get('paperurl') or '').startswith('https://doi.org/'):
                doi = record['paperurl'].removeprefix('https://doi.org/')
                metadata += f'\n<meta name="citation_doi" content="{esc(doi)}">'
    body += section('Overview', f'<p>{esc(summary)}</p>')
    return shell(title, record['url'], body + '\n</article>', summary=summary, current=parent, extra_head=metadata)


def build():
    write('/', shell('Home', '/', home_page(), page_class='home'))
    write('/research/', shell('Research', '/research/', research_page()))
    write('/publications/', shell('Publications', '/publications/', publications_page()))
    patent_list = '\n'.join(patent(record) for record in PATENTS)
    write('/patents/', shell('Patents', '/patents/', page_heading('Patents') + f'<p class="lede">Granted invention patents</p>{patent_list}'))
    write('/honors/', shell('Honors', '/honors/', page_heading('Honors & Awards') + '\n'.join(honor(award) for award in HONORS)))
    write('/cv/', shell('CV', '/cv/', cv_page(), page_class='cv-page'))
    for record in PUBLICATIONS:
        write(record['url'], detail_page(record))
    for path, target in ALIASES.items():
        write(path, f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Page moved</title>{FAVICON}<meta http-equiv="refresh" content="0; url={target}"><link rel="canonical" href="{esc(PROFILE['url'] + target)}"></head><body><p>Page moved. <a href="{target}">Continue</a>.</p></body></html>''')
    missing = page_heading('Page not found') + f'<p>{link("Back to homepage", "/")}</p>'
    write('/404.html', shell('Page not found', '/404.html', missing))
    urls = [url for _, url in NAV] + [record['url'] for record in PUBLICATIONS]
    locations = ''.join(f'<url><loc>{esc(PROFILE["url"] + url)}</loc></url>' for url in urls)
    write('/sitemap.xml', f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{locations}</urlset>')
    write('/robots.txt', f'User-agent: *\nAllow: /\nSitemap: {PROFILE["url"]}/sitemap.xml\n')
    write('/.nojekyll', '')
    print(f'Built {len(NAV)} main pages, {len(PUBLICATIONS)} detail pages and {len(ALIASES)} legacy aliases.')


if __name__ == '__main__':
    build()
