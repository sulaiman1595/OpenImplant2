"""Reading copy of the manuscript: converts the restricted LaTeX of openimplant2.tex to one HTML file with the
equations rendered by KaTeX (loaded from cdnjs) and the figures embedded.  It is NOT a general converter: it knows the
commands this manuscript uses and stops with a message at any other.
usage: python paper/tex2html.py          -> paper/openimplant2.html
"""
import base64
import html
import io
import os
import re
import sys

from PIL import Image

here = os.path.dirname(os.path.abspath(__file__))
src = io.open(os.path.join(here, 'openimplant2.tex'), encoding='utf-8').read()
body = src[src.index('\\begin{document}') + len('\\begin{document}'):src.index('\\end{document}')]
body = body.replace('\\FloatBarrier', '')            # layout only
title = re.search(r'\\title\{(.*)\}\n\\author', src, re.S).group(1)
author = re.search(r'\\author\{(.*)\}\n\\date', src, re.S).group(1)
date = re.search(r'\\date\{(.*)\}', src).group(1)

# ---- numbering: sections, equations, figures, tables, citations
labels, cites = {}, []
sec = sub = eq = fig = tab = 0
for m in re.finditer(r'\\section\{|\\subsection\{|\\begin\{equation\}|\\begin\{align\}|\\begin\{figure\}|\\begin\{table\}', body):
    k = m.group(0)
    if k == '\\section{':
        sec += 1; sub = 0
        lab = re.match(r'[^\n]*?\\label\{([^}]*)\}', body[m.end():])
        if lab:
            labels[lab.group(1)] = str(sec)
    elif k == '\\subsection{':
        sub += 1
        lab = re.match(r'[^\n]*?\\label\{([^}]*)\}', body[m.end():])
        if lab:
            labels[lab.group(1)] = '%d.%d' % (sec, sub)
    elif k in ('\\begin{equation}', '\\begin{align}'):
        end = body.index('\\end{' + k[7:-1] + '}', m.end())
        for lab in re.findall(r'\\label\{([^}]*)\}', body[m.end():end]):
            eq += 1; labels[lab] = str(eq)
    else:
        env = k[7:-1]
        end = body.index('\\end{' + env + '}', m.end())
        lab = re.search(r'\\label\{([^}]*)\}', body[m.end():end]).group(1)
        if env == 'figure':
            fig += 1; labels[lab] = str(fig)
        else:
            tab += 1; labels[lab] = str(tab)
bib = {}
for i, m in enumerate(re.finditer(r'\\bibitem\{([^}]*)\}', body)):
    bib[m.group(1)] = i + 1


def inline(t):
    """text mode -> HTML (math is kept for KaTeX)"""
    out, pos = [], 0
    for m in re.finditer(r'\$[^$]*\$', t):
        out.append(text(t[pos:m.start()])); out.append('\\(' + html.escape(m.group(0)[1:-1]) + '\\)'); pos = m.end()
    out.append(text(t[pos:]))
    return ''.join(out)


def text(t):
    t = html.escape(t, quote=False)
    t = t.replace('``', '\u201c').replace("''", '\u201d').replace('---', '\u2014').replace('--', '\u2013')
    t = t.replace('\\,', '\u2009').replace('~', '\u00a0').replace('\\%', '%').replace('\\AA{}', '\u00c5').replace('\\AA', '\u00c5')
    t = t.replace('\\"o', '\u00f6').replace('\\"a', '\u00e4').replace('\\"u', '\u00fc').replace('{\\o}', '\u00f8').replace("\\_", '_')
    t = re.sub(r'\\cite\{([^}]*)\}', lambda m: '[' + ', '.join('<a href="#ref-%s">%d</a>' % (k.strip(), bib[k.strip()]) for k in m.group(1).split(',')) + ']', t)
    t = re.sub(r'\(\\ref\{([^}]*)\}\)', lambda m: '(<a href="#%s">%s</a>)' % (m.group(1), labels[m.group(1)]), t)
    t = re.sub(r'\\ref\{([^}]*)\}', lambda m: '<a href="#%s">%s</a>' % (m.group(1), labels[m.group(1)]), t)
    for _ in range(3):
        t = re.sub(r'\\textit\{([^{}]*)\}', r'<i>\1</i>', t)
        t = re.sub(r'\\textbf\{([^{}]*)\}', r'<b>\1</b>', t)
        t = re.sub(r'\\texttt\{([^{}]*)\}', r'<code>\1</code>', t)
        t = re.sub(r'\\url\{([^{}]*)\}', r'<span class="url">\1</span>', t)
        t = re.sub(r'\\todo\{([^{}]*)\}', r'<span class="todo">[TO DO: \1]</span>', t)
    t = t.replace('\\noindent', '').replace('\\textit{et al.}', '<i>et al.</i>')
    left = re.findall(r'\\[A-Za-z]+', t)
    if left:
        sys.exit('command not known to tex2html.py: %s in: %s' % (left[0], t[:120]))
    return t


def image(name, width):
    p = os.path.join(here, 'figures', name + '.png')
    im = Image.open(p).convert('RGB')
    w = 1500
    im = im.resize((w, int(im.size[1] * w / im.size[0])), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, 'PNG', optimize=True)
    return '<img alt="" style="width:%s" src="data:image/png;base64,%s">' % (width, base64.b64encode(buf.getvalue()).decode())


def table(block):
    cap = re.search(r'\\caption\{(.*?)\}\n\\label\{([^}]*)\}', block, re.S)
    rows = block[block.index('\\toprule') + 8:block.index('\\bottomrule')].replace('\\midrule', '').strip().split('\\\\')
    h = ['<figure class="tab" id="%s"><figcaption><b>Table %s.</b> %s</figcaption><table>' % (cap.group(2), labels[cap.group(2)], inline(cap.group(1)))]
    for i, r in enumerate(q for q in rows if q.strip()):
        cells = [c.strip() for c in r.strip().split('&')]
        h.append('<tr>' + ''.join(('<th>%s</th>' if i == 0 else '<td>%s</td>') % inline(c) for c in cells) + '</tr>')
    return ''.join(h) + '</table></figure>'


out = []
pos = 0
pat = re.compile(r'\\maketitle|\\begin\{abstract\}(.*?)\\end\{abstract\}|\\section\*?\{([^\n]*)\}|\\subsection\{([^\n]*)\}'
                 r'|\\begin\{(equation|align)\}(.*?)\\end\{\4\}|\\begin\{figure\}.*?\\end\{figure\}|\\begin\{table\}.*?\\end\{table\}'
                 r'|\\begin\{thebibliography\}\{99\}(.*?)\\end\{thebibliography\}', re.S)


def paragraphs(t):
    for p in re.split(r'\n\s*\n', t):
        p = p.strip()
        if p:
            out.append('<p>' + inline(' '.join(p.split())) + '</p>')


sec = sub = 0
for m in pat.finditer(body):
    paragraphs(body[pos:m.start()]); pos = m.end()
    g = m.group(0)
    if g == '\\maketitle':
        out.append('<h1>%s</h1><p class="auth">%s</p><p class="auth">%s</p>' % (inline(title), inline(author), inline(date)))
    elif g.startswith('\\begin{abstract}'):
        out.append('<div class="abs"><b>Abstract.</b> ' + inline(' '.join(m.group(1).split())) + '</div>')
    elif g.startswith('\\section'):
        t = m.group(2); star = g.startswith('\\section*')
        lab = re.search(r'\\label\{([^}]*)\}', g)
        t = re.sub(r'\}\\label\{[^}]*', '', t)
        if not star:
            sec += 1; sub = 0
        out.append('<h2%s>%s%s</h2>' % (' id="%s"' % lab.group(1) if lab else '', '' if star else '%d. ' % sec, inline(t)))
    elif g.startswith('\\subsection'):
        sub += 1
        lab = re.search(r'\\label\{([^}]*)\}', g)
        t = re.sub(r'\}\\label\{[^}]*', '', m.group(3))
        out.append('<h3%s>%d.%d %s</h3>' % (' id="%s"' % lab.group(1) if lab else '', sec, sub, inline(t)))
    elif g.startswith('\\begin{equation}') or g.startswith('\\begin{align}'):
        env, inner = m.group(4), m.group(5)
        ids = re.findall(r'\\label\{([^}]*)\}', inner)
        inner = re.sub(r'\\label\{([^}]*)\}', lambda q: '\\tag{%s}' % labels[q.group(1)], inner)
        if env == 'align':
            inner = '\\begin{aligned}' + re.sub(r'\\tag\{\d+\}', '', inner) + '\\end{aligned}'
            tag = '(%s)\u2013(%s)' % (labels[ids[0]], labels[ids[-1]])
            out.append('<div class="eq" id="%s">%s\\[%s\\]<span class="eqn">%s</span></div>' % (ids[0], ''.join('<a id="%s"></a>' % i for i in ids[1:]), html.escape(inner), tag))
        else:
            out.append('<div class="eq" id="%s">\\[%s\\]</div>' % (ids[0], html.escape(inner)))
    elif g.startswith('\\begin{figure}'):
        name, width = re.search(r'\\includegraphics\[width=([^\]]*)\]\{([^}]*)\}', g).group(2, 1)
        w = '100%' if width == '\\textwidth' else '%d%%' % round(100 * float(width.replace('\\textwidth', '')))
        cap = re.search(r'\\caption\{(.*)\}\n\\label\{([^}]*)\}', g, re.S)
        out.append('<figure id="%s">%s<figcaption><b>Figure %s.</b> %s</figcaption></figure>' % (cap.group(2), image(name, w), labels[cap.group(2)], inline(' '.join(cap.group(1).split()))))
    elif g.startswith('\\begin{table}'):
        out.append(table(g))
    else:
        out.append('<h2>References</h2><ol class="refs">')
        for it in re.split(r'\\bibitem', m.group(6))[1:]:
            k, t = re.match(r'\{([^}]*)\}(.*)', it, re.S).groups()
            out.append('<li id="ref-%s">%s</li>' % (k, inline(' '.join(t.split()))))
        out.append('</ol>')
paragraphs(body[pos:])

page = '''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>OpenImplant 2 Manuscript</title>
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.9/katex.min.css">
<script defer src="https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.9/katex.min.js"></script>
<script defer src="https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.9/contrib/auto-render.min.js"></script>
<style>
:root { --bg:#fbfaf7; --ink:#1b1b1b; --dim:#555; --line:#d8d4cb; --todo:#b3261e; --card:#ffffff; --link:#1f4f9c; }
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) { --bg:#16181c; --ink:#e8e6e1; --dim:#a9a69f; --line:#3a3d44; --todo:#ff8a80; --card:#1e2127; --link:#8ab4ff; } }
:root[data-theme="dark"] { --bg:#16181c; --ink:#e8e6e1; --dim:#a9a69f; --line:#3a3d44; --todo:#ff8a80; --card:#1e2127; --link:#8ab4ff; }
* { box-sizing:border-box; }
body { margin:0; background:var(--bg); color:var(--ink); font:17px/1.55 Georgia, "Times New Roman", serif; }
main { max-width:820px; margin:0 auto; padding:28px 16px 60px; }
h1 { font-size:27px; line-height:1.25; margin:10px 0 14px; text-align:center; }
h2 { font-size:21px; margin:34px 0 8px; } h3 { font-size:18px; margin:24px 0 6px; font-style:italic; font-weight:normal; }
p { margin:0 0 12px; text-align:justify; hyphens:auto; } .auth { text-align:center; color:var(--dim); margin:2px 0; }
.abs { border-top:1px solid var(--line); border-bottom:1px solid var(--line); padding:14px 4px; margin:18px 0 8px; font-size:16px; text-align:justify; }
.eq { position:relative; overflow-x:auto; overflow-y:hidden; margin:4px 0 10px; padding:2px 0; } .eqn { position:absolute; right:0; top:42%; font-size:15px; }
figure { margin:22px 0; padding:12px; background:var(--card); border:1px solid var(--line); border-radius:6px; text-align:center; }
figure img { max-width:100%; height:auto; background:#fff; } figcaption { font-size:15px; text-align:left; margin-top:8px; color:var(--ink); }
figure.tab { overflow-x:auto; } figure.tab figcaption { margin:0 0 8px; }
table { border-collapse:collapse; font-size:15px; margin:0 auto; text-align:left; border-top:2px solid var(--ink); border-bottom:2px solid var(--ink); }
th { border-bottom:1px solid var(--ink); } th, td { padding:5px 12px 5px 4px; vertical-align:top; }
.todo { color:var(--todo); } a { color:var(--link); text-decoration:none; } code, .url { font:14px Consolas, monospace; overflow-wrap:anywhere; }
ol.refs { font-size:15px; padding-left:28px; } ol.refs li { margin-bottom:6px; overflow-wrap:anywhere; }
.note { font:14px/1.45 system-ui, sans-serif; color:var(--dim); border:1px dashed var(--line); padding:8px 12px; border-radius:6px; }
</style></head><body><main>
<div class="note">Reading copy of the draft manuscript, generated from the LaTeX source <code>paper/openimplant2.tex</code>. Red text marks what the authors still have to fill in. Not submitted anywhere.</div>
''' + '\n'.join(out) + '''
</main>
<script>document.addEventListener('DOMContentLoaded', function () { renderMathInElement(document.body, {delimiters: [{left: '\\\\[', right: '\\\\]', display: true}, {left: '\\\\(', right: '\\\\)', display: false}], throwOnError: true}); });</script>
</body></html>
'''
io.open(os.path.join(here, 'openimplant2.html'), 'w', encoding='utf-8', newline='\n').write(page)
print('written openimplant2.html: %d kB; sections %d, equations %d, figures %d, tables %d, references %d' % (len(page) // 1000, sec, eq, fig, tab, len(bib)))
