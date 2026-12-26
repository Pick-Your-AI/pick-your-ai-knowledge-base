"""Build the branded copies: Markdown, web page, PDF and Word.

Usage: python3 documents/build/build.py CLONES [group ...]
CLONES holds a checkout of each source repository. Needs pandoc and chromium.
"""
import base64,concurrent.futures,datetime,html,pathlib,posixpath,re,subprocess,sys,tempfile,zipfile
sys.dont_write_bytecode=True
H=pathlib.Path(__file__).resolve().parent; OUT=H.parent
sys.path.insert(0,str(H))
from manifest import DOCS
CL=pathlib.Path(sys.argv[1]).resolve(); only=sys.argv[2:]
TMP=pathlib.Path(tempfile.mkdtemp())
REPOS={p.name for p in CL.iterdir()}|{'internal-discussion','meeting-transcriptions-pipeline'}
GH='https://github.com/Pick-Your-AI/'
def sh(*a,**k): return subprocess.run(a,check=True,capture_output=True,text=True,**k).stdout
def uri(p,m): return f'data:{m};base64,'+base64.b64encode(p.read_bytes()).decode()
B=H/'brand'
fonts=''.join(x for x in re.findall(r'@font-face \{.*?\}\n',(B/'fonts.css').read_text(),re.S) if 'mono-600' not in x).replace('optional','block')
fonts=re.sub(r'url\("([^"]+)"\)',lambda m:f'url("{uri(B/m[1],"font/woff2")}")',fonts)
TOKENS=(B/'tokens.css').read_text(); CSS=(H/'page.css').read_text(); PRINT=(H/'print.css').read_text()
LOGO=uri(B/'lockup-horizontal-on-dark.svg','image/svg+xml'); ICON=uri(B/'favicon.svg','image/svg+xml')
JS=(H/'page.js').read_text(); FIT=(H/'fit.js').read_text()
def refdoc():
    raw=subprocess.run(['pandoc','--print-default-data-file','reference.docx'],check=True,capture_output=True).stdout
    (TMP/'r0').write_bytes(raw); zi=zipfile.ZipFile(TMP/'r0'); zo=zipfile.ZipFile(TMP/'ref.docx','w',zipfile.ZIP_DEFLATED)
    for i in zi.infolist():
        d=zi.read(i)
        if i.filename=='word/styles.xml':
            x=re.sub(r'<w:rFonts [^>]*/>','<w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:cs="Arial" w:eastAsia="Arial"/>',d.decode())
            def st(m):
                s=m[0]; c='13775E' if 'w:styleId="Hyperlink"' in s else '12302E'
                s=re.sub(r'<w:color [^>]*/>',f'<w:color w:val="{c}"/>',s)
                if re.search(r'w:styleId="Heading\d"',s): s=re.sub(r'(<w:rPr>\s*(?:<w:rFonts[^>]*/>)?)',r'\1<w:b/>',s,1)
                return s
            d=re.sub(r'<w:style .*?</w:style>',st,x,flags=re.S).encode()
        zo.writestr(i,d)
    zo.close()
def widen(path,wide):
    """Size Word table columns to their content, and turn the page sideways for wide tables."""
    W=13680 if wide else 9360
    def table(m):
        x=m[0]; rows=[re.findall(r'<w:tc>.*?</w:tc>',r,re.S) for r in re.findall(r'<w:tr[ >].*?</w:tr>',x,re.S)]
        n=max(map(len,rows)); need=[1]*n; want=[1]*n
        for r in rows:
            for k,c in enumerate(r):
                t=html.unescape(' '.join(re.findall(r'<w:t(?: [^>]*)?>(.*?)</w:t>',c,re.S)))
                need[k]=max([need[k]]+[min(len(q),22) for q in re.split(r'[\s/_-]+',t)]); want[k]=max(want[k],min(len(t),240)**.75)
        base=[q*115+200 for q in need]; left=W-sum(base)
        if left>0: ws=[int(b+left*q/sum(want)) for b,q in zip(base,want)]
        else: ws=[int(b*W/sum(base)) for b in base]
        x=re.sub(r'<w:tblW [^>]*/>',f'<w:tblW w:type="dxa" w:w="{W}"/>',x)
        x=re.sub(r'<w:tblLayout [^>]*/>','',x)
        x=re.sub(r'<w:tblGrid>.*?</w:tblGrid>|<w:tblGrid\s*/>','<w:tblGrid>'+''.join(f'<w:gridCol w:w="{q}"/>' for q in ws)+'</w:tblGrid>',x,flags=re.S)
        def row(rm):
            k=-1
            def cell(cm):
                nonlocal k; k+=1; c=re.sub(r'<w:tcW [^>]*/>','',cm[0]); tw=f'<w:tcW w:w="{ws[k]}" w:type="dxa"/>'
                if '<w:tcPr>' in c: return c.replace('<w:tcPr>','<w:tcPr>'+tw,1)
                if re.match(r'<w:tc>\s*<w:tcPr\s*/>',c): return re.sub(r'<w:tcPr\s*/>',f'<w:tcPr>{tw}</w:tcPr>',c,count=1)
                return c.replace('<w:tc>',f'<w:tc><w:tcPr>{tw}</w:tcPr>',1)
            return re.sub(r'<w:tc>.*?</w:tc>',cell,rm[0],flags=re.S)
        return re.sub(r'<w:tr[ >].*?</w:tr>',row,x,flags=re.S)
    p=pathlib.Path(path); tmp=p.with_suffix('.tmp'); zi=zipfile.ZipFile(p); zo=zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED)
    for i in zi.infolist():
        d=zi.read(i)
        if i.filename=='word/document.xml':
            x=re.sub(r'<w:tbl>.*?</w:tbl>',table,d.decode(),flags=re.S)
            if wide:
                sec='<w:sectPr><w:pgSz w:w="15840" w:h="12240" w:orient="landscape"/><w:pgMar w:top="1080" w:right="1080" w:bottom="1080" w:left="1080" w:header="720" w:footer="720" w:gutter="0"/></w:sectPr>'
                x=re.sub(r'<w:sectPr\s*/>|<w:sectPr[ >].*?</w:sectPr>','',x,flags=re.S).replace('</w:body>',sec+'</w:body>')
            d=x.encode()
        zo.writestr(i,d)
    zo.close(); tmp.replace(p)
def absolute(url,repo,path,img=False):
    if re.match(r'^(https?:|mailto:|#|data:)',url): return url
    u,_,frag=url.partition('#'); t=posixpath.normpath(posixpath.join(posixpath.dirname(path),u)) if not u.startswith('/') else u[1:]
    first=t.split('/')[0]
    while first=='..': t=t[3:]; first=t.split('/')[0]
    if first in REPOS and not (CL/repo/first).exists(): repo,t=first,t[len(first)+1:]
    kind='raw' if img else ('tree' if (CL/repo/t).is_dir() else 'blob')
    return GH+f'{repo}/{kind}/main/{t}'+('#'+frag if frag else '')
def one(doc):
    group,name,title,repo,path=doc; src=CL/repo/path
    t=src.read_text(); sha=sh('git','-C',str(CL/repo),'log','-1','--format=%h','--',path).strip()
    if not sha: raise ValueError(f'no committed git history for {repo}/{path}; commit the source file before building')
    # Leave server addresses, hosting account names and host keys out of the copies.
    accts=set(re.findall(r'/home/([a-z0-9]{6,})/public_html\b',t)+re.findall(r'`([a-z0-9]{8,})` (?:@|cPanel)',t))
    t=re.sub(r'\b(?!127\.|10\.|0\.|192\.168\.|192\.0\.2\.|198\.51\.100\.|203\.0\.113\.|172\.(?:1[6-9]|2\d|3[01])\.)(?:\d{1,3}\.){3}\d{1,3}\b(?!\.\d)','[server address]',t)
    t=re.sub(r'SHA256:\S+?(?=`)','[host key]',t)
    for acct in accts: t=re.sub(rf'/home/{acct}\b','~',t); t=re.sub(rf'\b{acct}\b','[hosting account]',t)
    t=re.sub(r'(GODADDY_USER(?:NAME)?`?\s*\|(?:[^`|\n]*\|)?\s*)`[^`]+`',r'\1`[account name]`',t)
    t=re.sub(r'^---\n.*?\n---\n','',t,flags=re.S) if t.startswith('---\n') else t
    fences=re.split(r'(^[ \t]*```.*?^[ \t]*```[^\n]*$|^[ \t]*~~~.*?^[ \t]*~~~[^\n]*$)',t,flags=re.S|re.M)
    for i in range(0,len(fences),2):
        s=re.sub(r'<!--.*?-->','',fences[i],flags=re.S); s=re.sub(r'<script.*?</script>','',s,flags=re.S|re.I)
        s=re.sub(r'(`[^`\n]*`)|<(/?)(?!(?:a|b|i|u|em|strong|code|kbd|sub|sup|br|hr|p|div|span|img|picture|source|details|summary|table|thead|tbody|tr|td|th|ul|ol|li|h[1-6]|pre|blockquote|dl|dt|dd|small|mark|ins|del|s|abbr|figure|figcaption|video|audio|wbr)\b)([A-Za-z][\w.:-]*)>',lambda m:m[1] or f'&lt;{m[2]}{m[3]}&gt;',s)
        s=re.sub(r'(!?)(\[[^\]\n]*\])\(([^)\s]+)((?:\s+"[^"]*")?)\)',lambda m:f'{m[1]}{m[2]}({absolute(m[3].strip("<>"),repo,path,bool(m[1]))}{m[4]})',s)
        s=re.sub(r'^(\[[^\]\n]+\]:\s*)(\S+)',lambda m:m[1]+absolute(m[2],repo,path),s,flags=re.M)
        fences[i]=s
    t=''.join(fences).strip()+'\n'
    t=re.sub(r'^\*\*Branded copies:\*\*.*\n\n?','',t,flags=re.M)
    h=re.match(r'\s*#\s+(.+?)\s*#*\n',t)
    if h: t=t[h.end():]
    title=title or (re.sub(r'[`*]','',h[1]) if h else name.replace('-',' ').capitalize())
    orig=re.sub(r'[`]','',h[1]) if h else ''
    plain=lambda x:re.sub(r'[^a-z0-9]','',x.lower())
    lead=f'From {repo}.'+(f' Original title: {orig}' if orig and plain(orig)!=plain(title) else '')
    if group.startswith('templates/'): t=re.sub(r'^(?![-*+#>|\d\s])(.*:)[ ]*\n(?=\S)',r'\1  \n',t,flags=re.M)
    d=OUT/group/name; d.mkdir(parents=True,exist_ok=True); fn='Pick-Your-AI-'+'-'.join(w[:1].upper()+w[1:] for w in re.sub(r'[^\w -]','',title).replace('-',' ').split()); base=d/fn; url=f'{GH}{repo}/blob/main/{path}'
    note=f'Copy of [{path}]({url}) in `{repo}`, version `{sha}`. The original is the official version.'
    bits=' · '.join(f'[{l}]({fn}.{e})' for l,e in (('PDF','pdf'),('Word','docx'),('web page','html')))
    (d/'README.md').write_text(f'# {title}\n\nDownload: {bits} (download and open in a browser)\n\n*{lead}*\n\n{t}\n---\n\n{note}\n')
    f=TMP/(group.replace('/','_')+'_'+name); f.with_suffix('.md').write_text(t)
    body=sh('pandoc','-f','gfm','-t','html5','--wrap=none','--syntax-highlighting=none',str(f.with_suffix('.md')))
    body=re.sub(r'<(/?)h1\b',r'<\1h2',body)
    body=re.sub(r'<table.*?</table>',lambda m:'<div class="scroll">'+m[0]+'</div>',body,flags=re.S)
    e=html.escape
    def brk(m): return re.sub(r'(<code>)(.*?)(</code>)',lambda c:c[1]+re.sub(r'([._/:@-])(?=[A-Za-z_])',r'\1<wbr>',c[2])+c[3],m[0],flags=re.S)
    body=re.sub(r'<table.*?</table>',brk,body,flags=re.S)
    cols=max([len(re.findall(r'<t[hd][ >]',x)) for x in re.findall(r'<tr.*?</tr>',body,re.S)] or [0]); wide=cols>=5
    foot=f'<footer><div class="wrap"><p>Copy of <a href="{url}">{e(path)}</a> in {e(repo)}, version <code>{sha}</code>. The original is the official version.</p><p>Pick Your AI is a volunteer project that is being set up as a non-profit. <a href="https://pickyour.ai">pickyour.ai</a></p></div></footer>'
    def page(extra='',js='',theme='',switch=''):
        return f'<!DOCTYPE html>\n<html lang="en"{theme}><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Pick Your AI — {e(title)}</title><link rel="icon" href="{ICON}"><style>{TOKENS}</style><style>{fonts}</style><style>{CSS}{extra}</style></head><body><header data-theme="dark"><div class="wrap"><div class="bar"><img src="{LOGO}" alt="Pick Your AI" width="163" height="36">{switch}</div><h1>{e(title)}</h1><p class="lead">{e(lead)}</p></div></header><div class="wrap cols"><nav aria-label="Sections"><ul></ul></nav><main>{body}</main></div>{foot}{js}</body></html>\n'
    base.with_suffix('.html').write_text(page(js=f'<script>{JS}</script>',switch='<button id="theme" type="button">Dark mode</button>'))
    p=f.with_suffix('.html'); p.write_text(page(extra=(PRINT.replace('Letter;','Letter landscape;').replace('183mm','246mm') if wide else PRINT).replace('TITLE',title.replace('"',"'")),theme=' data-theme="light"',js=f'<script>{FIT}</script>'))
    sh('chromium','--headless','--disable-gpu','--no-sandbox','--no-pdf-header-footer',f'--user-data-dir={f}-chrome','--virtual-time-budget=5000',f'--print-to-pdf={base}.pdf',f'file://{p}')
    w=f.with_suffix('.docx.md'); w.write_text(f'![Pick Your AI](lockup-horizontal-on-light-256.png){{width=1.9in}}\n\n# {title}\n\n*{lead}*\n\n{t}\n\n---\n\n{note}\n')
    sh('pandoc','-f','gfm+attributes','-t','docx','--syntax-highlighting=none',f'--reference-doc={TMP}/ref.docx',f'--resource-path={B}','-o',f'{base}.docx',str(w))
    widen(f'{base}.docx',wide)
    return group,name,title,repo,path,fn
def main():
    refdoc(); todo=[d for d in DOCS if not only or any(d[0].startswith(o) for o in only)]
    with concurrent.futures.ThreadPoolExecutor(6) as ex:
        fs={ex.submit(one,d):d for d in todo}; done={}; bad=[]
        for f in concurrent.futures.as_completed(fs):
            try: r=f.result(); done[(r[0],r[1])]=r
            except Exception as x: bad.append(fs[f]); print('FAILED',fs[f],getattr(x,'stderr',x))
    if not only:
        out=['# Documents','','Branded copies of Pick Your AI\'s standard documents. Each original stays in its own repository and is the official version.','']
        last=None
        order=list(dict.fromkeys(d[0] for d in DOCS))
        for d in sorted(DOCS,key=lambda d:order.index(d[0])):
            r=done.get((d[0],d[1]))
            if not r: continue
            if r[0]!=last:
                last=r[0]; g=last.replace('templates/','Templates: ').replace('-',' '); g=g[0].upper()+g[1:]
                out+=['',f'## {g}','','| Document | Formats | Original |','| --- | --- | --- |']
            b=f'{r[0]}/{r[1]}/{r[5]}'; out.append(f'| {r[2]} | [Read]({r[0]}/{r[1]}/README.md) · [PDF]({b}.pdf) · [Word]({b}.docx) · [Web page]({b}.html) | [{r[3]}]({GH}{r[3]}/blob/main/{r[4]}) |')
        out+=['','To rebuild after an original changes, see [build](build/README.md).','']
        (OUT/'README.md').write_text(re.sub(r'\n{3,}','\n\n','\n'.join(out)))
    print(len(done),'built',len(bad),'failed')
main()
