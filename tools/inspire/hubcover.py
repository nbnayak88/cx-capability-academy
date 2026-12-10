"""Give stream hub pages (sectoral-case-studies) the landing cover gradient #56C79A -> #E8F8FF with dark text.
Usage: python3 hubcover.py pages...   (idempotent)"""
import re, sys
CSS = ('html{background:#E8F8FF linear-gradient(160deg,#56C79A 0%,#9FE0C4 45%,#E8F8FF 100%) no-repeat!important;min-height:100%}body{background:transparent!important}'
 'header span{color:#0B2A14}.hero{color:#0B2A14}.hero h1{color:#0B2A14;text-shadow:none}.hero h1 *{text-shadow:none}.hero h1 span,.hero h1 em{color:#0E4D2A}'
 '.hero p,.about,.hero details,.hero summary{color:#14361f}'
 '.tags span{background:rgba(255,255,255,.7);border-color:rgba(14,77,42,.25);color:#0B2A14}'
 '.strip,.bonus{background:rgba(255,255,255,.75);border-color:rgba(14,77,42,.18);color:#14361f}'
 '.sla-hq{color:#14361f;border-left-color:#2E9E78}'
 '.sla-verse{background:rgba(255,255,255,.78);color:#14361f}.sla-verse b{color:#0E4D2A}'
 '.sla-soft4,.sla-soft{background:rgba(255,255,255,.78);color:#14361f}.sla-soft4 b,.sla-soft b{color:#1F7A55}'
 'footer{color:#0B2A14}footer a{color:#0E4D2A}')
TAG = '<style id="sla-hub-cover">' + CSS + '</style>'
for p in sys.argv[1:]:
    s = open(p).read(); o = s
    s = re.sub(r'<style id="sla-hub-cover">.*?</style>', '', s, flags=re.S)
    s = s.replace('</head>', TAG + '</head>', 1) if '</head>' in s else s.replace('</body>', TAG + '</body>', 1)
    if s != o: open(p, 'w').write(s); print('changed', p)
