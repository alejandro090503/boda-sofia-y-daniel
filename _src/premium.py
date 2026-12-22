"""Rediseño 22-dic: papeleria en relieve. Correr UNA vez sobre el index de cd1dc3b."""
import re,shutil
D='C:/Users/aleja/boda-sofia-y-daniel/'; P=D+'index.html'; s=open(P,encoding='utf8').read()
assert 'PAPELERIA EN RELIEVE' not in s
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
shutil.copy('C:/Users/aleja/boda-karen-y-david/liverpool-logo.svg',D+'assets/liverpool-logo.svg')
# fuentes de la plantilla elegida
s=re.sub(r'<link href="https://fonts\.googleapis\.com/css2[^>]*>','<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,500;0,600;1,500;1,600&family=Cormorant+Garamond:ital,wght@0,500;0,600;0,700;1,500;1,600&family=Pinyon+Script&display=swap" rel="stylesheet">',s,1)
s=s.replace("'Great Vibes',cursive","'Pinyon Script',cursive")
# paleta: azul noche en lugar del cafe
i=s.index(':root{'); j=s.index('}',i); r=s[i:j]
for k,v in {'accent-deep':'#1B2342','night':'#10152A','ink-text':'#232838','ink-soft':'#4E5263','surface':'#F6F0E5'}.items(): r=re.sub(r'--%s:#[0-9A-Fa-f]{6}'%k,'--%s:%s'%(k,v),r)
s=s[:i]+r+s[j:]
s=s.replace('rgba(107,83,47','rgba(27,35,66').replace('#6B532F','#1B2342')
# secciones
s=re.sub(r'\s*<div class="ink-bg[^>]*><i></i></div>','',s); s=s.replace(' on-ink"','"').replace('class="on-ink"','')
def sec(i):
    m=re.search(r'<section id="%s".*?</section>'%i,s,re.S); return m.group(0)
S={k:sec(k) for k in 'hero fecha countdown location calendar itinerary dresscode gifts album gallery family rsvp'.split()}
def en(k,a,b):
    assert S[k].count(a)==1,(k,S[k].count(a),a[:70]); S[k]=S[k].replace(a,b)
def rel(k,c):
    S[k]=re.sub(r'(<section[^>]*>)',lambda m:m.group(1)+'\n  <div class="rel %s" aria-hidden="true"></div>'%c,S[k],count=1)
S['hero']='''<section id="hero">
  <div class="hero-bg" id="heroBg"><i class="hero-papel"></i><i class="hero-luz"></i></div>
  <div class="hero-marco" aria-hidden="true"></div>
  <div class="hero-cnt" id="hCnt">
    <img class="hero-sello" src="assets/sello.webp" alt="Sello de oro con las iniciales S&amp;D" width="420" height="420">
    <p class="hero-eyebrow">Nuestra boda</p>
    <h1 class="hero-names"><span>Sofia Sarai</span><span class="amp">&amp;</span><span>Daniel</span></h1>
    <div class="sd-polvo" aria-hidden="true"><i class="sd-flare"></i><i class="sd-horizonte"></i><canvas class="sd-dust"></canvas></div>
    <p class="hero-meta">13 · Marzo · 2027<span>Zapopan, Jalisco</span></p>
  </div>
  <div class="h-scroll" id="hScroll"><span>Desliza</span></div>
</section>'''
btn=re.search(r'<a href="https://calendar\.google.*?</a>',S['calendar'],re.S).group(0).replace('btn btn-ghost','btn btn-claro')
S['countdown']='''<section id="countdown">
  <div class="cd-placa">
    <div class="cd-noche" aria-hidden="true"><i></i><i></i></div>
'''+S['countdown'].split('>',1)[1].rsplit('</section>',1)[0].strip('\n')+'\n  '+btn+'\n  </div>\n</section>'
for k,a,b in [('countdown','Cuenta regresiva</h2>','Cuenta <em>regresiva</em></h2>'),('family','Nuestras familias</h2>','Nuestras <em>familias</em></h2>'),('album','Álbum de fotos</h2>','Álbum <em>de</em> fotos</h2>'),('dresscode','Código de vestimenta</h2>','Código <em>de</em> vestimenta</h2>'),('gifts','Mesa de regalos</h2>','Mesa <em>de</em> regalos</h2>'),('gallery','Nuestra historia</h2>','Nuestra <em>historia</em></h2>'),('rsvp','¿Nos acompañas?</h2>','¿Nos <em>acompañas?</em></h2>'),('location','Ubicación</h2>','Ceremonia <em>&amp;</em> recepción</h2>')]: en(k,a,b)
# lugares: lamina ilustrada en lugar de icono
pins=iter(['<div class="loc-lam"><img src="assets/parroquia.webp" alt="" width="900" height="560"></div>','<div class="loc-lam"><img src="assets/salon.webp" alt="" width="900" height="560"></div>'])
S['location']=re.sub(r'<div class="loc-pin".*?</svg></div>',lambda m:next(pins),S['location'],flags=re.S)
ic=iter(['ic-ceremonia','ic-recepcion'])
S['itinerary']=re.sub(r'<div class="it-ico">.*?</svg></div>',lambda m:'<div class="it-ico"><img src="assets/%s.webp" alt=""></div>'%next(ic),S['itinerary'],flags=re.S)
S['dresscode']=re.sub(r'<p class="dc3-type[^>]*>Por confirmar</p>','<p class="dc3-pronto">Muy pronto te compartiremos aquí el código de vestimenta y los colores sugeridos.</p>',S['dresscode'])
S['dresscode'],n=re.subn(r'\s*<div class="dc3-adults.*?</div>','',S['dresscode'],flags=re.S); assert n==1
# regalos: solo Liverpool (lluvia_sobres=false)
a=S['gifts'].index('<!-- Lluvia de sobres -->'); S['gifts']=S['gifts'][:a].rstrip()+'\n  </div>\n</section>'
S['gifts'],n=re.subn(r'<svg class="env-amazon-ico".*?</svg>\s*<p class="env-amazon-name">Liverpool</p>','<img class="lvp" src="assets/liverpool-logo.svg" alt="Liverpool">',S['gifts'],flags=re.S); assert n==1
en('gallery','Nuestros momentos','Un adelanto de'); S['gallery']=re.sub(r'(<p class="g3d-hint">)','<p class="gal-pronto">Aquí vivirán nuestras fotos favoritas.</p>\n  \\1',S['gallery'])
en('family','<span class="fam-role">Padrinos de velación</span>','<img class="fam-pieza" src="assets/ic-velacion.webp" alt="">\n      <span class="fam-role">Padrinos de velación</span>')
S['family']=S['family'].replace(' levitate','')
S['location']=S['location'].replace('loc-float levitate','loc-float')
S['rsvp'],n=re.subn(r'<p class="rv-adults">.*?</p>\n','',S['rsvp'],flags=re.S); assert n==1
S['rsvp']=re.sub(r'<p class="rv-dl">.*?</p>','<p class="rv-dl">Muy pronto te compartiremos la fecha límite para confirmar.</p>',S['rsvp'])
en('rsvp','<div class="rv-toggle"','<p class="rv-preg">¿Nos acompañarás?</p>\n    <div class="rv-toggle"'); en('rsvp','>Asistiré<','>Con gusto asistiré<'); en('rsvp','>No podré asistir<','>Lamentablemente no podré asistir<')
rel('fecha','r-ramo'); rel('family','r-a'); rel('itinerary','r-b'); rel('gifts','r-a'); rel('rsvp','r-b')
a=s.index('<!-- ═══════════ 1. HERO'); b=s.index('<!-- ═══════════ FOOTER')
s=s[:a]+'\n\n'.join(S[k] for k in 'hero fecha family location countdown itinerary dresscode gallery gifts album rsvp'.split())+'\n\n'+s[b:]
rep('<footer id="footer">','<footer id="footer">\n  <div class="ft-noche" aria-hidden="true"><i></i><i></i></div>')
# menu en el orden nuevo
s=re.sub(r'(<ul class="menu-list" id="menuList">).*?(</ul>)',lambda m:m.group(1)+''.join('\n    <li><a href="#%s">%s</a></li>'%x for x in [('fecha','Invitación'),('family','Familias'),('location','Ubicación'),('itinerary','Itinerario'),('dresscode','Vestimenta'),('gallery','Galería'),('gifts','Regalos'),('album','Álbum'),('rsvp','Confirmar')])+'\n  '+m.group(2),s,flags=re.S)
# JS: fuera medallitas, esquinas, particulas globales y fundidos turbios
for f in ('initSectionFades();','addSectionMedals();','addCorners();','initGlobalParticles();'): rep('\n  '+f,'')
rep("  if (window.initEnvRain) initEnvRain();\n",'')
s=re.sub(r"\n  reveal\('#calendar[^\n]*",'',s)
s=re.sub(r"(section > \.g3d-eyebrow, )",r"\1.cd-placa > .lbl, ",s)
s=re.sub(r'<meta name="theme-color" content="[^"]*">','<meta name="theme-color" content="#FBF8F3">',s)
CSS=open(D+'_src/premium.css',encoding='utf8').read()
rep('\n  </style>','\n'+CSS+'\n  </style>')
open(P,'w',encoding='utf8').write(s); print('ok',len(s))
