#!/usr/bin/env python3
"""Render the static academic website from content/*.json (Python 3, standard library only)."""
from pathlib import Path
from html import escape
import json,re
from datetime import date
ROOT=Path(__file__).resolve().parent
P=json.loads((ROOT/'content/profile.json').read_text(encoding='utf-8'))
PUBS=sorted(json.loads((ROOT/'content/publications.json').read_text(encoding='utf-8')),key=lambda x:x['date'],reverse=True)
THEMES=json.loads((ROOT/'content/research.json').read_text(encoding='utf-8'))
AWARDS=json.loads((ROOT/'content/honors.json').read_text(encoding='utf-8'))
BY={p['slug']:p for p in PUBS}
LEAD=[p for p in PUBS if p['category']=='lead_articles']; CO=[p for p in PUBS if p['category']=='coauthored_articles']; CONF=[p for p in PUBS if p['category']=='conference_papers']; PAT=[p for p in PUBS if p['category']=='patents']
NAV=[('Home','/'),('Research','/research/'),('Publications','/publications/'),('Patents','/patents/'),('Honors','/honors/'),('CV','/cv/')]
LABELS={'lead_articles':'First / corresponding-author articles','coauthored_articles':'Co-authored journal articles','conference_papers':'Conference papers','patents':'Granted invention patents'}
E=lambda s:escape(str(s),quote=True)

def a(text,url,cls='',external=False):
    return f'<a href="{E(url)}"{f" class=\"{E(cls)}\"" if cls else ""}{" target=\"_blank\" rel=\"noopener noreferrer\"" if external else ""}>{E(text)}</a>'

def names(s):
    return re.sub(r'(Qi, Z\.|Zhuoxu Qi|齐卓旭)',r'<strong>\1</strong>',E(s))

def meta(p):
    return E(p['venue'])+(f'<span class="dot">·</span>{E(p["pubnote"])}' if p.get('pubnote') and p['category']!='patents' else '')

def pagehead(kicker,title,desc=''):
    return f'<div class="page-head"><p class="eyebrow">{E(kicker)}</p><h1>{E(title)}</h1>{f"<p class=\"lede\">{E(desc)}</p>" if desc else ""}</div>'

def sectionhead(title,link=None,kicker=None):
    return f'<div class="section-head"><div>{f"<p class=\"eyebrow\">{E(kicker)}</p>" if kicker else ""}<h2>{E(title)}</h2></div>{a(link[0]+" →",link[1],"text-link") if link else ""}</div>'

def shell(title,path,body,desc='',active=None,kind=''):
    description=desc or P['bio']; canonical=P['url']+path
    nav=''.join(f'<a href="{url}"{" aria-current=\"page\"" if (active or path)==url else ""}>{label}</a>' for label,url in NAV)
    fulltitle=f'{P["name"]} ({P["name_zh"]}) | {P["position"]}' if path=='/' else f'{title} | {P["name"]}'
    schema=''
    if path=='/':
        data={'@context':'https://schema.org','@type':'Person','name':P['name'],'alternateName':P['name_zh'],'jobTitle':P['position'],'affiliation':{'@type':'CollegeOrUniversity','name':P['university']},'url':P['url'],'image':P['url']+P['photo'],'sameAs':[x['url'] for x in P['links']]}
        schema='<script type="application/ld+json">'+json.dumps(data,ensure_ascii=False).replace('</','<\\/')+'</script>'
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{E(fulltitle)}</title><meta name="description" content="{E(description)}"><link rel="canonical" href="{E(canonical)}"><meta property="og:title" content="{E(fulltitle)}"><meta property="og:description" content="{E(description)}"><meta property="og:url" content="{E(canonical)}"><meta property="og:image" content="{E(P['url']+P['photo'])}"><meta name="theme-color" content="#183a39"><link rel="icon" href="/images/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="/assets/site.css">{schema}</head>
<body class="{kind}"><a class="skip" href="#main">Skip to content</a><header class="site-header"><div class="header-inner"><a href="/" class="brand" aria-label="{E(P['name'])} home"><span class="brand-monogram" aria-hidden="true">ZQ</span><span class="brand-text">{E(P['name'])}<small lang="zh-CN">{E(P['name_zh'])}</small></span></a><button class="menu-toggle" type="button" aria-expanded="false" aria-controls="site-nav" hidden>Menu <span aria-hidden="true">☰</span></button><nav class="site-nav" id="site-nav" aria-label="Main navigation">{nav}</nav></div></header>
<main id="main" class="container">{body}</main>
<footer class="site-footer"><div class="footer-inner"><div><strong>{E(P['name'])} <span lang="zh-CN">{E(P['name_zh'])}</span></strong><p>{E(P['position'])} · {E(P['university'])}</p></div><div class="footer-end">{a('Contact','mailto:'+P['email'])} <span>·</span> {a('ORCID',next(x['url'] for x in P['links'] if x['label']=='ORCID'),external=True)}<p>© {E(P['last_updated'][:4])} · Updated {E(P['last_updated'])}</p></div></div></footer><script src="/assets/site.js" defer></script></body></html>'''

def write(path,text):
    out=ROOT/path.lstrip('/')
    if path.endswith('/'): out=out/'index.html'
    out.parent.mkdir(parents=True,exist_ok=True); out.write_text(text,encoding='utf-8')

def publication(p,compact=False):
    cls='pub-entry'+(' compact' if compact else '')
    search=' '.join(str(p.get(k,'')) for k in ('title','authors','venue','authorship','year','theme'))
    primary=p.get('paperurl'); link_label='DOI ↗' if primary and 'doi.org/' in primary else 'Source ↗'
    return f'''<article class="{cls}" data-search="{E(search)}" data-category="{E(p['category'])}" data-year="{p['year']}">
      <div class="pub-date">{p['year']}</div><div class="pub-main"><div class="pub-venue">{meta(p)}</div><h3>{a(p['title'],p['url'])}</h3><p class="pub-authors">{names(p['authors'])}</p><div class="pub-bottom"><span class="role{' role-lead' if p['category']=='lead_articles' else ''}">{E(p['authorship'])}</span>{a(link_label,primary,'pub-link',True) if primary else ''}{a('Details →',p['url'],'pub-link')}</div></div></article>'''

def patent(p):
    return f'''<article class="pub-entry patent-entry"><div class="pub-date">{p['year']}</div><div class="pub-main"><div class="pub-venue">Granted invention patent <span class="dot">·</span> {E(p['grant_date'])}</div><h3 lang="zh-CN">{a(p['title'],p['url'])}</h3><p class="pub-authors" lang="zh-CN">{names(p['authors'])}</p><p class="patent-numbers"><span>{E(p['patent_no'])}</span><span>{E(p['grant_no'])}</span></p><div class="pub-bottom">{a('Details →',p['url'],'pub-link')}</div></div></article>'''

def honor(x,compact=False):
    return f'''<article class="honor-entry"><div class="honor-year">{x['year']}</div><div><p class="eyebrow">{E(x['role'])}</p><h3>{E(x['title'])}</h3><p class="chinese" lang="zh-CN">{E(x['zh'])}</p><p>{E(x['project'])}{f' <span class="chinese" lang="zh-CN">· {E(x["project_zh"])}</span>' if x['project_zh'] else ''}</p>{'' if compact else f'<p class="muted">{E(x["issuer"])} · {E(x["date"])}</p>'}</div></article>'''

def links():
    return a("Email", "mailto:"+P["email"], "profile-link email-profile-link")+''.join(a(x['label']+' ↗',x['url'],'profile-link',True) for x in P['links'])

def theme_card(th,i):
    return f'''<article class="theme-card"><span class="theme-num">0{i}</span><h3>{a(th['title'],'/research/#'+th['id'])}</h3><p>{E(th['description'])}</p><div class="keywords">{' '.join(f'<span>{E(x)}</span>' for x in th['keywords'][:3])}</div><div class="theme-link">{a('Explore research →','/research/#'+th['id'])}</div></article>'''

# Home: concise introduction, selected research, featured articles and recent news.
counts=[(len(LEAD),'First / corresponding-author articles','/publications/#lead'),(len(LEAD)+len(CO),'Journal articles in total','/publications/'),(len(PAT),'Granted invention patents','/patents/'),(len(AWARDS),'Selected honors','/honors/')]
metrics=''.join(f'<a href="{url}" class="metric"><strong>{num}</strong><span>{E(label)}</span></a>' for num,label,url in counts)
hero=f'''<section class="hero"><div class="hero-copy"><p class="eyebrow hero-eyebrow"><span class="status-dot"></span> Urban &amp; rural planning <span class="dot">·</span> Xi’an, China</p><h1>{E(P['name'])} <span lang="zh-CN">{E(P['name_zh'])}</span></h1><div class="hero-role">{E(P['position'])}</div><p class="affiliation">{E(P['department'])}<br>{E(P['school'])} · {E(P['university'])}</p><p class="hero-intro">{E(P["hero_intro"])}</p><div class="hero-actions">{a('Explore my research →','/research/','button primary')}{a('View publications','/publications/','button secondary')}</div></div><aside class="portrait-panel"><img class="portrait" src="{E(P['photo'])}" alt="Portrait of {E(P['name'])}" width="900" height="900"><div class="portrait-info"><strong>{E(P['location'])}</strong><a href="mailto:{E(P['email'])}">{E(P['email'])}</a></div></aside></section>
<div class="profile-links">{links()}</div><section class="metrics" aria-label="Research outputs">{metrics}</section>'''
def news_item(n):
    text=E(n['text'])
    if n.get('link_text') and n.get('url'): text=text.replace(E(n['link_text']),a(n['link_text'],n['url']),1)
    return f'<div class="news-item"><time>{E(n["date"])}</time><p>{text}</p></div>'
about=f'''<section class="section about-section"><div class="about-copy"><p class="eyebrow">Academic background</p><h2>About me</h2><p>{E(P['bio'])}</p><p>{E(P['background'])}</p><details class="chinese-bio"><summary>中文简介</summary><p lang="zh-CN">{E(P['bio_zh'])}</p></details></div><div class="recent"><p class="eyebrow">Recent updates</p><h2>News</h2>{''.join(news_item(n) for n in P['news'])}</div></section>'''
body=hero+about+'<section class="section">'+sectionhead('Research interests',('All research themes','/research/'),'Research agenda')+'<div class="theme-grid">'+''.join(theme_card(th,i) for i,th in enumerate(THEMES,1))+'</div></section><section class="section">'+sectionhead('Selected publications',('All publications','/publications/'),'Research outputs')+'<p class="section-desc">Selected first- and corresponding-author work across urban perception, place attachment, inclusive environments and urban climate.</p><div class="publication-list">'+''.join(publication(BY[s],True) for s in P['featured'])+'</div></section><section class="section">'+sectionhead('Selected honors',('All honors','/honors/'))+''.join(honor(x,True) for x in AWARDS)+'</section>'
write('/',shell('Home','/',body,kind='home'))

# Research: evidence-backed topics with linked publication records.
body=pagehead('Research','Research interests','My work links urban spatial structure with public perception, human–environment relationships and environmental performance, using multi-source data and computational analysis.')
for i,th in enumerate(THEMES,1):
    body+=f'<section class="section research-detail" id="{E(th["id"])}"><div class="research-heading"><span class="theme-num">0{i}</span><div><h2>{E(th["title"])}</h2><p lang="zh-CN" class="chinese">{E(th["zh"])}</p><p class="section-desc">{E(th["description"])}</p><div class="keywords">'+''.join(f'<span>{E(x)}</span>' for x in th['keywords'])+'</div></div></div><h3 class="small-heading">Related publications</h3><div class="publication-list">'+''.join(publication(p,True) for p in PUBS if p.get('theme')==th['id'])+'</div></section>'
body+='<section class="section">'+sectionhead('Research methods')+'<p class="lede">Multi-source spatial data, GIS and spatial analysis, crowdsourced images and text, semantic segmentation, structural equation modelling, explainable machine learning, and natural language processing.</p></section>'
write('/research/',shell('Research','/research/',body))

# Publications: accessible search and year filters, grouped by authorship. Always visible without JS.
body=pagehead('Scholarship','Publications',f'{len(LEAD)} first- or corresponding-author journal articles, {len(CO)} other co-authored journal articles and {len(CONF)} conference papers.')
body+=f'''<div class="pub-toolbar"><div class="jump-links"><a href="#lead">Lead articles <span>{len(LEAD)}</span></a><a href="#coauthored">Co-authored <span>{len(CO)}</span></a><a href="#conference">Conference <span>{len(CONF)}</span></a><a href="/patents/">Patents ↗</a></div><div class="filters" hidden><label class="search-label"><span>Search</span><input id="pub-search" type="search" placeholder="Title, journal or author" autocomplete="off"></label><label><span>Year</span><select id="pub-year"><option value="">All years</option>{''.join(f'<option>{y}</option>' for y in sorted({p['year'] for p in LEAD+CO+CONF},reverse=True))}</select></label><label><span>Authorship</span><select id="pub-role"><option value="">All articles</option><option value="lead_articles">First / corresponding</option><option value="coauthored_articles">Co-authored</option><option value="conference_papers">Conference</option></select></label></div><p class="result-count" role="status" hidden></p></div>'''
for id_,cat,records in [('lead','lead_articles',LEAD),('coauthored','coauthored_articles',CO),('conference','conference_papers',CONF)]:
    body+=f'<section class="section pub-group" id="{id_}"><div class="section-head"><h2>{LABELS[cat]}</h2><span class="section-count">{len(records)} records</span></div><div class="publication-list">'+''.join(publication(p) for p in records)+'</div></section>'
body+='<p class="empty-message" hidden>No matching publications. Try a different title, year or authorship filter.</p><div class="section scholarly-link">'+a('View my Google Scholar profile ↗',P['links'][0]['url'],'text-link',True)+'</div>'
write('/publications/',shell('Publications','/publications/',body))

# Patents and honors.
body=pagehead('Intellectual property','Patents',f'{len(PAT)} granted Chinese invention patents in spatial analysis, urban road data processing, landscape assessment and flood resilience.')+'<section class="publication-list">'+''.join(patent(p) for p in PAT)+'</section>'
write('/patents/',shell('Patents','/patents/',body))
body=pagehead('Recognition','Honors & awards','Selected research and planning-design honors, with individual awards distinguished from team recognition.')+'<section class="honors-list">'+''.join(honor(x) for x in AWARDS)+'</section>'
write('/honors/',shell('Honors','/honors/',body))

# CV (print-friendly, all records).
body=pagehead('Academic profile','Curriculum vitae')+f'''<div class="cv-top"><div><h2>{E(P['name'])} <span lang="zh-CN">{E(P['name_zh'])}</span></h2><p>{E(P['position'])}<br>{E(P['department'])}, {E(P['university'])}<br>{a(P['email'],'mailto:'+P['email'])}</p></div><button class="button secondary print-button" type="button" hidden>Print / Save as PDF</button></div>'''
body+='<section class="section">'+sectionhead('Academic appointment')+f'<div class="timeline-entry"><div class="timeline-date">Current</div><div><strong>{E(P["position"])}</strong><p>{E(P["department"])} · {E(P["university"])}</p></div></div></section>'
body+='<section class="section">'+sectionhead('Education')+''.join(f'<div class="timeline-entry"><div class="timeline-date">{E(x["period"])}</div><div><strong>{E(x["degree"])}</strong><p>{E(x["institution"])}</p>{f"<p class=\"muted\">{E(x["detail"])}</p>" if x["detail"] else ""}</div></div>' for x in P['education'])+'</section>'
body+='<section class="section">'+sectionhead('Research interests')+'<ul class="clean-list">'+''.join(f'<li>{E(th["title"])}</li>' for th in THEMES)+'</ul></section>'
body+='<section class="section">'+sectionhead('Research experience')+'<ul class="clean-list">'+''.join(f'<li>{E(x)}</li>' for x in P['research_experience'])+'</ul></section>'
body+='<section class="section">'+sectionhead('Academic service')+'<p>Journal reviewer for <em>'+', '.join(E(x) for x in P['service'])+'</em>.</p></section>'
body+='<section class="section">'+sectionhead('Honors & awards')+''.join(honor(x,True) for x in AWARDS)+'</section>'
body+='<section class="section">'+sectionhead('Planning & design practice')+''.join(f'<div class="timeline-entry"><div class="timeline-date">{E(x["date"])}</div><div>{E(x["title"])}</div></div>' for x in P['practice'])+'</section>'
body+='<section class="section">'+sectionhead('Publications',('Publication page','/publications/'))
for cat,records in [('lead_articles',LEAD),('coauthored_articles',CO),('conference_papers',CONF)]:
    body+=f'<h3>{LABELS[cat]}</h3><ol class="cv-list">'+''.join(f'<li>{names(p["authors"])} ({p["year"]}). {a(p["title"],p["url"])}. <em>{E(p["venue"])}</em>{", "+E(p["pubnote"]) if p.get("pubnote") else ""}. {a("DOI / source",p["paperurl"],external=True) if p.get("paperurl") else ""}</li>' for p in records)+'</ol>'
body+='</section><section class="section">'+sectionhead('Granted invention patents',('Patent page','/patents/'))+'<ol class="cv-list">'+''.join(f'<li>{names(p["authors"])}. {a(p["title"],p["url"])}. {E(p["patent_no"])}; {E(p["grant_no"])}. Granted {E(p["grant_date"])}.</li>' for p in PAT)+'</ol></section>'
write('/cv/',shell('CV','/cv/',body,kind='cv-page'))

# Detail pages keep all original slugs. Publication title/author/venue are also discoverable via citation meta tags.
for p in PUBS:
    ispat=p['category']=='patents'; back='/patents/' if ispat else '/publications/'; label='Patents' if ispat else 'Publications'
    body=f'<article class="detail-page"><div class="breadcrumb">{a(label,back)} <span> / </span> {p["year"]}</div><p class="eyebrow">{E(p["pubtype"])} <span class="dot">·</span> {E(p["authorship"])}</p><h1>{E(p["title"])}</h1><p class="detail-authors">{names(p["authors"])}</p><p class="detail-meta">{meta(p)} <span class="dot">·</span> {p["year"]}</p>'
    if ispat:
        body+=f'<dl class="detail-facts"><dt>Patent number</dt><dd>{E(p["patent_no"])}</dd><dt>Grant publication number</dt><dd>{E(p["grant_no"])}</dd><dt>Grant date</dt><dd>{E(p["grant_date"])}</dd><dt>Patent holders</dt><dd lang="zh-CN">{E("；".join(p["patent_holders"]))}</dd></dl>'
    elif p.get('paperurl'):
        body+=a('Read at publisher / source ↗',p['paperurl'],'button primary',True)
    body+=f'<section class="section"><h2>{"Overview" if ispat else "Research overview"}</h2><p class="detail-summary">{E(p["summary"])}</p></section>'
    if not ispat:
        body+=f'<section class="section"><h2>Bibliographic reference</h2><p>{names(p["authors"])} ({p["year"]}). {E(p["title"])}. <em>{E(p["venue"])}</em>{", "+E(p["pubnote"]) if p.get("pubnote") else ""}.</p></section>'
    body+=f'<p>{a("← Back to "+label.lower(),back,"text-link")}</p></article>'
    out=shell(p['title'],p['url'],body,p['summary'],active=back)
    if p['category'] in ('lead_articles','coauthored_articles'):
        tags=f'<meta name="citation_title" content="{E(p["title"])}"><meta name="citation_publication_date" content="{E(p["date"])}"><meta name="citation_journal_title" content="{E(p["venue"])}">'
        if p.get('paperurl','').startswith('https://doi.org/'): tags+=f'<meta name="citation_doi" content="{E(p["paperurl"].split("doi.org/",1)[1])}">'
        out=out.replace('</head>',tags+'</head>')
    write(p['url'],out)

# Old public page aliases and custom 404. GitHub Pages handles slashless directory URLs automatically.
for path,target in [('/about/','/'),('/about.html','/'),('/resume/','/cv/'),('/resume.html','/cv/')]:
    write(path,f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Page moved</title><link rel="icon" href="/images/favicon.svg" type="image/svg+xml"><meta http-equiv="refresh" content="0; url={target}"><link rel="canonical" href="{E(P["url"]+target)}"></head><body><p>Page moved. <a href="{target}">Continue</a>.</p></body></html>')
write('/404.html',shell('Page not found','/404.html',pagehead('404','Page not found','This page may have moved. Return to the homepage or explore the publications.')+a('Back to homepage','/','button primary')))
urls=[P['url']+url for _,url in NAV]+[P['url']+p['url'] for p in PUBS]
write('/sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{E(u)}</loc></url>' for u in urls)+'</urlset>')
write('/robots.txt',f'User-agent: *\nAllow: /\nSitemap: {P["url"]}/sitemap.xml\n')
write('/.nojekyll','')
print(f'Built {len(NAV)} main pages, {len(PUBS)} detail pages and 4 legacy aliases.')
