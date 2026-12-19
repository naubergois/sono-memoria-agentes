#!/usr/bin/env python3
"""Build an HTML review version of paper/main.tex (elsarticle) without LaTeX.

Reads main.tex, references.bib, highlights.txt and figures/*.png and writes
paper/review/main_review.html. Only the Python standard library is used.
The HTML is then printed to paper/main_review.pdf with headless Chrome:
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless --disable-gpu \
     --no-pdf-header-footer --print-to-pdf=main_review.pdf review/main_review.html
"""
import base64, html, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = open(os.path.join(HERE, "main.tex"), encoding="utf-8").read()
BIB = open(os.path.join(HERE, "references.bib"), encoding="utf-8").read()
OUT = os.path.join(HERE, "review")
os.makedirs(OUT, exist_ok=True)

def parse_bib(text):
    entries = {}
    for m in re.finditer(r"@(\w+)\s*\{", text):
        i = m.end(); depth = 1; j = i
        while depth and j < len(text):
            if text[j] == "{": depth += 1
            elif text[j] == "}": depth -= 1
            j += 1
        body = text[i:j-1]
        key, _, rest = body.partition(",")
        fields = {}
        k = 0
        while True:
            fm = re.compile(r"(\w+)\s*=\s*").search(rest, k)
            if not fm: break
            name = fm.group(1).lower(); p = fm.end()
            if rest[p] == "{":
                d = 1; q = p + 1
                while d:
                    if rest[q] == "{": d += 1
                    elif rest[q] == "}": d -= 1
                    q += 1
                val = rest[p+1:q-1]
            elif rest[p] == '"':
                q = rest.index('"', p + 1); val = rest[p+1:q]
            else:
                q = p
                while q < len(rest) and rest[q] not in ",\n": q += 1
                val = rest[p:q]
            fields[name] = re.sub(r"\s+", " ", val).strip()
            k = q
        entries[key.strip()] = {"type": m.group(1).lower(), **fields}
    return entries

BIBE = parse_bib(BIB)

ACCENTS = {r"\'a": "á", r"\'e": "é", r"\'i": "í", r"\'o": "ó", r"\'u": "ú",
           r'\"a': "ä", r'\"o': "ö", r'\"u': "ü", r"\~a": "ã", r"\~o": "õ", r"\u{g}": "ğ", r"\"a": "ä", r"\"u": "ü", r"\`e": "è"}

def detex_plain(s):
    s = s.replace(r"{\c{c}}", "ç").replace(r"\c{c}", "ç")
    for k, v in ACCENTS.items():
        s = s.replace("{" + k + "}", v).replace(k, v)
    s = s.replace("--", "–").replace("{", "").replace("}", "")
    s = s.replace(r"\&", "&").replace(r"\%", "%").replace(r"\_", "_")
    return s

def fmt_authors(a):
    names = [n.strip() for n in re.split(r"\s+and\s+", a)]
    out = []
    for n in names:
        if "," in n:
            last, first = [x.strip() for x in n.split(",", 1)]
            ini = " ".join("-".join(q[0] + "." for q in p.split("-") if q) for p in first.split())
            out.append("%s %s" % (ini, last))
        else:
            out.append(n)
    if len(out) > 8:
        return detex_plain(", ".join(out[:6]) + ", et al.")
    if len(out) > 1:
        return detex_plain(", ".join(out[:-1]) + " and " + out[-1])
    return detex_plain(out[0])

def fmt_ref(e):
    t = e["type"]
    s = html.escape(fmt_authors(e.get("author", ""))) + ", "
    s += html.escape(detex_plain(e.get("title", "")).rstrip(".")) + ", "
    if t == "inproceedings":
        s += "in: <i>" + html.escape(detex_plain(e.get("booktitle", ""))) + "</i>"
        if e.get("pages"): s += ", pp. " + e["pages"].replace("--", "–")
        s += ", " + e.get("year", "") + "."
    elif t == "article":
        s += "<i>" + html.escape(detex_plain(e.get("journal", ""))) + "</i>"
        if e.get("volume"): s += " " + e["volume"]
        if e.get("number"): s += " (" + e["number"] + ")"
        if e.get("pages"): s += ", " + e["pages"].replace("--", "–")
        s += " (" + e.get("year", "") + ")."
    else:
        hp = e.get("howpublished", "")
        s += html.escape(detex_plain(hp)) + (", " if hp else "") + e.get("year", "") + "."
    if e.get("doi"):
        s += ' doi: <a href="https://doi.org/%s">%s</a>.' % (e["doi"], html.escape(e["doi"]))
    return s


body_start = TEX.index(r"\begin{document}")
src = TEX[body_start:]
src = re.sub(r"(?<!\\)%.*", "", src)

cite_num, order = {}, []
for m in re.finditer(r"\\cite[a-z]*\*?(?:\[[^\]]*\])*\{([^}]*)\}", src):
    for k in m.group(1).split(","):
        k = k.strip()
        if k not in cite_num:
            order.append(k); cite_num[k] = len(order)

labels = {}
sec = sub = 0
fig_n = tab_n = eq_n = 0
pending = None
for m in re.finditer(r"\\(section\*?|subsection|begin\{figure\}|begin\{table\}|begin\{equation\})|\\label\{([^}]*)\}", src):
    if m.group(2):
        labels[m.group(2)] = pending
        continue
    tok = m.group(1)
    if tok == "section":
        sec += 1; sub = 0; pending = str(sec)
    elif tok == "section*":
        pending = ""
    elif tok == "subsection":
        sub += 1; pending = "%d.%d" % (sec, sub)
    elif tok == "begin{figure}":
        fig_n += 1; pending = str(fig_n)
    elif tok == "begin{table}":
        tab_n += 1; pending = str(tab_n)
    elif tok == "begin{equation}":
        eq_n += 1; pending = str(eq_n)


def grab_braced(s, i):
    d = 1; j = i + 1
    while d:
        if s[j] == "{": d += 1
        elif s[j] == "}": d -= 1
        j += 1
    return s[i+1:j-1], j

GREEK = {r"\rho": "ρ", r"\pm": "±", r"\ge": "≥", r"\le": "≤", r"\cdot": "·", r"\times": "×"}

def math_html(s):
    s = s.strip()
    s = s.replace(r"\mathcal{M}", "\x01M\x02")
    s = s.replace(r"\lfloor", "⌊").replace(r"\rfloor", "⌋").replace(r"\langle", "⟨").replace(r"\rangle", "⟩")
    s = s.replace(r"\,", "\u2009").replace(r"\ ", " ")
    for k, v in GREEK.items():
        s = s.replace(k, v)
    s = s.replace(r"\mathrm{", r"\text{")
    out = []
    buf = ""
    def flush():
        nonlocal buf
        if buf:
            out.append("<i>" + html.escape(buf) + "</i>"); buf = ""
    i = 0
    while i < len(s):
        c = s[i]
        if s.startswith(r"\text{", i):
            flush()
            content, j = grab_braced(s, i + 5)
            out.append('<span class="up">' + html.escape(content) + "</span>")
            i = j
            continue
        if c in "_^":
            flush()
            i += 1
            up = False
            if s.startswith(r"\text{", i):
                content, j = grab_braced(s, i + 5); i = j; up = True
            elif s[i] == "{":
                content, j = grab_braced(s, i); i = j
            else:
                content = s[i]; i += 1
            tag = "sub" if c == "_" else "sup"
            inner = math_html(content).replace("<i>", "").replace("</i>", "")
            if up:
                inner = '<span class="up">' + inner + "</span>"
            out.append("<%s>%s</%s>" % (tag, inner, tag))
            continue
        if c == "\\":
            mm = re.match(r"\\([a-zA-Z]+)", s[i:])
            if mm:
                buf += mm.group(1); i += len(mm.group(0)); continue
            buf += s[i+1]; i += 2; continue
        if c == "\x01":
            flush(); out.append('<span class="cal">'); i += 1; continue
        if c == "\x02":
            flush(); out.append("</span>"); i += 1; continue
        buf += c; i += 1
    flush()
    return "".join(out).replace("<i></i>", "")


def cite_html(m):
    keys = [k.strip() for k in m.group(1).split(",")]
    nums = [cite_num[k] for k in keys]
    return '<span class="cite">[' + ", ".join('<a href="#ref%d">%d</a>' % (n, n) for n in nums) + "]</span>"

def ref_html(m):
    lab = m.group(1)
    return '<a href="#%s">%s</a>' % (lab.replace(":", "-"), labels.get(lab) or "?")

def inline(s):
    stash = []
    def keep(x):
        stash.append(x); return "\x00%d\x00" % (len(stash) - 1)
    s = s.replace(r"\NA{}", "not answerable").replace(r"\NA", "not answerable")
    s = s.replace(r"\$", "\x03").replace(r"\%", "\x04")
    s = re.sub(r"\$([^$]+)\$", lambda m: keep(math_html(m.group(1))), s)
    s = re.sub(r"\\texttt\{([^{}]*)\}", lambda m: keep("<code>" + html.escape(m.group(1).replace(r"\_", "_")) + "</code>"), s)
    s = html.escape(s, quote=False)
    s = re.sub(r"\\cite[a-z]*\*?(?:\[[^\]]*\])*\{([^}]*)\}", lambda m: keep(cite_html(m)), s)
    s = re.sub(r"\\(?:ref|eqref)\{([^}]*)\}", lambda m: keep(ref_html(m)), s)
    for _ in range(3):
        s = re.sub(r"\\textbf\{([^{}]*)\}", r"<b>\1</b>", s)
        s = re.sub(r"\\emph\{([^{}]*)\}", r"<i>\1</i>", s)
        s = re.sub(r"\\text\{([^{}]*)\}", r"\1", s)
    s = s.replace(r"{\c{c}}", "ç").replace(r"\c{c}", "ç")
    s = s.replace("{,}", ",").replace(r"\$", "$").replace(r"\ ", " ")
    s = s.replace(r"\$", "$").replace("{,}", ",")
    s = s.replace("\x03", "$").replace("\x04", "%")
    s = s.replace(r"\%", "%").replace(r"\&", "&amp;").replace(r"\_", "_").replace(r"\#", "#")
    for k, v in ACCENTS.items():
        s = s.replace(k, v)
    s = s.replace("---", "—").replace("--", "–")
    s = s.replace("~", "\u00a0").replace(r"\,", "\u2009")
    s = s.replace(chr(96) * 2, "“").replace("''", "”")
    s = s.replace(r"\\", "<br>")
    s = re.sub(r"\\label\{[^}]*\}", "", s)
    s = s.replace(r"\noindent", "")
    for _ in range(4):
        s = re.sub(r"\x00(\d+)\x00", lambda m: stash[int(m.group(1))], s)
    return s


def env(s, name, start=0):
    a = s.index(r"\begin{%s}" % name, start) + len(r"\begin{%s}" % name)
    b = s.index(r"\end{%s}" % name, a)
    return s[a:b], b + len(r"\end{%s}" % name)

def render_table(block, num, lab):
    cap = ""
    if r"\caption{" in block:
        cap, _ = grab_braced(block, block.index(r"\caption{") + len(r"\caption"))
    tb, _ = env(block, "tabular")
    spec, e = grab_braced(tb, tb.index("{")); rest = tb[e:]
    ncol = len([c for c in spec if c in "lcr"])
    rest = rest.replace(r"\toprule", "").replace(r"\bottomrule", "")
    rows_html = []
    header_done = False
    for raw in re.split(r"\\\\", rest):
        r = raw.strip()
        if not r:
            continue
        if r.startswith(r"\midrule"):
            header_done = True
            r = r[len(r"\midrule"):].strip()
            if not r:
                continue
        mc = re.match(r"\\multicolumn\{(\d+)\}\{[^}]*\}\{(.*)\}$", r, re.S)
        if mc:
            rows_html.append('<tr class="group"><td colspan="%d">%s</td></tr>' % (ncol, inline(mc.group(2))))
            continue
        cells = [c.strip() for c in r.split("&")]
        tag = "td" if header_done else "th"
        rows_html.append("<tr>" + "".join("<%s>%s</%s>" % (tag, inline(c), tag) for c in cells) + "</tr>")
    hid = lab.replace(":", "-")
    return ('<div class="float" id="%s"><p class="caption"><b>Table %d.</b> %s</p>'
            '<table>%s</table></div>') % (hid, num, inline(cap), "".join(rows_html))

def render_figure(block, num, lab):
    cap = ""
    if r"\caption{" in block:
        cap, _ = grab_braced(block, block.index(r"\caption{") + len(r"\caption"))
    f = re.search(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]*)\}", block).group(1)
    png = os.path.join(HERE, "figures", os.path.splitext(os.path.basename(f))[0] + ".png")
    data = base64.b64encode(open(png, "rb").read()).decode()
    hid = lab.replace(":", "-")
    return ('<div class="float fig" id="%s"><img src="data:image/png;base64,%s" alt="Figure %d">'
            '<p class="caption"><b>Figure %d.</b> %s</p></div>') % (hid, data, num, num, inline(cap))

def render_list(block):
    items = re.split(r"\\item\b", block)[1:]
    return "<ul>" + "".join("<li>%s</li>" % inline(re.sub(r"\s+", " ", it).strip()) for it in items) + "</ul>"


def render_body(s):
    out = []
    secn = subn = fign = tabn = eqn = 0
    buf = []
    def flush_par():
        text = " ".join(x.strip() for x in buf).strip()
        buf.clear()
        if text:
            out.append("<p>%s</p>" % inline(text))
    token = re.compile(r"\\(section\*?|subsection|paragraph)\{|\\begin\{(figure|table|equation|itemize|highlights|abstract|frontmatter|keyword)\}|\\(bibliographystyle|bibliography)")
    i = 0
    while True:
        m = token.search(s, i)
        chunk = s[i:m.start()] if m else s[i:]
        for para in re.split(r"\n\s*\n", chunk):
            if para.strip():
                buf.append(para)
                flush_par()
        if not m:
            break
        flush_par()
        if m.group(1):
            kind = m.group(1)
            content, j = grab_braced(s, m.end() - 1)
            lm = re.match(r"\s*\\label\{([^}]*)\}", s[j:])
            lab = lm.group(1) if lm else ""
            if lm: j += lm.end()
            hid = lab.replace(":", "-")
            if kind == "section":
                secn += 1; subn = 0
                out.append('<h1 id="%s">%d. %s</h1>' % (hid, secn, inline(content)))
            elif kind == "section*":
                out.append('<h1 class="unnum" id="%s">%s</h1>' % (hid, inline(content)))
            elif kind == "subsection":
                subn += 1
                out.append('<h2 id="%s">%d.%d %s</h2>' % (hid, secn, subn, inline(content)))
            else:
                out.append("<h3>%s</h3>" % inline(content))
            i = j
            continue
        if m.group(2):
            name = m.group(2)
            block, j = env(s, name, m.start())
            lm = re.search(r"\\label\{([^}]*)\}", block)
            lab = lm.group(1) if lm else ""
            if name == "figure":
                fign += 1; out.append(render_figure(block, fign, lab))
            elif name == "table":
                tabn += 1; out.append(render_table(block, tabn, lab))
            elif name == "equation":
                eqn += 1
                eq = re.sub(r"\\label\{[^}]*\}", "", block)
                out.append('<div class="eq" id="%s"><span class="eqbody">%s</span><span class="eqnum">(%d)</span></div>' % (lab.replace(":", "-"), math_html(eq), eqn))
            elif name == "itemize":
                out.append(render_list(block))
            elif name == "highlights":
                items = re.split(r"\\item\b", block)[1:]
                out.append('<div class="highlights"><p class="hl-title">Highlights</p><ul>' + "".join("<li>%s</li>" % inline(x.strip()) for x in items) + "</ul></div>")
            elif name == "abstract":
                out.append('<div class="abstract"><p><b>Abstract.</b> %s</p></div>' % inline(re.sub(r"\s+", " ", block).strip()))
            elif name == "keyword":
                kws = [inline(k.strip()) for k in block.split(r"\sep")]
                out.append('<p class="keywords"><b>Keywords:</b> %s</p>' % "; ".join(kws))
            i = j
            continue
        break
    flush_par()
    return "\n".join(out)


fm, _ = env(TEX, "frontmatter")
title, _ = grab_braced(fm, fm.index(r"\title{") + len(r"\title"))
title_html = inline(title.replace(r"\\[4pt]", r"\\"))
authors = []
for am in re.finditer(r"\\author(?:\[([^\]]*)\])?\{", fm):
    name, j = grab_braced(fm, am.end() - 1)
    affs = am.group(1).split(",") if am.group(1) else []
    corr = r"\corref" in name
    name = re.sub(r"\\corref\{[^}]*\}", "", name)
    emails = []
    k = j
    while True:
        em = re.match(r"\s*\\ead\{([^}]*)\}", fm[k:])
        if not em: break
        emails.append(em.group(1)); k += em.end()
    authors.append((inline(name), affs, corr, emails))
affmap = {}
for af in re.finditer(r"\\affiliation\[([^\]]*)\]\{", fm):
    content, _ = grab_braced(fm, af.end() - 1)
    org = re.search(r"organization=\{(.*?)\}(?=,\s*(?:city|country)|$)", content, re.S)
    city = re.search(r"city=\{([^}]*)\}", content)
    country = re.search(r"country=\{([^}]*)\}", content)
    affmap[af.group(1)] = ", ".join(inline(x.group(1).strip()) for x in (org, city, country) if x)
affkeys = list(affmap.keys())

auth_html = []
for name, affs, corr, emails in authors:
    sup = ",".join(str(affkeys.index(a) + 1) for a in affs) + (",∗" if corr else "")
    auth_html.append("%s<sup>%s</sup>" % (name, sup))
aff_html = "".join('<p class="aff"><sup>%d</sup> %s</p>' % (i + 1, affmap[k]) for i, k in enumerate(affkeys))
email_html = "; ".join("%s: %s" % (n, ", ".join(e)) for n, _, _, e in authors)

# frontmatter holds abstract + keywords: unwrap it (keep its contents), drop only the egin/\end markers
_body = src[len(r"\begin{document}"):]
_fa = _body.index(r"\begin{frontmatter}")
_fz = _body.index(r"\end{frontmatter}")
_fm = _body[_fa:_fz]
_ab = _fm[_fm.index(r"\begin{abstract}"):]   # keep abstract + keywords, drop title/authors/affiliations (rendered in the header)
_body = _body[:_fa] + "\n" + _ab + _body[_fz + len(r"\end{frontmatter}"):]
body_html = render_body(_body)
refs_html = "".join('<p class="ref" id="ref%d"><span class="rn">[%d]</span> %s</p>' % (cite_num[k], cite_num[k], fmt_ref(BIBE[k])) for k in order)


CSS = """
@page { size: A4; margin: 18mm 17mm 18mm 17mm; }
body { font-family: "Palatino", "Palatino Linotype", "Times New Roman", serif; font-size: 10.6pt; line-height: 1.42; color: #111; margin: 0; }
.banner { border: 2px solid #b45309; background: #fff7ed; color: #7c2d12; padding: 8px 12px; margin-bottom: 14px; font-family: Helvetica, Arial, sans-serif; font-size: 9.5pt; }
.banner b { font-size: 11pt; }
.journal { text-align: right; font-style: italic; color: #555; font-size: 9.5pt; }
h1.title { font-size: 17pt; text-align: center; line-height: 1.25; margin: 10px 0 8px; font-weight: bold; border: none; }
.authors { text-align: center; font-size: 11.5pt; margin: 6px 0; }
.aff { text-align: center; font-size: 9pt; margin: 1px 0; color: #333; }
.emails { text-align: center; font-size: 8.5pt; color: #333; margin: 4px 0 10px; }
sup { font-size: 7.5pt; }
.abstract { margin: 10px 6%; font-size: 10pt; text-align: justify; }
.keywords { margin: 4px 6% 8px; font-size: 9.5pt; }
.highlights { border: 1px solid #999; padding: 4px 12px; margin: 8px 6%; font-size: 9.8pt; }
.hl-title { font-weight: bold; margin: 4px 0; }
h1 { font-size: 13.5pt; margin: 18px 0 6px; border-bottom: 1px solid #ccc; padding-bottom: 2px; }
h2 { font-size: 12pt; margin: 14px 0 4px; }
h3 { font-size: 10.8pt; margin: 10px 0 2px; font-style: italic; }
p { margin: 5px 0; text-align: justify; hyphens: auto; }
code { font-family: Menlo, Consolas, monospace; font-size: 9pt; }
.cal { font-family: "Snell Roundhand", "Apple Chancery", cursive; }
.up { font-style: normal; }
a { color: #1d4ed8; text-decoration: none; }
.float { margin: 12px 0; page-break-inside: avoid; }
.fig img { display: block; margin: 0 auto; max-width: 100%; max-height: 210mm; }
.caption { font-size: 9.2pt; text-align: left; margin: 4px 0; }
table { border-collapse: collapse; width: 100%; font-size: 8.3pt; margin: 4px 0; }
th, td { padding: 2.5px 4px; text-align: left; vertical-align: top; }
th { border-top: 1.4px solid #000; border-bottom: 0.8px solid #000; }
tr:last-child td { border-bottom: 1.4px solid #000; }
tr.group td { font-style: italic; background: #f3f4f6; }
.eq { display: flex; justify-content: center; position: relative; margin: 8px 0; }
.eqnum { position: absolute; right: 0; }
ul { margin: 4px 0 6px 0; padding-left: 20px; }
li { margin: 2px 0; text-align: justify; }
h1.unnum { font-size: 12.5pt; }
.ref { font-size: 9.2pt; margin: 2px 0 2px 26px; text-indent: -26px; text-align: left; }
.rn { display: inline-block; width: 24px; text-indent: 0; }
"""

doc = """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>DRAFT FOR REVIEW - Fidelity of Compressed Visual Episodic Memory</title>
<style>%s</style></head><body>
<div class="banner"><b>DRAFT FOR REVIEW — FUNCEME/UNIFOR group. Not for submission.</b><br>
Please confirm authorship, author order, affiliations, e-mail addresses and CRediT roles (see the sections “CRediT authorship contribution statement” and “Note for group review” at the end). This review copy was rendered from <code>paper/main.tex</code> because LaTeX is not installed on this machine; the submission PDF must be compiled from the elsarticle source.</div>
<p class="journal">Target journal: Information Fusion (Elsevier)</p>
<h1 class="title">%s</h1>
<p class="authors">%s</p>
%s
<p class="emails"><sup>∗</sup> Corresponding author. E-mail addresses: %s</p>
%s
<h1 class="refs">References</h1>
%s
</body></html>""" % (CSS, title_html, ", ".join(auth_html), aff_html, email_html, body_html, refs_html)

open(os.path.join(OUT, "main_review.html"), "w", encoding="utf-8").write(doc)
print("wrote", os.path.join(OUT, "main_review.html"), "refs:", len(order))
text_only = re.sub(r"<[^>]+>", " ", doc)
print("leftover commands:", sorted(set(re.findall(r"\\[a-zA-Z]+", text_only))))
print("affiliations:", affmap)

