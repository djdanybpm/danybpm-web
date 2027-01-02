#!/usr/bin/env python3
"""Genera la parte SEO estática a partir de data.json.
Ejecutar tras cambiar data.json:  python3 tools/seo_build.py
- Texto de la bio en el HTML (visible sin JavaScript)
- Datos estructurados Schema.org (Person, WebSite, Organization, MusicEvent)
- Redirecciones de las URLs antiguas de WordPress
- sitemap.xml
"""
import json, html, re, datetime, os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=lambda *a: os.path.join(ROOT,*a)
d=json.load(open(P('data.json'),encoding='utf-8'))
today=datetime.date.today().isoformat()
SITE='https://danybpm.com/'

# ---------- Schema.org ----------
bio=d.get('bio',{})
redes=[r['url'] for r in d.get('redes',[]) if r.get('url')]
person={
 "@type":"Person","@id":SITE+"#dany-bpm","name":"Dany BPM",
 "alternateName":["DJ Dany BPM","DanyBPM"],
 "url":SITE,"image":SITE+"images/compartir.jpg",
 "jobTitle":["DJ","Productor musical","Locutor de radio"],
 "description":(bio.get('titular') or '')+". DJ, productor y locutor de Hard Dance, Makina, Remember y Jumpstyle con más de 25 años de trayectoria.",
 "award":"Mejor Productor de Música Electrónica de España 2026 (AEDYP)",
 "knowsAbout":["Hard Dance","Makina","Remember","Jumpstyle","Hardstyle","Producción musical"],
 "nationality":{"@type":"Country","name":"España"},
 "email":"mailto:"+d['artista'].get('email_booking','info@danybpm.com'),
 "sameAs":redes,
 "contactPoint":{"@type":"ContactPoint","contactType":"booking","email":d['artista'].get('email_booking','info@danybpm.com'),"availableLanguage":["es","en"]}
}
label={"@type":"Organization","@id":SITE+"#kitsune-records","name":"Kitsune Records",
 "description":d.get('kitsune',{}).get('texto',''),"url":SITE+"#kitsune","founder":{"@id":SITE+"#dany-bpm"},
 "email":d.get('kitsune',{}).get('email_demos','')}
website={"@type":"WebSite","@id":SITE+"#web","url":SITE,"name":"Dany BPM","inLanguage":"es","about":{"@id":SITE+"#dany-bpm"}}
events=[]
for t in d.get('tour',[]):
    f=t.get('fecha',''); lugar=(t.get('lugar') or '').strip()
    if f<today or not lugar or lugar.lower().startswith('próximamente') or 'tve' in lugar.lower(): continue
    events.append({"@type":"MusicEvent","name":f"Dany BPM · {t.get('evento','')}","startDate":f,
      "eventStatus":"https://schema.org/EventScheduled","eventAttendanceMode":"https://schema.org/OfflineEventAttendanceMode",
      "location":{"@type":"Place","name":lugar,"address":{"@type":"PostalAddress","addressLocality":lugar,"addressCountry":"ES"}},
      "performer":{"@id":SITE+"#dany-bpm"},"image":SITE+"images/compartir.jpg","url":SITE+"#tour",
      "description":f"Dany BPM en directo en {t.get('evento','')} ({lugar})."})
    ev=events[-1]
    if t.get('fin'): ev['endDate']=t['fin']
    if t.get('organizador'): ev['organizer']={"@type":"Organization","name":t['organizador'],**({"url":t['organizador_web']} if t.get('organizador_web') else {})}
    if t.get('entradas'): ev['offers']={"@type":"Offer","url":t['entradas'],"availability":"https://schema.org/InStock",**({"price":str(t['precio']),"priceCurrency":"EUR"} if t.get('precio') else {})}
graph={"@context":"https://schema.org","@graph":[person,website,label]+events}
ld='<script type="application/ld+json">'+json.dumps(graph,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+'</script>'

s=open(P('index.html'),encoding='utf-8').read()
s=re.sub(r'<!--seo-ld-->.*?<!--/seo-ld-->','<!--seo-ld-->'+ld+'<!--/seo-ld-->',s,flags=re.S)
# bio estática (render(d) la sustituye por lo mismo)
tit=html.escape(bio.get('titular',''))
txt=''.join(f'<p>{html.escape(p.strip())}</p>' for p in re.split(r'\n\s*\n',bio.get('texto','')) if p.strip())
s=re.sub(r'<h3 id="bioTit">.*?</h3>',f'<h3 id="bioTit">{tit}</h3>',s,count=1,flags=re.S)
s=re.sub(r'<div class="txt" id="bioTxt">.*?</div>',f'<div class="txt" id="bioTxt">{txt}</div>',s,count=1,flags=re.S)
open(P('index.html'),'w',encoding='utf-8').write(s)

# ---------- redirecciones de WordPress ----------
REDIR={'bio':'#bio','news':'#news','releases':'#music','podcast':'#music','los-40-hard-dance':'#music',
 'los-40-dance-in-sessions':'#music','dany-bpm-sessions':'#music','free-downloads':'#descargas','shop':'#shop',
 'producto/dany-bpm-essentials-sample-pack':'#shop','producto/dany-bpm-sylenth-1-soundbank':'#shop',
 'categoria-producto/samples':'#shop','el-sueno-de-ser-dj':'#shop','dany-bpm-publica-su-libro-el-sueno-de-ser-dj':'#shop',
 'contact':'#contact','dany-bpm-lanza-nuevo-single-me-voy-de-fiesta':'#news',
 'dany-bpm-colabora-con-dj-nano-con-el-hit-last-of-mohicans':'#news'}
TPL='''<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><title>Dany BPM</title>
<link rel="canonical" href="https://danybpm.com/">
<meta http-equiv="refresh" content="0; url=/{h}">
<script>location.replace('/{h}')</script>
</head><body style="background:#070707;color:#fff;font-family:sans-serif;text-align:center;padding:80px">
<p>Esta página se ha movido. <a href="/{h}" style="color:#ffe500">Ir a danybpm.com</a></p>
</body></html>
'''
for path,h in REDIR.items():
    os.makedirs(P(path),exist_ok=True)
    open(P(path,'index.html'),'w',encoding='utf-8').write(TPL.format(h=h))

# ---------- sitemap ----------
open(P('sitemap.xml'),'w',encoding='utf-8').write(f'''<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url><loc>https://danybpm.com/</loc><lastmod>{today}</lastmod></url>
</urlset>
''')
print('OK',len(events),'eventos,',len(REDIR),'redirecciones')
