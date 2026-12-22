"""Piezas en relieve ciego (papel marfil) a partir de arte que ya existe en casa. Solo lee otras carpetas."""
import numpy as np, os
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter as gf
R='C:/Users/aleja/'; D=R+'boda-sofia-y-daniel/'; A=D+'assets/'; DM=R+'boda-diana-laura-y-marco-antonio/assets/'
MARFIL=np.array([251,248,243.])
def emboss(src,out,ancho,k=5.2,relleno=.55):
    im=Image.open(src).convert('RGBA'); e=ancho/im.width; im=im.resize((ancho,int(im.height*e)),Image.LANCZOS)
    p=24; lz=Image.new('RGBA',(im.width+2*p,im.height+2*p)); lz.paste(im,(p,p))
    a=np.asarray(lz).astype(float)/255; al=a[...,3]; lu=(a[...,:3]@[.3,.59,.11])*al+(1-al)*0
    h=relleno*gf(al,2.2)+.75*gf(np.where(al>.5,lu,0),1.1)
    gy,gx=np.gradient(h); d=-(gx+gy)          # luz desde arriba a la izquierda
    d=gf(d,.6)*k
    som=np.clip(-d,0,1)**.85; luz=np.clip(d,0,1)**.85
    # tono sobre tono: sombra calida + luz blanca
    al_o=np.clip(som*.62+luz*.95+gf(al,1)*.10,0,1)
    col=(som[...,None]*.62*np.array([128,104,70])+luz[...,None]*.95*np.array([255,255,255])+(gf(al,1)*.10)[...,None]*np.array([240,230,212]))/np.maximum(al_o,1e-3)[...,None]
    o=np.dstack([np.clip(col,0,255),al_o*255]).astype('uint8')
    Image.fromarray(o,'RGBA').save(out,quality=90,method=6); print(os.path.basename(out),o.shape)
    return Image.fromarray(o,'RGBA')
def papel(im,brillo=1.0,contraste=1.0):
    """lleva un papel blanco/crema a marfil conservando el relieve"""
    g=np.asarray(im.convert('L')).astype(float); base=gf(g,60); r=(g-base)*contraste   # quita la luz desigual
    o=MARFIL*brillo+r[...,None]*np.array([.92,1.0,1.12]); return Image.fromarray(np.clip(o,0,255).astype('uint8'))
env=Image.open(R+'boda-eliud-y-sulem/envelope.png').convert('RGB')   # 768x1377, peonias en relieve
def guarda(im,n,q=84): im.save(D+n,quality=q,method=6); print(n,im.size,os.path.getsize(D+n)//1024,'KB')
abajo=papel(env.crop((0,850,768,1377)),contraste=1.15); arriba=papel(env.crop((0,0,768,262)),contraste=1.15)
# lienzo vertical 1080x1920: flores arriba y abajo, centro despejado
def lienzo(sup,inf,cen=None):
    W,H=1080,1920; L=np.ones((H,W,3))*MARFIL
    def pega(im,y0,al,desde):
        im=im.resize((W,int(im.height*W/im.width)),Image.LANCZOS); a=np.asarray(im).astype(float); h=a.shape[0]
        t=np.linspace(0,1,h); m=(1-t if desde=='sup' else t); m=np.clip(m*1.7,0,1); m=m*m*(3-2*m)
        L[y0:y0+h]=L[y0:y0+h]*(1-m[:,None,None]*al)+a*(m[:,None,None]*al)
    s=sup; pega(s,0,1,'sup'); ih=int(inf.height*W/inf.width); pega(inf,H-ih,1,'inf')
    rng=np.random.default_rng(4); L+=gf(rng.normal(0,1,(H,W)),.8)[...,None]*2.2
    return Image.fromarray(np.clip(L,0,255).astype('uint8'))
F=Image.FLIP_LEFT_RIGHT; V=Image.FLIP_TOP_BOTTOM
os.makedirs(D+'fondos',exist_ok=True)
guarda(lienzo(abajo.transpose(V),abajo),'fondos/portada.webp')
guarda(lienzo(arriba,abajo.transpose(F)),'fondos/relieve-a.webp',80)
guarda(lienzo(abajo.transpose(V).transpose(F),arriba.transpose(V)),'fondos/relieve-b.webp',80)
# sello de oro recortado del sobre S&D
s=Image.open(D+'sobre.jpg').convert('RGB'); a=np.asarray(s).astype(float); w=(a[...,0]-a[...,2]>52)
ys,xs=np.nonzero(w[600:1250,250:830]); x0,x1=np.percentile(xs,[.3,99.7])+250; y0,y1=np.percentile(ys,[.3,99.7])+600
cx,cy,r=(x0+x1)/2,(y0+y1)/2,max(x1-x0,y1-y0)/2+3; print('sello',cx,cy,r)
b=s.crop((int(cx-r),int(cy-r),int(cx+r),int(cy+r))).resize((420,420),Image.LANCZOS); m=Image.new('L',(1680,1680),0); ImageDraw.Draw(m).ellipse((14,14,1666,1666),fill=255)
b.putalpha(m.resize((420,420),Image.LANCZOS)); b.save(A+'sello.webp',quality=90,method=6)
# iconos y ramo en relieve
emboss(DM+'it-misa.webp',A+'ic-ceremonia.webp',330); emboss(DM+'it-fiesta.webp',A+'ic-recepcion.webp',300); emboss(DM+'pa-velacion.webp',A+'ic-velacion.webp',280)
ramo=emboss(DM+'ramo-rosas.webp',A+'ramo-relieve.webp',620)
# noche de bengalas (textura de la plantilla) en azul noche
n=Image.open(R+'boda-eliud-y-sulem/bg-tile.png').convert('RGB'); n=n.crop((0,0,768,1290)); q=np.asarray(n).astype(float)/255
lum=q.max(2,keepdims=True); noche=np.array([16,21,40])/255; o=1-(1-noche)*(1-q*np.array([1,.93,.82])*.92)
guarda(Image.fromarray((np.clip(o,0,1)*255).astype('uint8')),'fondos/bengalas.webp',78)
# lugares (respaldo digno: papel en relieve; al llegar la pieza de Gemini se reemplaza el MISMO archivo)
def placa(n,ic,rec):
    c=rec.resize((900,560),Image.LANCZOS).convert('RGBA'); v=Image.new('RGBA',c.size,(251,248,243,0)); mm=Image.new('L',c.size,0); ImageDraw.Draw(mm).ellipse((190,20,710,540),fill=255); v.putalpha(mm.filter(ImageFilter.GaussianBlur(70))); c.alpha_composite(v)
    i=Image.open(A+ic).convert('RGBA'); i.thumbnail((400,400)); c.alpha_composite(i,((900-i.width)//2,(560-i.height)//2)); c.convert('RGB').save(A+n,quality=88)
placa('parroquia.webp','ic-ceremonia.webp',abajo.crop((0,30,768,508))); placa('salon.webp','ic-recepcion.webp',abajo.transpose(F).crop((0,30,768,508)))
# marcos de galeria (respaldo): papel en relieve + sello
se=Image.open(A+'sello.webp')
for i in range(6):
    b0=[abajo,abajo.transpose(F),abajo.transpose(V),abajo.transpose(V).transpose(F),abajo,abajo.transpose(F)][i]; x=[0,373,90,280,373,0][i]
    c=b0.crop((x,0,x+395,527)).resize((900,1200),Image.LANCZOS).convert('RGBA'); t=se.resize((330,330),Image.LANCZOS)
    sh=Image.new('RGBA',c.size,(60,44,20,0)); q2=Image.new('L',c.size,0); q2.paste(t.getchannel('A'),(293,449)); sh.putalpha(q2.filter(ImageFilter.GaussianBlur(16)).point(lambda v:int(v*.5))); c.alpha_composite(sh); c.alpha_composite(t,(285,435)); c.convert('RGB').save(D+'fotos-cliente/foto-%d.jpg'%(i+1),quality=84)
