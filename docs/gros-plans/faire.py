"""Compose les huit visuels de l'accueil à partir des vraies captures de docs/. À relancer quand elles changent.
Il faut google-chrome et opencv-python-headless. Si une fenêtre a bougé dans une capture, ajuster son cadrage ci-dessous."""
import cv2,glob,os,subprocess,tempfile
D=os.path.abspath(os.path.dirname(__file__)+'/../..')+'/'
os.chdir(tempfile.mkdtemp());F=sorted(glob.glob(D+'bureau/partage/fonts/truetype/**/*.ttf',recursive=True))
def coupe(n,s,x,y,w,h):
    im=cv2.imread(f'{D}docs/{s}.png')
    if s=='a-propos': im[380:425,625:675]=im[380:425,570:620]  # curseur de la souris
    im=im[y:y+h,x:x+w]
    k=max(2,round(1900/w)); cv2.imwrite(f'{n}.png',cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_LANCZOS4))
coupe('windows','windows',0,171,606,584); coupe('plume','plume',0,64,600,579); coupe('belgique','favoris',0,29,490,473)
coupe('clair','fichiers',187,90,560,541); coupe('sombre','sombre',187,90,560,541)
coupe('duo','pixel-duo',44,305,800,165); coupe('cle','menu-cle',170,8,510,492); coupe('aide','a-propos',240,170,540,522)
coupe('bureau','bureau',410,0,800,800)
V=[ # nom, mode, titre, phrase, reperes
('1-pixel-os','nuit','Votre PC mérite une seconde vie.','Pixel OS est un système complet, comme Windows. Gratuit, en français, et fait pour les PC que Windows 11 refuse.','bureau'),
('2-reperes','jour','Vous avez déjà vos repères.','Menu, barre, icônes : tout est à sa place. Façon Windows ou façon Mac, vous choisissez.','windows'),
('3-documents','nuit','Vos documents Word s’ouvrent ici.','Plume est déjà installé. Sans abonnement, sans compte, et même sans Internet.','plume'),
('4-belgique','jour','La Belgique à portée de clic.','Impôts, pension, santé, banque : 47 sites utiles déjà rangés dans vos favoris.','belgique'),
('5-clair-sombre','nuit','Clair le jour. Sombre le soir.','Un seul clic, et tout le bureau change pour reposer vos yeux.','duo-teinte'),
('6-pixel-duo','jour','Gardez Windows à côté.','Pixel Duo installe Pixel OS sans clé USB. Vous choisissez la place, puis le système à chaque démarrage.','duo'),
('7-essayer','nuit','Essayez avant d’installer.','Démarrez depuis une clé USB et découvrez Pixel OS. Votre ordinateur n’est pas modifié.','cle'),
('8-aide','jour','Une équipe belge pour vous aider.','L’ASBL Pixel’s est à Boussu. Ses coordonnées sont dans votre ordinateur, à un clic.','aide')]
css=''.join(f'@font-face{{font-family:X;src:url("file://{f}");font-weight:{p}}}' for f in F for m,p in (('Regular',400),('Medium',500),('SemiBold',600),('Bold',700)) if f.endswith(m+'.ttf'))+f'''*{{box-sizing:border-box;margin:0}}body{{width:1600px;height:1000px;overflow:hidden;position:relative;font-family:X}}
.nuit{{background:radial-gradient(circle at 78% 45%,#1d3a40 0,#10171d 55%,#0a0e12 100%);color:#fff}}.jour{{background:radial-gradient(circle at 78% 45%,#fff 0,#eef2f5 60%,#e2e8ed 100%);color:#10171d}}
.logo{{position:absolute;left:90px;top:80px;display:flex;align-items:center;gap:16px;font-size:36px;font-weight:700}}.logo svg,.logo img{{height:46px}}
.t{{position:absolute;left:90px;top:225px;width:590px}}h1{{font-size:88px;line-height:1.02;font-weight:700;letter-spacing:-2px;text-wrap:balance}}
i{{display:block;width:22px;height:22px;background:#00E0BB;border-radius:4px;margin:38px 0 30px}}p{{font-size:40px;line-height:1.32;font-weight:400;opacity:.9}}
.e{{position:absolute;left:750px;top:105px;width:930px;height:897px;border-radius:26px 0 0 0;overflow:hidden;box-shadow:0 40px 110px rgba(0,0,0,.42),0 0 0 1px rgba(255,255,255,.12)}}.jour .e{{box-shadow:0 40px 100px rgba(16,40,50,.28),0 0 0 1px rgba(16,40,50,.10)}}
.e img{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}}.b{{clip-path:polygon(62% 0,100% 0,100% 100%,38% 100%)}}
.heros .e{{top:150px;width:850px;height:850px}}.large .t{{top:185px;width:1420px}}.large p{{width:1200px}}.large i{{margin:28px 0 22px}}.large .e{{left:90px;top:620px;width:1420px;height:293px;border-radius:26px}}'''
for n,m,ti,ph,im in V:
    l='symbole-clair' if m=='nuit' else 'symbole'
    img='<img src="clair.png"><img class="b" src="sombre.png">' if im=='duo-teinte' else f'<img src="{im}.png">'
    open('p.html','w').write(f'<meta charset=utf8><style>{css}</style><body class="{m} { {"duo":"large","bureau":"heros"}.get(im,"") }"><div class=logo><img src="{D}bureau/partage/pixel-os/{l}.svg">Pixel OS</div><div class=t><h1>{ti}</h1><i></i><p>{ph.replace(' :',chr(160)+':')}</p></div><div class=e>{img}</div>')
    subprocess.run(['google-chrome','--headless','--no-sandbox','--disable-gpu','--allow-file-access-from-files','--hide-scrollbars','--force-device-scale-factor=2','--window-size=1600,1000',f'--screenshot={n}.png','file://'+os.path.abspath('p.html')],stderr=subprocess.DEVNULL,check=True)
    cv2.imwrite(f'{D}docs/gros-plans/{n}.jpg',cv2.imread(f'{n}.png'),[cv2.IMWRITE_JPEG_QUALITY,90,cv2.IMWRITE_JPEG_PROGRESSIVE,1,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
