"""Generate monochrome README assets that mirror harshbhushan.vercel.app.

Usage: python3 -I gen.py FONT_DIR OUT_DIR
"""
import base64, io, math, os, sys
from xml.sax.saxutils import escape
from fontTools.ttLib import TTFont
from fontTools import subset as ftsubset

FONT_DIR, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)

# Palette from the portfolio
BG, DEEP, SURF, SURF2, LINE = "#1A1A1A", "#0A0A0A", "#232323", "#2C2C2C", "#3A3A3A"
STRONG, TEXT, MUTED, FAINT = "#E6E6E6", "#F2F2F2", "#9A9A9A", "#6B6B6B"
INV, INVT, PAPER, GHOST = "#F5F5F5", "#111111", "#FCFCFC", "#E8E8EA"

FONTS = {
    "SG4": ("SpaceGrotesk-400-static.ttf", "'Space Grotesk'"),
    "SG5": ("SpaceGrotesk-500-static.ttf", "'Space Grotesk'"),
    "SG7": ("SpaceGrotesk-700-static.ttf", "'Space Grotesk'"),
    "AR9": ("Archivo-900-static.ttf", "Archivo"),
}
_loaded = {}


def font(key):
    if key not in _loaded:
        f = TTFont(os.path.join(FONT_DIR, FONTS[key][0]))
        _loaded[key] = (f, f.getBestCmap(), f["hmtx"].metrics, f["head"].unitsPerEm)
    return _loaded[key]


def tw(s, key, size, ls=0.0):
    f, cmap, hm, upm = font(key)
    w = 0
    for ch in s:
        g = cmap.get(ord(ch))
        w += hm[g][0] if g else upm * 0.5
    return w / upm * size + ls * len(s)


def wrap(s, key, size, maxw):
    out, cur = [], ""
    for word in s.split():
        t = (cur + " " + word).strip()
        if tw(t, key, size) <= maxw or not cur:
            cur = t
        else:
            out.append(cur)
            cur = word
    if cur:
        out.append(cur)
    return out


class SVG:
    def __init__(self, w, h, title):
        self.w, self.h, self.title = w, h, title
        self.els, self.defs, self.chars = [], [], {}

    def add(self, s):
        self.els.append(s)

    def text(self, x, y, s, key="SG4", size=14, fill=TEXT, ls=0.0, anchor="start", extra=""):
        self.chars.setdefault(key, set()).update(s)
        a = f' text-anchor="{anchor}"' if anchor != "start" else ""
        l = f' letter-spacing="{ls:.2f}"' if ls else ""
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" class="{key}" font-size="{size}" fill="{fill}"{l}{a}{extra}>{escape(s)}</text>')
        return tw(s, key, size, ls)

    def rich(self, x, y, parts, size):
        """parts: list of (text, key, fill)"""
        spans = []
        for s, key, fill in parts:
            self.chars.setdefault(key, set()).update(s)
            spans.append(f'<tspan class="{key}" fill="{fill}">{escape(s)}</tspan>')
        self.add(f'<text x="{x}" y="{y}" font-size="{size}" xml:space="preserve">{"".join(spans)}</text>')

    def arrow(self, x, y, s, color, sw=1.8):
        # north-east arrow inside an s x s box whose top-left is (x, y)
        self.add(f'<path d="M{x:.1f} {y+s:.1f} L{x+s:.1f} {y:.1f} M{x+s*0.3:.1f} {y:.1f} H{x+s:.1f} V{y+s*0.7:.1f}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>')

    def card(self, rx=18, fill=BG, stroke=SURF2):
        self.add(f'<rect width="{self.w}" height="{self.h}" rx="{rx}" fill="{fill}"/>')
        self.add(f'<rect x="0.5" y="0.5" width="{self.w-1}" height="{self.h-1}" rx="{rx}" fill="none" stroke="{stroke}"/>')

    def _fontcss(self):
        css = []
        for key, chars in sorted(self.chars.items()):
            path = os.path.join(FONT_DIR, FONTS[key][0])
            opts = ftsubset.Options()
            opts.flavor = "woff2"
            opts.layout_features = ["kern", "liga"]
            opts.name_IDs = []
            opts.notdef_outline = True
            f = TTFont(path)
            sub = ftsubset.Subsetter(opts)
            sub.populate(unicodes=[ord(c) for c in chars] + [32])
            sub.subset(f)
            buf = io.BytesIO()
            f.flavor = "woff2"
            f.save(buf)
            b64 = base64.b64encode(buf.getvalue()).decode()
            css.append(f"@font-face{{font-family:'{key}';src:url(data:font/woff2;base64,{b64}) format('woff2');}}")
            css.append(f".{key}{{font-family:'{key}',{FONTS[key][1]},'Segoe UI',Helvetica,Arial,sans-serif;}}")
        return "".join(css)

    def save(self, name):
        doc = (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{escape(self.title)}">\n'
            f"<title>{escape(self.title)}</title>\n<style>{self._fontcss()}</style>\n"
            + (f"<defs>{''.join(self.defs)}</defs>\n" if self.defs else "")
            + "\n".join(self.els)
            + "\n</svg>\n"
        )
        with open(os.path.join(OUT, name), "w") as fh:
            fh.write(doc)


SITE = "harshbhushan.vercel.app"
W = 880

# ---------------------------------------------------------------- hero
def hero():
    s = SVG(W, 360, "Harsh Bhushan, AI/ML Engineer. Portfolio: " + SITE)
    s.defs.append('<clipPath id="c"><rect width="880" height="360" rx="22"/></clipPath>')
    s.card(rx=22)
    # drifting scan-line texture
    g = ['<g clip-path="url(#c)" opacity="0.07">']
    for i, (y, x, w) in enumerate([(96, 420, 380), (122, 520, 300), (188, 600, 240), (214, 380, 460), (262, 640, 220), (290, 300, 200)]):
        g.append(f'<rect x="{x}" y="{y}" width="{w}" height="{1 + i % 2}" fill="{TEXT}"/>')
    g.append("</g>")
    s.add("".join(g))
    # faint dot grid on the right
    dots = ['<g opacity="0.35">']
    for cx in range(700, 861, 18):
        for cy in range(110, 271, 18):
            dots.append(f'<circle cx="{cx}" cy="{cy}" r="1" fill="{LINE}"/>')
    dots.append("</g>")
    s.add("".join(dots))
    # floating nav pill (site signature)
    s.add(f'<rect x="300" y="22" width="280" height="44" rx="22" fill="#141414" stroke="{LINE}"/>')
    s.text(324, 49, "Harsh", "SG5", 14, TEXT)
    cx, cy = 512, 44  # sparkle
    s.add(f'<path d="M{cx} {cy-7} V{cy+7} M{cx-7} {cy} H{cx+7} M{cx-5} {cy-5} L{cx+5} {cy+5} M{cx+5} {cy-5} L{cx-5} {cy+5}" stroke="{MUTED}" stroke-width="1.5" stroke-linecap="round"/>')
    s.add(f'<rect x="536" y="28" width="32" height="32" rx="8" fill="{INV}"/>')
    for dx in (-6, 0, 6):
        s.add(f'<circle cx="{552+dx}" cy="44" r="1.6" fill="{INVT}"/>')
    # corner labels
    s.text(40, 49, "©2026", "SG7", 13, TEXT)
    s.text(840, 49, "{{ /AI & ML ENGINEERING }}", "SG5", 12, MUTED, ls=0.3, anchor="end")
    # display headline
    size, ls = 96, -3.8
    lw = s.text(40, 182, "<", "SG4", 46, MUTED, extra=' dominant-baseline="auto"')
    s.text(40 + lw + 14, 182, "AI/ML", "AR9", size, TEXT, ls=ls)
    ew = s.text(40, 270, "ENGINEER", "AR9", size, TEXT, ls=ls)
    s.text(40 + ew + 16, 270, "/>", "SG4", 46, MUTED)
    # divider
    s.add(f'<rect x="40" y="296" width="800" height="1" fill="{LINE}"/>')
    # name + portfolio button
    nw = s.text(40, 336, "Harsh Bhushan", "SG7", 26, TEXT, ls=-0.5)
    bx, by, bh = 40 + nw + 18, 312, 34
    label = SITE
    lw2 = tw(label, "SG5", 13.5)
    bw = 14 + lw2 + 10 + 11 + 14
    s.add(f'<rect x="{bx:.1f}" y="{by}" width="{bw:.1f}" height="{bh}" rx="7" fill="{INV}"/>')
    s.text(bx + 14, by + 22, label, "SG5", 13.5, INVT)
    s.arrow(bx + 14 + lw2 + 10, by + 11.5, 10, INVT, 1.7)
    s.text(840, 334, "Agents  ·  RAG  ·  LLM apps", "SG4", 14, MUTED, anchor="end")
    s.save("hero.svg")


# ---------------------------------------------------------------- pills
def pill(name, label, inverted=False, icon=None):
    size = 15
    lw = tw(label, "SG5", size)
    w = int(22 + lw + 12 + 11 + 20)
    s = SVG(w, 46, label)
    fill, col = (INV, INVT) if inverted else (SURF, TEXT)
    s.add(f'<rect x="1" y="1" width="{w-2}" height="44" rx="8" fill="{fill}" stroke="{"#D4D4D4" if inverted else LINE}"/>')
    s.text(22, 28.5, label, "SG5", size, col)
    s.arrow(22 + lw + 12, 17.5, 11, col, 1.8)
    s.save(name)


# ---------------------------------------------------------------- section header
def header(name, title, caption):
    s = SVG(W, 104, title)
    s.card(rx=16)
    s.add(f'<rect x="32" y="26" width="40" height="2" fill="{STRONG}"/>')
    s.text(30, 80, title, "SG5", 42, TEXT, ls=-1.3)
    s.text(848, 78, caption, "SG4", 13.5, MUTED, anchor="end")
    s.save(name)


# ---------------------------------------------------------------- about
def about():
    s = SVG(W, 314, "Hi, I'm Harsh. I build multi-agent AI systems and RAG pipelines that turn messy documents into decisions you can trust.")
    s.card(rx=18)
    s.text(40, 82, "Hi, I'm", "SG7", 46, TEXT, ls=-1.4)
    s.text(40, 132, "Harsh.", "SG7", 46, TEXT, ls=-1.4)
    s.text(40, 170, "AI Engineer.", "SG5", 20, MUTED)
    s.add(f'<rect x="40" y="196" width="320" height="1" fill="{LINE}"/>')
    s.text(40, 222, "CURRENTLY", "SG5", 11, FAINT, ls=1.2)
    s.text(40, 246, "Manipal Institute of Technology", "SG5", 15, TEXT)
    s.text(40, 268, "B.Tech in Information Technology  ·  CGPA 8.22", "SG4", 13, MUTED)
    s.text(40, 287, "Bengaluru, India", "SG4", 13, MUTED)
    B, M = ("SG5", TEXT), ("SG4", MUTED)
    lines = [
        [("I build ", *M), ("multi-agent AI systems", *B)],
        [("and ", *M), ("RAG pipelines", *B), (" that turn messy", *M)],
        [("documents into decisions you", *M)],
        [("can trust.", *M)],
    ]
    for i, ln in enumerate(lines):
        s.rich(440, 72 + i * 32, [(t, k, f) for t, k, f in ln], 23)
    lab = "Explore projects"
    lw = tw(lab, "SG5", 13.5)
    bw = 16 + lw + 10 + 10 + 16
    s.add(f'<rect x="440" y="222" width="{bw:.1f}" height="38" rx="6" fill="{INV}"/>')
    s.text(456, 246, lab, "SG5", 13.5, INVT)
    s.arrow(456 + lw + 10, 236, 10, INVT, 1.7)
    s.save("about.svg")


# ---------------------------------------------------------------- tech stack
STACK = [
    ("AI & Machine Learning", "LLMs, RAG, agents and evaluation",
     ["LangChain", "LangGraph", "LangSmith", "Hugging Face", "Claude API", "Groq", "Scikit-learn", "MLflow"],
     {"LangChain", "LangGraph", "Claude API"}),
    ("Languages & Frameworks", "APIs, data apps and full-stack builds",
     ["Python", "SQL", "TypeScript", "FastAPI", "Flask", "Streamlit", "Next.js", "Pandas", "NumPy", "Matplotlib", "Seaborn"],
     {"Python", "FastAPI"}),
    ("Tools, Databases & Cloud", "Vector search, storage and deployment",
     ["PostgreSQL", "pgvector", "FAISS", "ChromaDB", "MongoDB", "Prisma", "Docker", "Git & GitHub", "Jupyter"],
     {"PostgreSQL", "Docker", "Git & GitHub"}),
]


def stack():
    colw, gap, cs = 248, 8, 13
    layouts, maxbottom = [], 0
    for ci, (h, d, chips, hi) in enumerate(STACK):
        x0, y0 = 36 + ci * 280, 30 + ci * 44
        y, x, rows = y0 + 98, x0, []
        for c in chips:
            cw = tw(c, "SG5", cs) + 28
            if x + cw > x0 + colw and x > x0:
                x, y = x0, y + 30 + gap
            rows.append((x, y, cw, c, c in hi))
            x += cw + gap
        layouts.append((x0, y0, h, d, rows))
        maxbottom = max(maxbottom, y + 30)
    s = SVG(W, maxbottom + 34, "Tech stack: " + "; ".join(f"{h}: {', '.join(c)}" for h, _, c, _ in STACK))
    s.card(rx=18)
    for x0, y0, h, d, rows in layouts:
        s.add(f'<rect x="{x0}" y="{y0}" width="{colw}" height="2" fill="{STRONG}"/>')
        s.text(x0, y0 + 36, h, "SG5", 19, TEXT, ls=-0.3)
        s.text(x0, y0 + 60, d, "SG4", 13, MUTED)
        for x, y, cw, c, inv in rows:
            s.add(f'<rect x="{x:.1f}" y="{y}" width="{cw:.1f}" height="30" rx="4" fill="{INV if inv else SURF}"/>')
            s.text(x + 14, y + 19.5, c, "SG5", cs, INVT if inv else TEXT)
    s.save("stack.svg")


# ---------------------------------------------------------------- project folders
def folder(name, idx, title, tag, cta="View project"):
    s = SVG(284, 292, f"{title}: {tag}")
    s.defs.append(f'<linearGradient id="f" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#303030"/><stop offset="1" stop-color="{SURF}"/></linearGradient>')
    s.card(rx=18)
    # back of folder with tab
    s.add(f'<path d="M18 54 Q18 40 32 40 H94 Q103 40 108 47 L114 56 H252 Q266 56 266 70 V222 Q266 236 252 236 H32 Q18 236 18 222 Z" fill="{SURF2}"/>')
    # sheets peeking out
    def sheet(x, y, w, h, rot, fill, line):
        cx, cy = x + w / 2, y + h / 2
        ls = "".join(f'<rect x="{x+14}" y="{y+16+i*12}" width="{w-28-(i%2)*24}" height="3" rx="1.5" fill="{line}"/>' for i in range(4))
        s.add(f'<g transform="rotate({rot} {cx} {cy})"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}"/>{ls}</g>')
    sheet(40, 70, 130, 110, -5, "#3A3A3A", "#4A4A4A")
    sheet(124, 74, 124, 110, 6, "#333333", "#444444")
    sheet(80, 62, 126, 110, -1, INV, "#D6D6D6")
    # front of folder
    s.add(f'<rect x="18" y="112" width="248" height="124" rx="12" fill="url(#f)"/>')
    s.add(f'<rect x="18.5" y="112.5" width="247" height="123" rx="12" fill="none" stroke="#3A3A3A" stroke-opacity="0.8"/>')
    s.text(36, 138, f"{idx:02d}", "SG5", 11.5, MUTED, ls=1)
    fs = 20
    while tw(title, "SG5", fs) > 172:
        fs -= 1
    s.text(36, 214, title, "SG5", fs, TEXT, ls=-0.3)
    s.add(f'<rect x="222" y="190" width="30" height="30" rx="6" fill="{INV}"/>')
    s.arrow(232, 200, 10, INVT, 1.8)
    # caption row
    s.text(22, 268, tag, "SG4", 13, MUTED)
    s.save(name)


# ---------------------------------------------------------------- journey (wavy timeline)
def journey():
    items = [
        ("Current", "2024 – 2028", "B.Tech, Information Technology", "Manipal Institute of Technology", "Bengaluru  ·  CGPA 8.22"),
        (None, "2021 – 2023", "Class XII (AISSCE)", "Delhi Public School Vasant Kunj", "Delhi  ·  87%"),
        (None, "2015 – 2021", "Class X (AISSE)", "St. Karen's High School", "Patna  ·  96%"),
    ]
    s = SVG(W, 300, "Journey: " + "; ".join(f"{d} {t}, {i}, {l}" for _, d, t, i, l in items))
    s.card(rx=18)
    nodes = [150, 440, 730]
    mid, amp, period = 70, 24, 580
    pts = []
    for x in range(30, 851, 4):
        y = mid - amp * math.cos(2 * math.pi * (x - nodes[0]) / period)
        pts.append(f"{x},{y:.1f}")
    s.add(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{STRONG}" stroke-width="1.5"/>')
    for i, (badge, date, title, inst, loc) in enumerate(items):
        nx = nodes[i]
        ny = mid - amp * math.cos(2 * math.pi * (nx - nodes[0]) / period)
        s.add(f'<circle cx="{nx}" cy="{ny:.1f}" r="9" fill="{BG}" stroke="{TEXT}" stroke-width="1.5"/><circle cx="{nx}" cy="{ny:.1f}" r="3.5" fill="{TEXT}"/>')
        x = nx - 100
        y = (132 if i % 2 == 0 else 160)
        if badge:
            bw = tw(badge.upper(), "SG5", 10, 0.8) + 16
            s.add(f'<rect x="{x}" y="{y-14}" width="{bw:.1f}" height="20" rx="4" fill="{INV}"/>')
            s.text(x + 8, y, badge.upper(), "SG5", 10, INVT, ls=0.8)
            y += 26
        s.text(x, y, date, "SG4", 12.5, MUTED)
        y += 28
        for ln in wrap(title, "SG5", 19, 250):
            s.text(x, y, ln, "SG5", 19, TEXT, ls=-0.3)
            y += 24
        y += 2
        s.text(x, y, inst, "SG4", 14, TEXT)
        s.text(x, y + 21, loc, "SG4", 13, MUTED)
    s.save("journey.svg")


# ---------------------------------------------------------------- certificates
def cert(name, issuer, lines, desc):
    s = SVG(284, 184, " ".join(lines) + ", " + issuer)
    s.card(rx=18)
    s.text(26, 40, issuer.upper(), "SG5", 11.5, MUTED, ls=1.6)
    s.arrow(244, 28, 12, TEXT, 1.8)
    s.add(f'<rect x="26" y="54" width="32" height="2" fill="{STRONG}"/>')
    y = 92
    fs = 17.5
    while max(tw(ln, "SG5", fs, -0.3) for ln in lines) > 228:
        fs -= 0.5
    for ln in lines:
        s.text(26, y, ln, "SG5", fs, TEXT, ls=-0.3)
        y += 23
    for ln in wrap(desc, "SG4", 12.5, 232):
        y += 0
        s.text(26, y + 8, ln, "SG4", 12.5, MUTED)
        y += 18
    s.save(name)


# ---------------------------------------------------------------- contact + footer
def contact():
    s = SVG(W, 196, "Let's talk. Whether it's an internship, a full-time role or a project, my inbox is open.")
    s.card(rx=18)
    s.text(36, 112, "Let's talk.", "SG7", 76, TEXT, ls=-3)
    s.text(36, 158, "Whether it's an internship, a full-time role or a project, my inbox is open.", "SG4", 15, MUTED)
    rows = [("EMAIL", "hbbhushan21@gmail.com"), ("LINKEDIN", "in/harshbhushan21"), ("PORTFOLIO", SITE)]
    for i, (k, v) in enumerate(rows):
        y = 56 + i * 44
        s.text(844, y - 17, k, "SG5", 9.5, FAINT, ls=1.2, anchor="end")
        s.text(824, y + 4, v, "SG5", 14, TEXT, anchor="end")
        s.arrow(832, y - 5, 8, TEXT, 1.5)
    s.save("contact.svg")


def footer():
    s = SVG(W, 232, "See you around. Harsh Bhushan, " + SITE)
    s.defs.append('<clipPath id="c"><rect width="880" height="232" rx="18"/></clipPath>')
    g = ['<g clip-path="url(#c)">', f'<rect width="880" height="232" fill="{PAPER}"/>', f'<rect width="880" height="96" fill="{DEEP}"/>']
    s.add("".join(g))
    s.text(36, 44, "Harsh.", "SG5", 22, TEXT)
    s.text(36, 70, "AI Engineer  ·  Bengaluru, India", "SG4", 13, MUTED)
    s.text(844, 44, "See you around.", "SG5", 22, TEXT, anchor="end")
    s.text(844, 70, "© 2026 Harsh Bhushan", "SG4", 13, MUTED, anchor="end")
    # ghost name sized to the width
    size = 100
    while tw("HARSH", "AR9", size, -0.04 * size) < 800:
        size += 2
    s.text(440, 232 + size * 0.06, "HARSH", "AR9", size, GHOST, ls=-0.04 * size, anchor="middle")
    s.text(440, 220, "Designed & built by Harsh Bhushan  ·  " + SITE, "SG5", 12, FAINT, anchor="middle")
    s.add("</g>")
    s.add(f'<rect x="0.5" y="0.5" width="879" height="231" rx="18" fill="none" stroke="{SURF2}"/>')
    s.save("footer.svg")


hero()
pill("btn-portfolio.svg", "Visit my portfolio", inverted=True)
pill("pill-linkedin.svg", "LinkedIn")
pill("pill-email.svg", "Email")
about()
header("sec-stack.svg", "Tech Stack", "The tools behind my work.")
stack()
header("sec-projects.svg", "Featured Projects", "Independent, client and hackathon projects.")
folder("proj-tenderbridge.svg", 1, "TenderBridge", "Multi-agent AI  ·  AgentOps 2026")
folder("proj-qtl.svg", 2, "QTL Register", "AI app  ·  Client project 2026")
folder("proj-phishing.svg", 3, "Phishing Detection", "ML pipeline")
folder("proj-mathsolver.svg", 4, "MathSolver", "LLM agent app")
folder("proj-falcon9.svg", 5, "Falcon 9 Landing", "ML classification")
folder("proj-more.svg", 6, "See everything", SITE, cta="Open")
header("sec-journey.svg", "Journey.", "Education timeline")
journey()
header("sec-certs.svg", "Certificates", "Courses I've completed.")
cert("cert-ibm.svg", "IBM  ·  Coursera", ["IBM Data Science", "Professional Certificate"], "Python, SQL, data analysis, visualization and machine learning.")
cert("cert-bootcamp.svg", "Udemy", ["Data Science, ML, DL", "& NLP Bootcamp"], "Data science, machine learning, deep learning and NLP.")
cert("cert-genai.svg", "Udemy", ["Generative AI with LangChain", "& Hugging Face"], "Generative AI and LLM applications.")
contact()
footer()
print("ok")
