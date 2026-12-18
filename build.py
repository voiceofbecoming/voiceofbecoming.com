#!/usr/bin/env python3
"""Build The Voice of Becoming Studio site (v28).

HOW TO UPDATE (no other tools needed, plain Python 3):
  New article : add a .md file to content/posts/ (copy an existing one; keep the --- header with
                title, date YYYY-MM-DD, summary, tag). Then run:  python3 build.py
  Preview     : SITE_URL=https://vob-site.sites.tab.bot python3 build.py
  Production  : SITE_URL=https://voiceofbecoming.com python3 build.py
Markdown supported in posts: paragraphs, ## headings, 1. / - lists, **bold**, *italic*, [text](url).
"""
import html, json, os, re, datetime, glob
import hashlib as _hl

ROOT = os.path.dirname(os.path.abspath(__file__))
ASSET_V = _hl.md5(b"".join(open(os.path.join(ROOT, "site", "assets", f), "rb").read() for f in ("styles.css", "site.js"))).hexdigest()[:8]
SITE = os.path.join(ROOT, "site")
TODAY = datetime.date.today()

SUBSTACK = "https://thevoiceofbecoming.substack.com"
SUBSTACK_SUBSCRIBE = "https://thevoiceofbecoming.substack.com/subscribe"
TOPMATE_CALL = "https://topmate.io/fathima_samreen/504857"
EMAIL = "fathima@voiceofbecoming.com"
SITE_URL = os.environ.get("SITE_URL", "https://voiceofbecoming.com").rstrip("/")

SOCIALS = [
    ("LinkedIn", "https://www.linkedin.com/in/fathimasamreen", "li"),
    ("Instagram · @thediaryoffathima", "https://instagram.com/thediaryoffathima", "ig"),
    ("Instagram · @thevoiceofbecomingstudio", "https://instagram.com/thevoiceofbecomingstudio", "ig"),
    ("Substack · 4 AM", SUBSTACK, "ss"),
]
ICONS = {
    "ig": '<path d="M12 2.2c3.2 0 3.6 0 4.8.1 3.3.1 4.8 1.7 4.9 4.9.1 1.3.1 1.6.1 4.8s0 3.6-.1 4.8c-.1 3.2-1.7 4.8-4.9 4.9-1.3.1-1.6.1-4.8.1s-3.6 0-4.8-.1c-3.3-.1-4.8-1.7-4.9-4.9C2.2 15.6 2.2 15.2 2.2 12s0-3.6.1-4.8C2.4 3.9 3.9 2.4 7.2 2.3 8.4 2.2 8.8 2.2 12 2.2zm0 4.9a4.9 4.9 0 1 0 0 9.8 4.9 4.9 0 0 0 0-9.8zm0 8.1a3.2 3.2 0 1 1 0-6.4 3.2 3.2 0 0 1 0 6.4zm5.1-9.4a1.2 1.2 0 1 0 0 2.3 1.2 1.2 0 0 0 0-2.3z"/>',
    "li": '<path d="M20.4 2H3.6C2.7 2 2 2.7 2 3.6v16.8c0 .9.7 1.6 1.6 1.6h16.8c.9 0 1.6-.7 1.6-1.6V3.6c0-.9-.7-1.6-1.6-1.6zM8 19H5V9.5h3V19zM6.5 8.2a1.7 1.7 0 1 1 0-3.5 1.7 1.7 0 0 1 0 3.5zM19 19h-3v-4.6c0-1.1 0-2.5-1.5-2.5S12.8 13 12.8 14.3V19h-3V9.5h2.8v1.3h.1c.4-.7 1.4-1.5 2.8-1.5 3 0 3.6 2 3.6 4.6V19z"/>',
    "ss": '<path d="M3 3h18v2.5H3zm0 4.8h18v2.5H3zM3 12.6h18V22l-9-5-9 5z"/>',
    "mail": '<path d="M3 5h18a1 1 0 0 1 1 1v12a1 1 0 0 1-1 1H3a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1zm9 7.2L4.6 7.5V17h14.8V7.5L12 12.2zM12 10l7-4.5H5L12 10z"/>',
}

def icon(k):
    return '<svg viewBox="0 0 24 24" aria-hidden="true">%s</svg>' % ICONS[k]

NAV = [
    ("Home", "index.html"),
    ("Chapter Two", "chapter-two/"),
    ("Work with me", "authority/"),
    ("Case studies", "case-studies/"),
    ("4 AM", "newsletter.html"),
    ("About", "about.html"),
]

FOOT_PAGES = [
    ("Chapter Two", "chapter-two/"),
    ("4 AM", "newsletter.html"),
    ("Work with me", "authority/"),
    ("Case studies", "case-studies/"),
    ("About", "about.html"),
]

def esc(s):
    return html.escape(s, quote=True)

NL_OG = "/assets/og-newsletter-4am.jpg"

def og_tags(img=None):
    if not img:
        return '<meta property="og:image" content="%s/og.png">' % SITE_URL
    u = SITE_URL + img
    return (
        '<meta property="og:image" content="{u}">\n'
        '<meta property="og:image:secure_url" content="{u}">\n'
        '<meta property="og:image:width" content="1200">\n'
        '<meta property="og:image:height" content="630">\n'
        '<meta property="og:image:type" content="image/jpeg">\n'
        '<meta property="og:image:alt" content="4 AM. For senior leaders who want to be known for what they know.">'
    ).format(u=u)

def tw_tags(img=None):
    t = '<meta name="twitter:card" content="summary_large_image">'
    return t + ('\n<meta name="twitter:image" content="%s%s">' % (SITE_URL, img) if img else "")

def page(title, desc, body, current, rel="", path="index.html", bodycls="", og_img=None):
    bodyattr = ' class="%s"' % bodycls if bodycls else ""
    _pf = ("anton", "bric-400", "inst-italic")
    preloads = "\n".join(
        '<link rel="preload" href="%sassets/fonts/%s.woff2" as="font" type="font/woff2" crossorigin>' % (rel, f)
        for f in _pf
    )
    nav = "".join(
        '<a href="%s%s"%s>%s</a>' % (rel, h, ' aria-current="page"' if h == current else "", n)
        for n, h in NAV
    )
    cta = '<a class="btn" href="%s" target="_blank" rel="noopener">Book a clarity call</a>' % TOPMATE_CALL
    socials = "".join(
        '<li><a href="%s" target="_blank" rel="noopener">%s<span>%s</span></a></li>' % (u, icon(k), esc(n))
        for n, u, k in SOCIALS
    )
    socials += '<li><a href="mailto:%s">%s<span>%s</span></a></li>' % (EMAIL, icon("mail"), EMAIL)
    links = "".join('<li><a href="%s%s">%s</a></li>' % (rel, h, n) for n, h in FOOT_PAGES)
    full_title = title if "Voice of Becoming" in title else "%s · The Voice of Becoming Studio" % title
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(full_title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="theme-color" content="#141414">
<meta property="og:type" content="website">
<meta property="og:site_name" content="The Voice of Becoming Studio">
<meta property="og:title" content="{esc(full_title)}">
<meta property="og:description" content="{esc(desc)}">
{og_tags(og_img)}
<meta property="og:url" content="{SITE_URL}/{path}">
{tw_tags(og_img)}
<link rel="canonical" href="{SITE_URL}/{path}">
<link rel="icon" href="{rel}assets/img/favicon.png">
{preloads}
<link rel="stylesheet" href="{rel}assets/styles.css?v={ASSET_V}">
<script>document.documentElement.classList.add("js");setTimeout(function(){{if(!window.__vob)document.documentElement.classList.remove("js")}},4000)</script>
</head>
<body{bodyattr}>
<a class="skip" href="#main">Skip to content</a>
<div class="progress" aria-hidden="true"></div>
<header class="site-header">
 <div class="wrap bar">
  <a class="brand" href="{rel}index.html" aria-label="The Voice of Becoming Studio, home"><span class="brand-mark">VOB</span><span>The Voice of Becoming<small>Studio · Fathima Samreen</small></span></a>
  <nav class="nav" aria-label="Main">{nav}{cta}</nav>
  <details class="menu"><summary>Menu</summary><nav aria-label="Main (mobile)">{nav}{cta}</nav></details>
 </div>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
 <div class="wrap">
  <div class="foot-cta">
   <div class="foot-cta-copy">
    <span class="eyebrow">Get 4 AM</span>
    <p class="foot-cta-line">One letter a week for senior leaders who want to be <span class="serif">known for what they know.</span></p>
    <p class="small">Free. Your first letter comes with my Articulation Workbook.</p>
   </div>
   <a class="btn" href="{SUBSTACK_SUBSCRIBE}" target="_blank" rel="noopener">Subscribe</a>
  </div>
  <div class="foot-grid">
   <div class="foot-brand">
    <a class="brand" href="{rel}index.html"><span class="brand-mark">VOB</span><span>The Voice of Becoming Studio<small>Fathima Samreen · Ghostwriter, brand &amp; book strategist</small></span></a>
    <p class="foot-mission">Visibility for senior leaders in the AI era. Built from Warangal, for leaders around the world.</p>
   </div>
   <div class="foot-col">
    <h2>Pages</h2>
    <ul class="foot-links">{links}</ul>
   </div>
   <div class="foot-col">
    <h2>Connect</h2>
    <ul class="socials">{socials}</ul>
   </div>
   <div class="foot-col">
    <h2>Contact</h2>
    <ul class="foot-links">
     <li><a href="{TOPMATE_CALL}" target="_blank" rel="noopener">Book a clarity call</a></li>
     <li><a href="{SUBSTACK}" target="_blank" rel="noopener">Read 4 AM</a></li>
     <li><a href="mailto:{EMAIL}">{EMAIL}</a></li>
    </ul>
    <p class="small foot-loc">Built from Warangal, for leaders around the world.</p>
   </div>
  </div>
 </div>
 <div class="foot-bottom"><div class="wrap foot-bottom-in"><span>© {TODAY.year} Fathima Samreen</span><span>The Voice of Becoming Studio</span></div></div>
</footer>
<script src="{rel}assets/site.js?v={ASSET_V}" defer></script>
</body>
</html>
"""

# ---------- markdown (small, safe subset) ----------
def inline(s):
    s = esc(s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"\*(.+?)\*", r"<em>\1</em>", s)
    s = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+|[^)\s]+)\)", r'<a href="\2">\1</a>', s)
    return s

def md(text):
    out, ul, ol = [], [], []
    def flush():
        if ul:
            out.append("<ul>" + "".join(f"<li>{inline(x)}</li>" for x in ul) + "</ul>")
            ul.clear()
        if ol:
            out.append("<ol>" + "".join(f"<li>{inline(x)}</li>" for x in ol) + "</ol>")
            ol.clear()
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = [l.rstrip() for l in block.splitlines() if l.strip()]
        if all(l.startswith("- ") for l in lines):
            flush()
            ul.extend(l[2:] for l in lines)
            flush()
        elif all(re.match(r"^\d+\.\s", l) for l in lines):
            flush()
            ol.extend(re.sub(r"^\d+\.\s", "", l) for l in lines)
            flush()
        elif len(lines) == 1 and lines[0].startswith("## "):
            flush()
            out.append(f"<h2>{inline(lines[0][3:])}</h2>")
        else:
            flush()
            out.append("<p>" + "<br>".join(inline(l) for l in lines) + "</p>")
    flush()
    return "\n".join(out)

def load_posts():
    posts = []
    for path in sorted(glob.glob(os.path.join(ROOT, "content", "posts", "*.md"))):
        raw = open(path, encoding="utf-8").read()
        m = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", raw, re.S)
        meta, body = (m.group(1), m.group(2)) if m else ("", raw)
        d = {}
        for line in meta.splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                d[k.strip()] = v.strip()
        d["slug"] = os.path.splitext(os.path.basename(path))[0]
        d["body"] = body.strip()
        d["d"] = datetime.date.fromisoformat(d.get("date", "2026-01-01"))
        posts.append(d)
    return sorted(posts, key=lambda p: p["d"], reverse=True)

def nice(d):
    return d.strftime("%-d %B %Y")

def read_mins(t):
    return max(1, round(len(t.split()) / 200))

# ---------- shared verified testimonials ----------
TESTIMONIALS = [
    ("The ideas and experiences in the book were mine, but she helped me shape them into something people could truly connect with … she helped turn the book into a complete authority platform.", "Parvez Siraj", "VP, Lupin · author &amp; speaker", "parvez.jpg"),
    ("We hired Fathima and her team as our marketing manager. She really helped us find our brand voice and set us up for success.", "Negar Farahmand", "CEO, AHX Partners · ex-Accenture MD", "negar.jpg"),
    ("She takes the time to carefully understand the objectives of each piece of content … She has been a true gift to our team, and our growth on social media.", "Bhavna Toor", "Founder &amp; CEO, Shenomics", "bhavna.webp"),
    ("I thank Fathima Samreen, my ghostwriter, who has done an exceptional job of framing the entire story so beautifully and deftly weaving my thoughts into words.", "Akhauri Mritunjay Kumar", "Author, <em>Rekha Dares to Dream Again</em> (from the book's acknowledgements)", None),
    ("Fathima has done a wonderful job of designing and optimizing my LinkedIn profile … I strongly recommend her as a dedicated, professional and capable artist.", "Dr. Sujata Sinha", "LinkedIn profile client", None),
    ("She found the perfect balance between content creation and Art. She possesses a unique way with words and an insatiable passion for writing.", "Shijohn Williams", "Client", None),
]

def testimonials(rel="", n=6):
    cards = []
    for q, who, role, img in TESTIMONIALS[:n]:
        face = (
            '<img src="%sassets/img/%s" alt="" width="48" height="48">' % (rel, img)
            if img
            else '<span class="initial" aria-hidden="true">%s</span>' % ("".join(w[0] for w in re.sub(r"&amp;|Dr\.", "", who).split()[:2]))
        )
        cards.append(f'<figure class="card quote"><blockquote>{q}</blockquote><figcaption>{face}<span><strong>{who}</strong>{role}</span></figcaption></figure>')
    return '<div class="grid g3 quotes">%s</div>' % "".join(cards)

# ---------- pages ----------
def home(posts):
    read_more = ""
    if posts:
        cards = "".join(
            f'<a class="post-card" href="blog/{p["slug"]}.html"><span class="meta"><span class="tag">{esc(p.get("tag","Note"))}</span> · {nice(p["d"])}</span><h3>{esc(p["title"])}</h3><p>{esc(p["summary"])}</p></a>'
            for p in posts
        )
        read_more = f'<section id="articles"><div class="wrap"><div class="section-head"><span class="eyebrow">Writing</span><h2 class="display">From the <span class="red">desk.</span></h2></div><div class="post-list">{cards}</div></div></section>'
    body = f"""
<section class="hero"><div class="wrap hero-grid">
 <div class="hero-copy">
  <span class="eyebrow">The Voice of Becoming Studio</span>
  <h1 class="display">Visibility for senior leaders <span class="red">in the AI era</span></h1>
  <p class="lead">You have 20 or 30 years of expertise. I turn it into content, books and AI systems that sound like you, so the right people know what you stand for.</p>
  <div class="btns">
   <a class="btn" href="{TOPMATE_CALL}" target="_blank" rel="noopener">Book a clarity call</a>
   <a class="btn ghost" href="{SUBSTACK}" target="_blank" rel="noopener">Read 4 AM, my weekly letter</a>
  </div>
  <div class="award-chip"><b>SIWAA 2025</b> award winner · South India Women Achievers</div>
 </div>
 <div class="hero-photo hero-cut"><img src="assets/img/fathima-hero-cutout.webp" alt="Fathima Samreen, founder of The Voice of Becoming Studio" width="872" height="1055" fetchpriority="high"></div>
</div>
<div class="wordmark" aria-hidden="true"><span>Voice of Becoming</span></div>
<div class="wordmark wm-o" aria-hidden="true"><span>Voice of Becoming</span></div>
</section>

<div class="stats" role="list">
 <div role="listitem"><strong data-count="7" data-suffix="+">7+</strong><span>years ghostwriting</span></div>
 <div role="listitem"><strong data-count="4000" data-suffix="+">4,000+</strong><span>newsletter members built</span></div>
 <div role="listitem"><strong data-count="105" data-suffix="K+">105K+</strong><span>LinkedIn followers grown</span></div>
 <div role="listitem"><strong data-count="4">4</strong><span>pillars of authority</span></div>
</div>

<div class="marquee" aria-hidden="true">
 <div class="mq-row mq-co"><div class="mq-track"><span><em>Lupin</em> <b>&middot;</b> Chief of Staff <b class="ar">&rarr;</b> VP &amp; 4,000+ newsletter</span><i>✦</i><span><em>Shenomics</em> <b>&middot;</b> 36K <b class="ar">&rarr;</b> 105K+ followers</span><i>✦</i><span><em>AHX Partners</em> <b>&middot;</b> +100 paid members</span><i>✦</i><span><em>Dott 360</em> <b>&middot;</b> Full-length book</span><i>✦</i><span><em>Lupin</em> <b>&middot;</b> Chief of Staff <b class="ar">&rarr;</b> VP &amp; 4,000+ newsletter</span><i>✦</i><span><em>Shenomics</em> <b>&middot;</b> 36K <b class="ar">&rarr;</b> 105K+ followers</span><i>✦</i><span><em>AHX Partners</em> <b>&middot;</b> +100 paid members</span><i>✦</i><span><em>Dott 360</em> <b>&middot;</b> Full-length book</span><i>✦</i></div></div>
 <div class="mq-row rev"><div class="mq-track"><span>Strategy</span><i>✦</i><span>Psychology</span><i>✦</i><span>Narrative</span><i>✦</i><span>Executive Presence</span><i>✦</i><span>Strategy</span><i>✦</i><span>Psychology</span><i>✦</i><span>Narrative</span><i>✦</i><span>Executive Presence</span><i>✦</i><span>Strategy</span><i>✦</i><span>Psychology</span><i>✦</i><span>Narrative</span><i>✦</i><span>Executive Presence</span><i>✦</i></div></div>
</div>

<section class="feat feat-r"><div class="feat-photo" style="--fp:50% 5%"><img src="assets/img/fathima-desk.jpg" alt="Fathima Samreen writing at her desk" width="640" height="1137" loading="lazy"></div>
<div class="wrap feat-grid">
 <div class="feat-copy">
  <span class="eyebrow">The problem</span>
  <h2 class="display">The articulation <span class="red">gap.</span></h2>
  <p class="lead">Inside a company, the org chart introduces you and your title explains what you do. Step out to build a portfolio career, a board role or your own practice, and nobody is introducing you anymore.</p>
  <p>The thinking is still sharp. The words haven't caught up yet. I call it <strong>the articulation gap</strong>, and closing it is most of my work.</p>
 </div>
</div></section>

<section class="sand"><div class="wrap">
 <div class="section-head">
  <span class="eyebrow">What I build</span>
  <h2 class="display">An authority ecosystem <span class="red">around your expertise.</span></h2>
  <p class="lead">I build an authority ecosystem around your expertise. It has three parts.</p>
 </div>
 <div class="grid g3">
  <article class="card"><span class="num">01</span><h3>Your message.</h3><p>What you're known for, in one line people can repeat.</p></article>
  <article class="card"><span class="num">02</span><h3>Your content system.</h3><p>Posts, a newsletter and an AI writing setup trained on your own words, so you stay visible without it taking over your week.</p></article>
  <article class="card"><span class="num">03</span><h3>Your asset.</h3><p>A framework, a guide or a book. The thing people keep after they've scrolled past.</p></article>
 </div>
</div></section>

<section><div class="wrap">
 <div class="section-head">
  <span class="eyebrow">Proof</span>
  <h2 class="display">Real leaders. <span class="red">Real results.</span></h2>
 </div>
 <div class="grid g3">
  <article class="card proof-card">
   <span class="meta">Lupin · Parvez Siraj</span>
   <span class="big">4,000+</span>
   <p>For a Chief of Staff at a global pharmaceutical company, I wrote the book, built the framework and then the content system. His newsletter grew to 4,000+ members.</p>
  </article>
  <article class="card proof-card">
   <span class="meta">Shenomics · Bhavna Toor</span>
   <span class="big">36K → 105K+</span>
   <p>For another client, I grew LinkedIn from 36K to 105K+ followers.</p>
  </article>
  <article class="card proof-card">
   <span class="meta">Clients &amp; recognition</span>
   <span class="big">SIWAA 2025</span>
   <p>Clients include Shenomics, Dott 360, Lupin and AHX Partners. SIWAA 2025 award winner.</p>
  </article>
 </div>
 <div class="btns"><a class="btn ghost" href="case-studies/">See the case studies</a></div>
</div></section>

<section class="sand"><div class="wrap">
 <div class="section-head">
  <span class="eyebrow">Ways to work together</span>
  <h2 class="display">Pick how <span class="red">we build it.</span></h2>
 </div>
 <div class="grid g3 offers">
  <article class="card offer">
   <span class="eyebrow">Build once · Run it yourself</span>
   <h3>14-Day Portfolio Visibility Setup</h3>
   <p>One 90-minute conversation. In 14 days I build your positioning, LinkedIn profile, framework, 12 posts and your own AI writing system.</p>
   <a class="btn" href="authority/#setup">14-Day Setup details</a>
  </article>
  <article class="card offer">
   <span class="eyebrow">Ongoing partnership</span>
   <h3>Done for you</h3>
   <p>I write and manage your content every month, while you build your business.</p>
   <a class="btn ghost" href="authority/#dfy">Done-for-you details</a>
  </article>
  <article class="card offer">
   <span class="eyebrow">Long-form asset</span>
   <h3>Books and frameworks</h3>
   <p>Your thinking, organised into a book people will read.</p>
   <a class="btn ghost" href="authority/#books">Book project details</a>
  </article>
 </div>
 <div class="btns"><a class="btn" href="authority/">See how it works</a></div>
</div></section>

<section><div class="wrap">
 <div class="section-head"><span class="eyebrow">What people say</span><h2 class="display">In their <span class="red">words.</span></h2></div>
 {testimonials("", 6)}
 <p class="swipe-hint">Swipe for more →</p>
</div></section>

<section class="sand feat feat-l"><div class="feat-photo" style="--fp:50% 8%"><img src="assets/img/fathima-standing.jpg" alt="Fathima Samreen in a maroon abaya, holding a book" width="754" height="1024" loading="lazy"></div>
<div class="wrap feat-grid">
 <div class="feat-copy">
  <span class="eyebrow">4 AM · Weekly letter</span>
  <h2 class="display">4 <span class="red">AM</span></h2>
  <p class="lead">For senior leaders who want to be known for what they know. One practical letter a week on visibility, writing in your own voice and using AI without sounding like AI. Free.</p>
  <p>Your first letter comes with my <strong>Articulation Workbook</strong>.</p>
  <div class="btns">
   <a class="btn" href="{SUBSTACK_SUBSCRIBE}" target="_blank" rel="noopener">Subscribe</a>
   <a class="btn ghost" href="newsletter.html">About 4 AM</a>
  </div>
 </div>
</div></section>

<section><div class="wrap"><div class="cta-band cta-solo">
 <div>
  <span class="eyebrow">Next step</span>
  <h2 class="display">Your expertise has done the work for years. Let's make sure people can see it.</h2>
  <div class="btns">
   <a class="btn" href="{TOPMATE_CALL}" target="_blank" rel="noopener">Book a clarity call</a>
   <a class="btn ghost" href="{SUBSTACK}" target="_blank" rel="noopener">Read 4 AM</a>
  </div>
 </div>
</div></div></section>
{read_more}
"""
    return page(
        "The Voice of Becoming Studio · Visibility for Senior Leaders in the AI Era",
        "Visibility for senior leaders in the AI era. Fathima Samreen turns 20 or 30 years of expertise into content, books and AI systems that sound like you.",
        body,
        "index.html",
        "",
        "",
    )

def authority():
    rel = "../"
    body = f"""
<section class="page-head ax-head"><div class="wrap">
 <span class="eyebrow">Work with me</span>
 <h1 class="display">Two ways to get known <span class="red">for what you know</span></h1>
 <p class="lead">Build it once and run it yourself, or hand it over and keep building your business.</p>
 <div class="btns">
  <a class="btn" href="#setup">14-Day Visibility Setup</a>
  <a class="btn ghost" href="#dfy">Done for you</a>
  <a class="btn ghost" href="#books">Books and frameworks</a>
 </div>
</div></section>

<section id="setup"><div class="wrap">
 <div class="section-head">
  <span class="eyebrow">Offer 1 · Build once, run it yourself</span>
  <h2 class="display">14-Day Portfolio <span class="red">Visibility Setup</span></h2>
  <p class="lead">For senior leaders who want their visibility built properly, then want to run it themselves.</p>
 </div>
 <div class="card offer-box" style="margin-bottom:28px">
  <span class="offer-tag">€1,000 · 4 places a month</span>
  <p class="lead" style="margin:0">You talk for 90 minutes. I build:</p>
  <ul class="checks" style="margin-top:8px">
   <li>Your positioning line: who you help and what you solve</li>
   <li>A rewritten LinkedIn profile: headline, About and Featured</li>
   <li>Your named framework</li>
   <li>Your Voice and Boundaries Charter: what you share and what stays yours</li>
   <li>10 career stories ready to post</li>
   <li>12 posts ready to publish and a 90-day plan</li>
   <li>Your own AI writing system, set up in your Claude account</li>
  </ul>
  <p style="margin-top:10px"><strong>Also included:</strong> a 30-day check-in on your posts, DM scripts and a workshop starter.</p>
  <div class="guarantee-box"><strong>My guarantee:</strong> if you're not proud to publish your posts by day 14, I keep working on them until you are.</div>
  <div class="btns" style="margin-top:16px">
   <a class="btn" href="{TOPMATE_CALL}" target="_blank" rel="noopener">Book a call to start</a>
  </div>
 </div>
</div></section>

<section class="sand" id="dfy"><div class="wrap">
 <div class="section-head">
  <span class="eyebrow">Offer 2 · Ongoing partnership</span>
  <h2 class="display">Done <span class="red">for you</span></h2>
  <p class="lead">For senior leaders who'd rather hand it over.</p>
 </div>
 <div class="grid g3" style="margin-bottom:28px">
  <article class="card"><span class="num">01</span><h3>Month 1</h3><p>LinkedIn strategy and a full profile rewrite.</p></article>
  <article class="card"><span class="num">02</span><h3>Every month</h3><p>One 60-minute conversation, 12 posts in your voice, scheduling and a short report.</p></article>
  <article class="card"><span class="num">03</span><h3>Add-ons</h3><p>Newsletters, books and design quoted separately.</p></article>
 </div>
 <div class="card offer-box">
  <p class="offer-price">From €1,500 a month · 3-month minimum · 3 clients at a time</p>
  <div class="btns" style="margin-top:10px">
   <a class="btn" href="{TOPMATE_CALL}" target="_blank" rel="noopener">Book a call</a>
  </div>
 </div>
</div></section>

<section id="books"><div class="wrap">
 <div class="section-head">
  <span class="eyebrow">Offer 3 · Long-form asset</span>
  <h2 class="display">Books and <span class="red">frameworks</span></h2>
  <p class="lead">Your years of thinking, organised into a book people will read, with a framework they'll remember. Every book project is quoted on its own.</p>
 </div>
 <div class="btns" style="margin-top:6px">
  <a class="btn" href="{TOPMATE_CALL}" target="_blank" rel="noopener">Tell me about your book</a>
  <a class="btn ghost" href="{rel}case-studies/">See the case studies</a>
 </div>
</div></section>

<section class="sand" id="how-it-starts"><div class="wrap">
 <div class="section-head">
  <span class="eyebrow">How it starts</span>
  <h2 class="display">Three simple <span class="red">steps.</span></h2>
 </div>
 <div class="grid g3">
  <article class="card"><span class="num">01</span><h3>Book a 20-minute clarity call.</h3><p>We talk about what you want to be known for.</p></article>
  <article class="card"><span class="num">02</span><h3>Choose your option.</h3><p>Setup, done for you or a book.</p></article>
  <article class="card"><span class="num">03</span><h3>We begin within a week.</h3><p>Your thinking, turned into a visibility system that sounds like you.</p></article>
 </div>
 <div class="btns">
  <a class="btn" href="{TOPMATE_CALL}" target="_blank" rel="noopener">Book a clarity call</a>
  <a class="btn ghost" href="{rel}case-studies/">See the case studies</a>
 </div>
</div></section>
"""
    return page(
        "Work with me · Two ways to get known for what you know",
        "Work with Fathima Samreen: 14-Day Portfolio Visibility Setup (€1,000), Done for you (from €1,500 a month), and Books and frameworks for senior leaders.",
        body,
        "authority/",
        rel,
        "authority/",
    )

def case_studies():
    rel = "../"
    body = f"""
<section class="page-head ax-head"><div class="wrap">
 <span class="eyebrow">Case studies</span>
 <h1 class="display">The work, and <span class="red">what it led to</span></h1>
 <p class="lead">A few of the leaders I've worked with, shared with their permission.</p>
</div></section>

<section class="sand" id="results"><div class="wrap">
 <div class="grid g2 ax-res">
  <article class="card ax-rc">
   <div class="ax-who"><img src="{rel}assets/img/parvez.jpg" alt="Parvez Siraj" width="56" height="56" loading="lazy"><div><strong>Parvez Siraj · From Chief of Staff to author</strong><span>VP, Lupin · author &amp; speaker</span></div></div>
   <div class="cs-meta">
    <p><strong>The leader:</strong> Chief of Staff at a global pharmaceutical company (now VP, Lupin).</p>
    <p><strong>The problem:</strong> Years of sharp judgement, known inside the company and almost nowhere else.</p>
   </div>
   <div class="ax-nums">
    <div><span class="big">Director → VP</span><p>at Lupin, via Chief of Staff</p></div>
    <div><span class="big"><span class="ax-cn" data-count="4500">4,500</span>+</span><p>subscribers to his ASCEND newsletter</p></div>
    <div><span class="big"><span class="ax-cn" data-count="800">800</span>+</span><p>members in his WhatsApp community</p></div>
   </div>
   <p class="ax-extra">A published book, a newsletter that grew past 4,000+ members, and a year on, his second book launched to a ready audience.</p>
   <h3 class="ax-did">What we built</h3>
   <ul class="ax-tactics">
    <li><span class="ax-tag-s">Framework</span>A named framework for how he works</li>
    <li><span class="ax-tag-s">Book</span>His first book, written from our conversations</li>
    <li><span class="ax-tag-s">Content</span>A content system, LinkedIn profile optimisation and his weekly ASCEND newsletter</li>
    <li><span class="ax-tag-s">Community</span>Starting his WhatsApp community, plus talks and paid speaking</li>
   </ul>
   <blockquote class="ax-rq">“She helped turn the book into a complete authority platform.”</blockquote>
  </article>

  <article class="card ax-rc">
   <div class="ax-who"><img src="{rel}assets/img/bhavna.webp" alt="Bhavna Toor" width="56" height="56" loading="lazy"><div><strong>Bhavna Toor · From 36K to 105K+ on LinkedIn</strong><span>Founder &amp; CEO, Shenomics</span></div></div>
   <div class="cs-meta">
    <p><strong>The leader:</strong> Founder &amp; CEO, Shenomics.</p>
    <p><strong>The problem:</strong> An offer that kept evolving, and a profile that had to tell the right story at every stage.</p>
   </div>
   <div class="ax-nums">
    <div><span class="big">36K → <span class="ax-cn" data-count="105" data-from="36">105</span>K+</span><p>LinkedIn followers, over 14 to 18 months of partnership</p></div>
   </div>
   <h3 class="ax-did">What we built</h3>
   <ul class="ax-tactics">
    <li><span class="ax-tag-s">Message</span>One clear message she wanted to be known for, updated each time her offer evolved</li>
    <li><span class="ax-tag-s">Profile</span>Ongoing LinkedIn profile optimisation and content design in her own voice</li>
    <li><span class="ax-tag-s">Rhythm</span>A steady publishing rhythm sustained across a 14 to 18 month partnership</li>
   </ul>
   <blockquote class="ax-rq">“She has been a true gift to our team, and our growth on social media.”</blockquote>
  </article>

  <article class="card ax-rc">
   <div class="ax-who"><img src="{rel}assets/img/negar.jpg" alt="Negar Farahmand" width="56" height="56" loading="lazy"><div><strong>Negar Farahmand · +100 paid members</strong><span>Ex-Accenture Managing Director · CEO, AHX Partners</span></div></div>
   <div class="cs-meta">
    <p><strong>The leader:</strong> Ex-Accenture Managing Director and CEO, AHX Partners.</p>
    <p><strong>The problem:</strong> A senior leader turned founder, building trust with a brand-new audience.</p>
   </div>
   <div class="ax-nums">
    <div><span class="big">+<span class="ax-cn" data-count="100">100</span></span><p>paid members added to her founder-led community</p></div>
   </div>
   <h3 class="ax-did">What we built</h3>
   <ul class="ax-tactics">
    <li><span class="ax-tag-s">Voice</span>Brand voice and positioning for senior professionals made redundant or at risk</li>
    <li><span class="ax-tag-s">Content</span>LinkedIn content strategy, design execution and profile optimisation in her voice</li>
   </ul>
   <blockquote class="ax-rq">“She really helped us find our brand voice and set us up for success.”</blockquote>
  </article>

  <article class="card ax-rc">
   <div class="ax-who"><div class="initial-lg" aria-hidden="true">D3</div><div><strong>Founder, Dott 360 · Full-length book</strong><span>Founder, Dott 360</span></div></div>
   <div class="cs-meta">
    <p><strong>The leader:</strong> Founder, Dott 360.</p>
    <p><strong>The problem:</strong> A founder's story and hard-won lessons that lived in his head, not yet on the page.</p>
   </div>
   <div class="ax-nums">
    <div><span class="big">Full book</span><p>a complete, full-length book manuscript written end to end</p></div>
   </div>
   <h3 class="ax-did">What we built</h3>
   <ul class="ax-tactics">
    <li><span class="ax-tag-s">Story</span>Deep conversations to draw out his lived decisions and lessons</li>
    <li><span class="ax-tag-s">Book</span>Complete chapter architecture and full-length manuscript, from first idea to final page</li>
   </ul>
  </article>
 </div>

 <div class="clients-bar">
  <span class="eyebrow">Clients</span>
  <ul class="clients-list">
   <li>Shenomics</li>
   <li>Dott 360</li>
   <li>Lupin</li>
   <li>AHX Partners</li>
  </ul>
 </div>
</div></section>

<section><div class="wrap">
 <div class="section-head"><span class="eyebrow">What people say</span><h2 class="display">In their <span class="red">words.</span></h2></div>
 {testimonials(rel, 6)}
 <p class="swipe-hint">Swipe for more →</p>
</div></section>

<section class="sand"><div class="wrap"><div class="cta-band cta-solo">
 <div>
  <span class="eyebrow">Next step</span>
  <h2 class="display">Want to see what this could look like for you?</h2>
  <div class="btns">
   <a class="btn" href="{TOPMATE_CALL}" target="_blank" rel="noopener">Book a clarity call</a>
   <a class="btn ghost" href="{rel}authority/">See how we work</a>
  </div>
 </div>
</div></div></section>
"""
    return page(
        "Case studies · The work, and what it led to",
        "Client case studies from The Voice of Becoming Studio: Lupin (Parvez Siraj), Shenomics (Bhavna Toor), AHX Partners (Negar Farahmand) and Dott 360.",
        body,
        "case-studies/",
        rel,
        "case-studies/",
    )

def about():
    body = f"""
<section class="page-head feat feat-r"><div class="feat-photo" style="--fp:50% 8%"><img src="assets/img/fathima-standing.jpg" alt="Fathima Samreen in a maroon abaya, holding a book" width="754" height="1024" fetchpriority="high"></div>
<div class="wrap feat-grid">
 <div class="feat-copy">
  <span class="eyebrow">About</span>
  <h1 class="display">Hi, I'm <span class="red">Fathima Samreen</span></h1>
  <p class="lead">For 7+ years I've been the writer behind senior leaders' books, LinkedIn posts and newsletters. Most of what I've written carries someone else's name. I chose that.</p>
 </div>
</div></section>

<section class="sand"><div class="wrap prose" style="max-width:780px">
 <p>What I didn't expect was how many brilliant leaders are invisible without choosing it. Decades of judgement, and outside their organisation, nobody can say what they stand for.</p>
 <p>That's why I started <strong>The Voice of Becoming Studio</strong>.</p>

 <div class="about-block">
  <h2>How I work</h2>
  <p>I start with a conversation. I ask about your decisions, the calls you got wrong and what you want to be known for. Then I organise your thinking into a message, a body of content and sometimes a book.</p>
  <p>Under all of it are four things I work on with every client: strategy, psychology, narrative and executive presence.</p>
  <div class="about-pillars">
   <div class="about-pillar"><span>01</span>Strategy</div>
   <div class="about-pillar"><span>02</span>Psychology</div>
   <div class="about-pillar"><span>03</span>Narrative</div>
   <div class="about-pillar"><span>04</span>Executive presence</div>
  </div>
  <p>I use AI every day. For each client I build an AI writing system trained on their own stories and voice, so the first draft starts from them. The judgement stays theirs.</p>
 </div>

 <div class="about-block">
  <h2>Where I work from</h2>
  <p>I'm self-taught, and I run my studio from Warangal, in Telangana, India, for leaders around the world. I build it around my family and my faith.</p>
 </div>

 <div class="about-block">
  <h2>What I'm writing</h2>
  <p>My book, <strong>What's Your Aukaath?</strong>, is about knowing your worth and owning your place. Aukaath is an Urdu word most people hear as an insult. I'm taking it back.</p>
 </div>

 <div class="about-block">
  <h2>Recognition</h2>
  <p><strong>SIWAA 2025</strong> award winner.</p>
 </div>

 <div class="btns" style="margin-top:34px">
  <a class="btn" href="{TOPMATE_CALL}" target="_blank" rel="noopener">Book a clarity call</a>
  <a class="btn ghost" href="{SUBSTACK}" target="_blank" rel="noopener">Read 4 AM</a>
 </div>
</div></section>
"""
    return page(
        "About · Fathima Samreen",
        "Hi, I'm Fathima Samreen. For 7+ years I've been the writer behind senior leaders' books, LinkedIn posts and newsletters. Founder of The Voice of Becoming Studio.",
        body,
        "about.html",
        "",
        "about.html",
    )

def newsletter():
    body = f"""
<section class="am4 am4-nl" aria-label="4 AM, the weekly letter"><span class="am4-glow" aria-hidden="true"></span>
<span class="am4-eb">Weekly letter · Free workbook</span>
<div class="am4-stage">
 <p class="am4-word"><span class="am4-n">4</span><span class="am4-am">AM</span></p>
 <img class="am4-cut" src="assets/img/fathima-hero-cutout.webp" alt="Fathima Samreen" width="872" height="1055" fetchpriority="high">
 <div class="am4-copy"><div class="l"><p class="am4-tag">For senior leaders who want to be known for what they know.</p></div></div>
</div></section>

<section class="hero"><div class="wrap hero-grid">
 <div class="hero-copy">
  <span class="eyebrow">4 AM · Substack newsletter</span>
  <h1 class="display">Get 4 AM <span class="red">every week.</span></h1>
  <p class="lead">For senior leaders who want to be known for what they know.</p>
  <div class="sub-card" id="join">
   <p><strong>Every week:</strong> one practical idea on visibility, writing in your own voice and using AI without sounding like AI.</p>
   <p><strong>Once a month:</strong> The Aukaath Letter, a longer essay on worth, voice and owning your place.</p>
   <p class="small">Free. Your first letter comes with my Articulation Workbook.</p>
   <div class="btns" style="margin-top:6px">
    <a class="btn btn-xl" href="{SUBSTACK_SUBSCRIBE}" target="_blank" rel="noopener">Subscribe on Substack →</a>
    <a class="btn ghost" href="{SUBSTACK}" target="_blank" rel="noopener">Read 4 AM</a>
   </div>
  </div>
 </div>
 <div class="nl-mock" role="img" aria-label="A laptop screen showing a 4 AM letter from Fathima">
  <span class="nl-glow" aria-hidden="true"></span>
  <div class="lap"><div class="lap-lid"><span class="lap-cam" aria-hidden="true"></span><div class="lap-screen"><div class="mail">
   <div class="mail-bar"><i></i><i></i><i></i><span>Inbox</span></div>
   <div class="mail-head"><span class="mail-av">F</span><div class="mail-from"><b>Fathima Samreen</b><small>4 AM · Weekly letter</small></div></div>
   <p class="mail-subj">Why I'm writing 4 AM</p>
   <div class="mail-body">
    <p class="mail-mark">4 AM</p>
    <p class="mail-h">Turn that worried hour into a building hour.</p>
    <p class="mail-p">Most senior leaders I know have met 4 AM. The restructure has been announced. The title you held for years suddenly feels temporary.</p>
    <p class="mail-p">One clear idea a week, for the version of you that's taking shape.</p>
    <p class="mail-sign">Fathima</p>
   </div>
  </div></div></div>
  <div class="lap-base"><span></span></div></div>
 </div>
</div></section>

<section class="sand"><div class="wrap why-4am">
 <div class="section-head">
  <span class="eyebrow">Why 4 AM</span>
  <h2 class="display">From worried hour to <span class="red">building hour.</span></h2>
 </div>
 <p>Most senior leaders I know have met 4 AM.</p>
 <p>It's the hour you wake up and can't get back to sleep. The restructure has been announced. The title you held for years suddenly feels temporary. You're rewriting your CV in your head before the sun is up.</p>
 <p>I know that hour too. I'm up at 4 AM most days to pray, before the house wakes. For me, it's the most hopeful hour of the day, the hour I think most clearly.</p>
 <p class="why-pull">I want this letter to turn that worried hour into a building hour.</p>
 <p>One clear idea a week, for the version of you that's taking shape.</p>
</div></section>

<section><div class="wrap"><div class="signup">
 <img class="cover" src="assets/img/workbook.webp" alt="Cover of The Articulation Workbook" width="600" height="848" loading="lazy">
 <div>
  <span class="eyebrow">Welcome gift · Free</span>
  <h2 class="display">Your first letter comes with my <span class="red">Articulation Workbook.</span></h2>
  <p class="lead">Subscribe to 4 AM on Substack and get the Articulation Workbook in your welcome email. Free, every week, unsubscribe any time.</p>
  <a class="btn" href="{SUBSTACK_SUBSCRIBE}" target="_blank" rel="noopener">Subscribe on Substack</a>
 </div>
</div></div></section>
"""
    return page(
        "4 AM · Weekly letter for senior leaders",
        "4 AM: for senior leaders who want to be known for what they know. One practical letter a week on visibility, writing in your own voice and using AI without sounding like AI. Free. Your first letter comes with my Articulation Workbook.",
        body,
        "newsletter.html",
        "",
        "newsletter.html",
        og_img=NL_OG,
    )

def stub(target, title):
    t = SITE_URL + "/" + target
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{esc(title)} | Fathima Samreen</title>
<meta name="robots" content="noindex"><link rel="canonical" href="{t}">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="refresh" content="0; url={t}">
<script>location.replace("{t}");</script>
<style>body{{background:#141414;color:#F3E9DD;font-family:system-ui,sans-serif;display:grid;place-items:center;min-height:100vh;margin:0}}a{{color:#F3E9DD}}</style></head>
<body><p>Taking you to <a href="{t}">the right page</a>.</p></body></html>
"""

def blog_index(posts):
    return stub("index.html#articles", "Articles")

def calendar(events=None):
    return stub("index.html", "Calendar")

def freebies():
    return stub("newsletter.html", "4 AM")

def letter():
    t = SITE_URL + "/newsletter.html"
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>4 AM · The Voice of Becoming Studio</title>
<meta name="robots" content="noindex"><link rel="canonical" href="{t}">
<meta property="og:type" content="website"><meta property="og:site_name" content="The Voice of Becoming Studio">
<meta property="og:title" content="4 AM · For senior leaders who want to be known for what they know">
<meta property="og:description" content="One practical letter a week on visibility, writing in your own voice and using AI without sounding like AI. Free. Your first letter comes with my Articulation Workbook.">
<meta property="og:url" content="{t}">
{og_tags(NL_OG)}
{tw_tags(NL_OG)}
<meta http-equiv="refresh" content="0; url={t}"><meta name="viewport" content="width=device-width,initial-scale=1">
<script>location.replace("{t}");</script>
<style>body{{background:#141414;color:#F3E9DD;font-family:system-ui,sans-serif;display:grid;place-items:center;min-height:100vh;margin:0}}a{{color:#F3E9DD}}</style></head>
<body><p>Taking you to <a href="{t}">4 AM</a>.</p></body></html>
"""

def article(p, posts):
    others = [o for o in posts if o["slug"] != p["slug"]][:2]
    more = ""
    if others:
        more = '<section class="sand"><div class="wrap" style="max-width:860px"><span class="eyebrow">Keep reading</span><div class="post-list">%s</div></div></section>' % "".join(
            f'<a class="post-card" href="{o["slug"]}.html"><span class="meta">{nice(o["d"])}</span><h2>{esc(o["title"])}</h2><p>{esc(o["summary"])}</p></a>'
            for o in others
        )
    body = f"""
<article><section><div class="wrap article">
 <a href="../index.html" class="meta" style="text-decoration:none">← Home</a>
 <p class="meta" style="margin-top:22px"><span class="tag">{esc(p.get("tag","Article"))}</span> · {nice(p["d"])} · {read_mins(p["body"])} min read</p>
 <h1>{esc(p["title"])}</h1>
 <p class="lead" style="margin-bottom:34px">{esc(p["summary"])}</p>
 <div class="prose">{md(p["body"])}</div>
 <div class="card" style="display:flex;gap:18px;align-items:center;margin-top:44px;flex-wrap:wrap">
  <img src="../assets/img/fathima-avatar.jpg" alt="" width="72" height="72" style="width:72px;height:72px;border-radius:50%;object-fit:cover">
  <div style="flex:1;min-width:220px"><strong>Fathima Samreen</strong><br><span class="small">Founder, The Voice of Becoming Studio. Visibility for senior leaders in the AI era.</span></div>
  <a class="btn" href="{SUBSTACK_SUBSCRIBE}" target="_blank" rel="noopener">Subscribe to 4 AM</a>
 </div>
</div></section></article>
{more}
"""
    return page(p["title"], p["summary"], body, "", "../", "blog/%s.html" % p["slug"])

def main():
    posts = load_posts()
    out = {
        "index.html": home(posts),
        "authority/index.html": authority(),
        "case-studies/index.html": case_studies(),
        "about.html": about(),
        "newsletter.html": newsletter(),
        "chapter-two/index.html": open(os.path.join(os.path.dirname(__file__), "content", "chapter-two.html"), encoding="utf-8").read().replace("https://voiceofbecoming.com", SITE_URL),
    }
    os.makedirs(os.path.join(SITE, "authority"), exist_ok=True)
    os.makedirs(os.path.join(SITE, "case-studies"), exist_ok=True)
    os.makedirs(os.path.join(SITE, "letter"), exist_ok=True)
    os.makedirs(os.path.join(SITE, "chapter-two"), exist_ok=True)
    os.makedirs(os.path.join(SITE, "blog"), exist_ok=True)
    for old in glob.glob(os.path.join(SITE, "blog", "*.html")):
        os.remove(old)
    for p in posts:
        out["blog/%s.html" % p["slug"]] = article(p, posts)
    for name, h in out.items():
        open(os.path.join(SITE, name), "w", encoding="utf-8").write(h)
    # clean redirects for legacy & alternate URLs
    open(os.path.join(SITE, "case-studies.html"), "w", encoding="utf-8").write(stub("case-studies/", "Case studies"))
    open(os.path.join(SITE, "letter", "index.html"), "w", encoding="utf-8").write(letter())
    open(os.path.join(SITE, "blog.html"), "w", encoding="utf-8").write(blog_index(posts))
    open(os.path.join(SITE, "calendar.html"), "w", encoding="utf-8").write(calendar([]))
    open(os.path.join(SITE, "freebies.html"), "w", encoding="utf-8").write(freebies())
    urls = "".join("<url><loc>%s/%s</loc></url>" % (SITE_URL, n.replace("index.html", "")) for n in out)
    open(os.path.join(SITE, "sitemap.xml"), "w", encoding="utf-8").write(
        '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">%s</urlset>' % urls
    )
    open(os.path.join(SITE, "robots.txt"), "w", encoding="utf-8").write(
        "User-agent: *\nAllow: /\nSitemap: %s/sitemap.xml\n" % SITE_URL
    )
    print("built %d pages (%d articles) for %s" % (len(out), len(posts), SITE_URL))

if __name__ == "__main__":
    main()
