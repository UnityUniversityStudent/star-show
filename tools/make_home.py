#!/usr/bin/env python3
"""Turns the live Star Show page into the version that runs at its own address.
usage: make_home.py live.html outdir   (needs esbuild on PATH or in ESBUILD, and the parts folder next to tools)
Every swap below must be found the exact number of times, or this stops without writing anything."""
import sys,re,os,json,hashlib,subprocess,pathlib,shutil
here=pathlib.Path(__file__).resolve().parent.parent
live=pathlib.Path(sys.argv[1]).read_text(encoding='utf-8');out=pathlib.Path(sys.argv[2])
esb=os.environ.get('ESBUILD',str(here/'work/node_modules/.bin/esbuild'))
num=max(int(x) for x in re.findall(r'\bbuild (\d+)',live))
def swap(s,pat,new,n=1,what=''):
    r,k=re.subn(pat,lambda m:new,s,flags=re.S)
    if k!=n: sys.exit(f'STOP: "{what or pat[:60]}" found {k} times, expected {n}. The game changed here, so this step needs a look.')
    return r
def esbuild(text,loader):
    p=subprocess.run([esb,'--loader='+loader,'--minify','--charset=utf8','--log-level=error'],input=text.encode(),capture_output=True)
    if p.returncode: sys.exit('STOP: esbuild: '+p.stderr.decode()[:800])
    return p.stdout.decode()
s=live
# 1. the page head: no Claude search line, no outside fonts
s=swap(s,r'<meta name="claude:search"[^>]*>\n?','',1,'search line')
s=swap(s,r'<link href="https://fonts\.googleapis\.com/[^>]*>\n?','',1,'outside fonts')
# 2. nobody's name in the file: names arrive with the save
s=swap(s,r"name:'[^']*',grown:'[^']*',settings:\{","name:'Superstar',grown:'your grown-up',settings:{",1,'starting names')
# 3. one voice: the tablet's own
s=swap(s,r"h\('p',\{class:'muted'\},'Which voice reads to her'\),\s*h\('div',\{class:'seg',role:'group','aria-label':'Which voice reads to her'\},.*?'Claude voice'\)\),",'',1,'voice picker')
s=swap(s,r"kind==='claude'&&ok\?h\('div',\{class:'seg voices'.*?cap\(v\)\)\)\):null,",'',1,'voice names')
s=swap(s,r"kind==='device'\?'The voice built into this device\.'\s*:ok\?'A Claude voice[^']*'\s*:'The Claude voice is not available[^']*'","'The voice built into this device.'",1,'voice note')
# 4. where stars are saved
s=swap(s,r"'Your Claude account can\\u2019t be reached right now\.[^']*'","'Stars save after every answer, on this device.'",1,'save note 1')
s=swap(s,r"'Stars save after every answer, on this device and in your Claude account\.'","'Stars save after every answer, on this device.'",1,'save note 2')
s=swap(s,r"'Your Claude account can\\u2019t be reached\. Try again when it reconnects\.'","'Try again in a moment.'",1,'erase note')
# 5. squeeze the code, which also drops every note to ourselves
m=re.search(r'<style>\n?(.*?)</style>',s,re.S);j=re.search(r'<script>\n?(.*?)</script>',s,re.S)
if len(re.findall(r'<script\b',s))!=1 or len(re.findall(r'<style\b',s))!=1: sys.exit('STOP: expected one style and one script')
faces=''.join(f'@font-face{{font-family:"{f}";font-style:normal;font-weight:{w};font-display:swap;src:url(fonts/{u}) format("woff2")}}' for f,w,u in (('Andika',400,'andika-400.woff2'),('Andika',700,'andika-700.woff2'),('Bagel Fat One',400,'bagel-fat-one.woff2')))
css=esbuild(m.group(1)+(here/'part/home.css').read_text(),'css');game=esbuild(j.group(1),'js')
bid=hashlib.sha256((css+game+''.join(p.read_text() for p in sorted((here/'part').iterdir()) if p.is_file())).encode()).hexdigest()[:10]
def fill(t): return t.replace('@@BUILD@@',bid).replace('@@NUM@@',str(num))
home=esbuild(fill((here/'part/home.js').read_text()),'js')
csp="default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; font-src 'self'; media-src 'self' data: blob:; connect-src 'self'; worker-src 'self'; manifest-src 'self'; base-uri 'none'; form-action 'none'"
head=f'''<meta http-equiv="Content-Security-Policy" content="{csp}">
<meta name="robots" content="noindex,nofollow,noarchive"><meta name="referrer" content="no-referrer">
<meta name="theme-color" content="#1d1440"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="Star Show"><meta name="format-detection" content="telephone=no">
<link rel="manifest" href="manifest.webmanifest"><link rel="icon" href="icons/icon-192.png"><link rel="apple-touch-icon" href="icons/apple-180.png">
'''
page=s[:m.start()]+head+'<style>'+faces+css.strip()+'</style>'+s[m.end():j.start()]+'<script>'+home.strip()+'</script>\n<script>'+game.strip()+'</script>'+s[j.end():]
# 6. last look at the finished page
left=[page[max(0,x.start()-40):x.end()+40] for x in re.finditer(r'claude|googleapis|gstatic',page,re.I)]
left=[x for x in left if not re.search(r'window\.claude|voiceKind|sayClaude|[.,{(!]claude\(|this\.claude|[a-z]\.claude\(|["\'\x60]claude["\'\x60]',x)]
if left: sys.exit('STOP: still in the page: '+' | '.join(left[:6]))
if '\u2014' in page and '\u2014' not in live: sys.exit('STOP: long dash added')
if re.search(r'https?://(?!www\.w3\.org)',page): sys.exit('STOP: outside address: '+re.search(r'https?://(?!www\.w3\.org)\S{0,60}',page).group(0))
(out/'fonts').mkdir(parents=True,exist_ok=True);(out/'icons').mkdir(exist_ok=True)
for a,b in (('andika/files/andika-latin-400-normal','andika-400'),('andika/files/andika-latin-700-normal','andika-700'),('bagel-fat-one/files/bagel-fat-one-latin-400-normal','bagel-fat-one')):
    src=here/'work/node_modules/@fontsource'/(a+'.woff2')
    if src.exists(): shutil.copyfile(src,out/'fonts'/(b+'.woff2'))
(out/'index.html').write_text(page,encoding='utf-8');(out/'sw.js').write_text(fill((here/'part/sw.js').read_text()))
(out/'version.json').write_text(json.dumps({'id':bid,'build':num}));(out/'.nojekyll').write_text('')
(out/'manifest.webmanifest').write_text(json.dumps({'name':'Star Show','short_name':'Star Show','id':'./','start_url':'./','scope':'./','display':'fullscreen','display_override':['fullscreen','standalone'],'background_color':'#1d1440','theme_color':'#1d1440','categories':['education','kids'],'icons':[{'src':'icons/icon-192.png','sizes':'192x192','type':'image/png'},{'src':'icons/icon-512.png','sizes':'512x512','type':'image/png'},{'src':'icons/maskable-512.png','sizes':'512x512','type':'image/png','purpose':'maskable'}]},indent=1))
print(f'build {num}, id {bid}: page {len(page.encode())//1024} KB (was {len(live.encode())//1024} KB)')
