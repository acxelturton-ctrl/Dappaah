#!/usr/bin/env python3
"""Static site generator for Dapaah Management (talent management & creative agency).

All copy and data live in the dictionaries below; edit them and run:
    python3 build.py [output_dir]
Output defaults to ../dapaah-site/. No dependencies.

To add a real image, put responsive copies in static/assets/<folder>/ named
<name>-700.webp, <name>-1200.webp and <name>-1200.jpg, then set "img": "<folder>/<name>".
"""
import html, json, os, re, sys, shutil
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "dapaah-site"))
e = html.escape

# ---------------------------------------------------------------- config
C = {
    "brand": "Dapaah Management",
    "owner": "Keenan Danso-Dapaah",
    "domain": "https://www.dapaahmanagement.com",   # placeholder until the real domain is confirmed
    "email": "hello@dapaahmanagement.com",          # placeholder inquiry email
    "city": "Toronto",                                       # e.g. "London": used in titles, copy and schema when set
    "currency": "$",                                  # used in the budget ranges on the contact form
    "socials": {"Instagram": "", "TikTok": "", "LinkedIn": "", "YouTube": ""},
    "tagline": "Where talent meets opportunity.",
    "headline": "Managing talent. Creating opportunities. Building careers.",
    "intro": "Dapaah Management is an independent talent management and creative agency dedicated to developing artists, influencers and emerging talent. We bridge the gap between creativity, culture and opportunity through strategic management, creative direction and meaningful partnerships.",
    "form_endpoint": "",                              # Formspree / Netlify / own API URL when live
}

ABOUT = [
    "Dapaah Management was established to help talent realise their full potential, both creatively and professionally. We take a hands-on approach to building careers, developing personal brands and creating opportunities that align with each client's vision.",
    "Our approach combines management, creativity, strategy and industry relationships to help talent establish a lasting presence across music, sports, fashion and digital culture.",
]

TEAM = [  # actual team members only; leave unfilled roles out
    {"name": "Keenan Danso-Dapaah", "role": "Founder & CEO", "bio": "", "img": ""},
]

FOUNDER = {
    "title": "Founder & CEO, Dapaah Management",
    "intro": "A Toronto entrepreneur with Ghanaian roots, and the person behind Dapaah Management. He manages talent, shapes the creative and styles the looks himself.",
    "bio": [
        "Keenan Danso-Dapaah is a Toronto entrepreneur with Ghanaian roots. He has spent a lot of his life with his back against the wall, and it taught him to be resourceful, to keep going, and to believe things can work out even when they don't look like they will.",
        "That is where his mindset comes from. Where other people see limits, Keenan sees openings. He cares about real relationships, he opens doors that weren't there before, and he has a habit of making the unlikely happen.",
        "Music, fashion, sports and culture have always pulled him in, and they are the reason Dapaah Management exists. He built it on a simple idea: talent deserves more than representation. It deserves someone who actually believes in it.",
        "Keenan doesn't measure success by what he collects for himself. He measures it by the opportunities he creates, the people he lifts up and the impact that lasts long after the moment has passed.",
    ],
    "img": "founder/keenan",  # main portrait
    "gallery": ["", "", ""],  # more photos of Keenan
    "roles": ["Talent management", "Creative direction", "Styling and image development", "Brand partnerships"],
    "socials": {"Instagram": "https://www.instagram.com/kddapaah/"},
}

SERVICES = [
    {
        "slug": "talent-management", "short": "Management", "name": "Talent Management",
        "title": "Artist and influencer management",
        "desc": "Artist and influencer management from Dapaah Management: career development, music release strategy, personal brand development, strategic planning and industry relationships.",
        "lede": "Day-to-day management and long-term planning for artists, influencers and emerging talent, built around where each client wants their career to go.",
        "includes": ["Artist and influencer management", "Career development", "Music release strategies", "Personal brand development", "Strategic planning", "Industry relationships"],
        "img": "work/chrome-heart", "inquiry": "Representation",
        "faq": [
            ("Who do you manage?", "Artists, influencers, content creators and emerging talent across music and digital culture."),
            ("How do I apply for representation?", "Send an inquiry with your links, socials and a short note on where you are now and where you want to go. Choose Representation as the inquiry type."),
        ],
    },
    {
        "slug": "content-creation-creative-direction", "short": "Creative", "name": "Content Creation & Creative Direction",
        "title": "Content creation and creative direction",
        "desc": "Music video production, photography, videography, editing, AI-generated visuals, social content and campaign creative direction for artists and brands.",
        "lede": "From the concept to the final edit. We direct and produce the visuals that carry a release, a campaign or a personal brand.",
        "includes": ["Music video production", "Photography and videography", "Editing", "AI-generated visuals", "Social media content", "Campaigns and behind-the-scenes", "Visual storytelling"],
        "img": "", "inquiry": "Creative services",
        "faq": [
            ("Do you work with artists you don't manage?", "Yes. Creative services are open to artists, brands and collaborators. Choose Creative services when you get in touch."),
            ("What does an AI visuals project involve?", "A creative direction stage, image development and finishing, like the Chrome Heart artwork for connor."),
        ],
    },
    {
        "slug": "partnerships-opportunity-development", "short": "Partnerships", "name": "Partnerships & Opportunity Development",
        "title": "Brand partnerships and opportunity development",
        "desc": "Brand partnerships, sponsorships, influencer collaborations, campaign opportunities, bookings and industry outreach that open new revenue for talent.",
        "lede": "We find, pitch and negotiate the partnerships that fit, and turn attention into lasting revenue.",
        "includes": ["Business growth for coaches and creators", "Brand partnerships", "Sponsorships", "Influencer collaborations", "Campaign opportunities", "Networking and industry outreach", "Bookings", "Identifying revenue opportunities"],
        "img": "", "inquiry": "Partnerships",
        "faq": [
            ("We're a brand. Can we work with your talent?", "Yes. Send a partnership inquiry with the campaign, timing and budget and we will come back with fits from the roster."),
            ("Do you only work with your own roster?", "Partnership work mostly supports managed talent, but we are open to the right collaborations."),
        ],
    },
    {
        "slug": "styling-image-development", "short": "Styling", "name": "Styling & Image Development",
        "title": "Athlete and artist styling",
        "desc": "Personal and athlete styling, tunnel fits, music video wardrobe, editorial styling, event appearances and wardrobe curation from Dapaah Management.",
        "lede": "Styling at the intersection of fashion, sports and entertainment, for athletes, artists and cultural figures.",
        "includes": ["Personal and athlete styling", "Tunnel fits", "Music video wardrobe", "Editorial styling", "Event appearances", "Wardrobe curation", "Visual identity development"],
        "img": "", "inquiry": "Styling",
        "faq": [
            ("Do you style for one-off events?", "Yes. Event appearances, shoots and single looks are all welcome, alongside ongoing wardrobe work."),
            ("Where can I see styling work?", "On the Styling page, which shows selected looks with project context and credits."),
        ],
    },
]

TALENT = [  # current roster; confirm public representation and permissions before launch
    # videos: YouTube or Vimeo URLs. socials: {"Instagram": "https://..."}. img: portrait.
    {"slug": "jem", "name": "JEM", "role": "Artist management & creative direction", "img": "talent/jem",
     "about": "Recording artist managed by Dapaah Management, with creative direction and production on his music videos.",
     "we_do": ["Artist management", "Music video creative direction", "Production", "Release strategy"],
     "videos": ["https://drive.google.com/file/d/1x4u0onoiFL9otuhWijPNmGvJo8jeIzv5/view"], "socials": {"Instagram": "https://www.instagram.com/jjjjem/"}},
    {"slug": "connor", "name": "connor.", "role": "Artist management & visual production", "img": "work/chrome-heart",
     "about": "Recording artist managed by Dapaah Management, including the visual world around his releases, starting with Chrome Heart.",
     "we_do": ["Artist management", "AI visuals", "Cover art and creative direction", "Release visuals"], "videos": [], "socials": {"Instagram": "https://www.instagram.com/connor.makesmusic/"}},
    {"slug": "jmaegotmeright", "name": "jmaeGotMeRight", "role": "Fitness coach. Brand development & content strategy", "img": "talent/jmae-portrait",
     "about": "Fitness coach and founder of The Get Right Club, a personal training and nutrition programme. Dapaah Management helps him grow the business: building the JMAE Got Me Right brand, planning content and finding new client and partnership opportunities.",
     "we_do": ["Business growth", "Personal brand development", "Content strategy", "Partnership opportunities"], "videos": [],
     "socials": {"Instagram": "https://www.instagram.com/jmaegotmeright/"}},
]

PAST = [
    {"slug": "mookie-moodz", "name": "Mookie Moodz", "org": "House of Laughter Entertainment", "role": "Former talent management client", "img": "",
     "text": "Dapaah Management supported his development as a digital content creator and livestream personality through management, brand outreach, opportunity development and content production.",
     "we_do": ["Talent management", "Brand outreach", "Opportunity development", "Content production"], "videos": [], "socials": {}},
]

STYLING = [  # styling credits only; do not imply management or endorsement
    {"name": "Frances Tiafoe", "role": "Professional tennis athlete", "credit": "Athlete styling", "img": ""},
    {"name": "Nick Kyrgios", "role": "Professional tennis athlete", "credit": "Athlete styling", "img": ""},
]

WORK = [
    {"slug": "chrome-heart", "title": "Chrome Heart", "client": "connor.", "kind": "Creative direction", "talent": "connor",
     "contribution": "AI visuals and creative direction", "img": "work/chrome-heart",
     "text": "Cover artwork for connor.'s Chrome Heart: an x-ray study with a chrome heart at its centre, framed like a cardiac scan."},
    {"slug": "jem-music-videos", "title": "JEM music videos", "client": "JEM", "kind": "Creative direction", "talent": "jem",
     "contribution": "Creative direction and production", "img": "", "text": "Music video creative direction and production for JEM."},
    {"slug": "mookie-moodz", "title": "Mookie Moodz", "client": "House of Laughter Entertainment", "kind": "Management", "talent": "mookie-moodz",
     "contribution": "Past management and content projects", "img": "", "text": "Management and content projects from Mookie Moodz's time with Dapaah Management."},
    {"slug": "the-get-right-club", "title": "The Get Right Club", "client": "The Get Right Club", "kind": "Branding", "talent": "jmaegotmeright",
     "contribution": "Branding and development", "img": "work/get-right-club", "natural": True,
     "text": "The Get Right Club is JMAE's personal training and nutrition programme: two coaching packages, Get Right and Stay Right, built around training, nutrition, progress, accountability and community. Dapaah Management supports the brand and its growth."},
    {"slug": "athlete-styling", "title": "Athlete styling portfolio", "client": "Professional athletes", "kind": "Styling",
     "contribution": "Fashion and styling", "img": "", "text": "Selected athlete styling: tunnel fits, event looks and editorial wardrobe."},
    {"slug": "music-release-campaigns", "title": "Music release campaigns", "client": "Managed artists", "kind": "Management",
     "contribution": "Artist development", "img": "", "text": "Release strategy and campaign rollouts for managed artists."},
]

INQUIRY = ["Representation", "Partnerships", "Creative services", "Styling"]
NAV = [("About", "about.html"), ("Services", "services.html"), ("Talent", "talent.html"),
       ("Styling", "styling.html"), ("Selected Work", "work.html"), ("Contact", "contact.html")]


# ---------------------------------------------------------------- helpers
def where():
    return f" in {C['city']}" if C["city"] else ""


def pic(img, alt, prefix, eager=False):
    """Responsive image if we have one, otherwise a charcoal placeholder naming what goes there."""
    if not img:
        return f'<div class="ph" role="img" aria-label="{e(alt)}"><span>{e(alt)}</span></div>'
    b = f"{prefix}assets/{e(img)}"
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return (f'<picture><source type="image/webp" srcset="{b}-700.webp 700w, {b}-1200.webp 1200w" sizes="(max-width: 800px) 100vw, 50vw">'
            f'<img src="{b}-1200.jpg" alt="{e(alt)}" width="1200" height="1200" {load} decoding="async"></picture>')


def ld(obj):
    return f'<script type="application/ld+json">{json.dumps(obj, ensure_ascii=False)}</script>'


def org():
    d = {"@context": "https://schema.org", "@type": "Organization", "@id": C["domain"] + "/#org",
         "name": C["brand"], "url": C["domain"] + "/", "email": C["email"], "slogan": C["tagline"],
         "description": C["intro"], "logo": C["domain"] + "/assets/brand/logo-black.png",
         "founder": {"@type": "Person", "name": C["owner"]},
         "knowsAbout": ["Talent management", "Artist management", "Influencer management", "Creative direction",
                        "Brand partnerships", "Athlete styling"]}
    same = [u for u in C["socials"].values() if u]
    if same:
        d["sameAs"] = same
    if C["city"]:
        d["areaServed"] = C["city"]
    return d


def header(prefix, active):
    links = "".join(f'<a href="{prefix}{h}"{" aria-current=\"page\"" if h == active else ""}>{t}</a>' for t, h in NAV[:-1])
    return (f'<header class="top"><a class="mark" href="{prefix}index.html"><img src="{prefix}assets/brand/logo-white.png" alt="{e(C["brand"])} home" width="900" height="301"></a>'
            f'<button class="menu" type="button" aria-expanded="false" aria-controls="nav">Menu</button>'
            f'<nav id="nav" aria-label="Main">{links}<a class="btn light sm" href="{prefix}contact.html">Work with us</a></nav></header>')


def footer(prefix):
    soc = "".join(f'<li><a href="{e(u)}" rel="me noopener">{n}</a></li>' for n, u in C["socials"].items() if u)
    svc = "".join(f'<li><a href="{prefix}services/{s["slug"]}.html">{e(s["name"])}</a></li>' for s in SERVICES)
    pages = "".join(f'<li><a href="{prefix}{h}">{t}</a></li>' for t, h in NAV[:1] + [("Founder", "founder.html")] + NAV[1:])
    return f'''<footer class="foot">
<div class="foot-cta wrap"><p class="huge">Let's create something <span class="em">meaningful.</span></p><a class="btn light" href="{prefix}contact.html">Start an inquiry</a></div>
<div class="cols wrap">
<div><img class="foot-logo" src="{prefix}assets/brand/logo-white.png" alt="{e(C["brand"])}" width="900" height="301" loading="lazy"><p>{e(C["tagline"])}</p></div>
<div><h2>Services</h2><ul>{svc}</ul></div>
<div><h2>Agency</h2><ul>{pages}</ul></div>
<div><h2>Inquiries</h2><p><a href="mailto:{e(C["email"])}">{e(C["email"])}</a></p>{f"<ul>{soc}</ul>" if soc else ""}</div>
</div>
<div class="fine wrap"><span>&copy; {date.today().year} {e(C["brand"])}. All rights reserved.</span><a href="{prefix}privacy.html">Privacy policy</a></div>
</footer>'''


PAGES = []


def page(path, title, desc, body, active="", schema=(), crumbs=None):
    prefix = "../" * path.count("/")
    url = C["domain"] + "/" + ("" if path == "index.html" else path)
    blocks = [org(), *schema]
    if crumbs:
        blocks.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": C["domain"] + "/" + u} for i, (n, u) in enumerate(crumbs)]})
    full = title if C["brand"] in title else f"{title} | {C['brand']}"
    doc = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full)}</title>
<meta name="claude:search" content="Website for an independent talent management and creative agency, with pages for services, the talent roster, athlete styling, selected work and an inquiry form. Black, off-white and charcoal with oversized editorial type and cinematic imagery.">
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{e(url)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{e(C["brand"])}">
<meta property="og:title" content="{e(full)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{e(url)}">
<meta property="og:image" content="{e(C["domain"])}/assets/brand/og.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0a0a0a">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@100..125,400..800&family=Instrument+Serif:ital@1&display=swap">
<link rel="stylesheet" href="{prefix}css/site.css">
<link rel="icon" href="{prefix}favicon.svg" type="image/svg+xml">
{chr(10).join(ld(b) for b in blocks)}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
{header(prefix, active)}
<main id="main">
{body}
</main>
{footer(prefix)}
<script src="{prefix}js/site.js" defer></script>
</body>
</html>
'''
    dest = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    open(dest, "w").write(doc)
    PAGES.append(path)


def head_block(h1, lede, kicker=""):
    k = f'<p class="kicker">{kicker}</p>' if kicker else ""
    return f'<section class="phead wrap">{k}<h1>{h1}</h1><p class="lede">{e(lede)}</p></section>'


def svc_cards(prefix):
    return '<ol class="pillars">' + "".join(
        f'<li><a href="{prefix}services/{s["slug"]}.html"><span class="n">{i:02d}</span><h3>{e(s["name"])}</h3>'
        f'<p>{e(", ".join(s["includes"][:4]))}.</p><span class="go">Explore &rarr;</span></a></li>'
        for i, s in enumerate(SERVICES, 1)) + "</ol>"


def work_cards(prefix, items, filt=False):
    out = []
    for w in items:
        dk = f' data-k="{e(w["kind"])}"' if filt else ""
        alt = f'{w["title"]}, {w["contribution"].lower()}' if w["img"] else f'{w["title"]}: project image to come'
        out.append(f'<a class="card"{dk} href="{prefix}work/{w["slug"]}.html"><div class="media{" fit" if w.get("natural") else ""}">{pic(w["img"], alt, prefix)}</div>'
                   f'<div class="meta"><h3>{e(w["title"])}</h3><p>{e(w["contribution"])}</p></div></a>')
    return f'<div class="cards{" all" if filt else ""}">' + "".join(out) + "</div>"


def talent_cards(prefix):
    return '<div class="roster">' + "".join(
        f'<a class="talent" href="{prefix}talent/{t["slug"]}.html"><div class="media tall">{pic(t["img"], ((t["name"] + " portrait") if "talent/" in t["img"] else ("Artwork for " + t["name"])) if t["img"] else (t["name"] + " portrait to come"), prefix)}</div>'
        f'<h3>{e(t["name"])}</h3><p>{e(t["role"])}</p><span class="go">View profile &rarr;</span></a>' for t in TALENT) + "</div>"


def video_block(t):
    if not t["videos"]:
        return '<div class="vids"><div class="ph vid-empty"><span>Videos coming soon</span></div></div>'
    out = []
    for u in t["videos"]:
        if not u.startswith("http"):  # self-hosted: "video/<name>" -> assets/video/<name>.mp4 (+ .jpg poster)
            out.append(f'<div class="vid"><video controls playsinline preload="metadata" poster="../assets/{e(u)}.jpg"><source src="../assets/{e(u)}.mp4" type="video/mp4"></video></div>')
            continue
        if "youtu" in u:
            vid = u.rstrip("/").split("v=")[-1].split("&")[0].split("/")[-1]
            src, where_ = f"https://www.youtube-nocookie.com/embed/{vid}?autoplay=1", "YouTube"
        elif "drive.google.com/file/d/" in u:
            fid = u.split("/file/d/")[1].split("/")[0]
            src, where_ = f"https://drive.google.com/file/d/{fid}/preview", "Google Drive"
        elif "vimeo" in u:
            vid = u.rstrip("/").split("/")[-1]
            src, where_ = f"https://player.vimeo.com/video/{vid}?autoplay=1", "Vimeo"
        else:
            src, where_ = u, "the web"
        out.append(f'<div class="vid"><button type="button" data-src="{e(src)}" aria-label="Play video">Play</button><a href="{e(u)}" rel="noopener">Watch on {where_}</a></div>')
    return '<div class="vids">' + "".join(out) + "</div>"


def profile(t, former=False):
    socials = "".join(f'<li><a href="{e(u)}" rel="noopener">{e(n)}</a></li>' for n, u in t["socials"].items() if u)
    work = [w for w in WORK if w.get("talent") == t["slug"]]
    alt = ((t["name"] + " portrait") if "talent/" in t["img"] else ("Artwork for " + t["name"])) if t["img"] else (t["name"] + " portrait to come")
    tag = '<p class="kicker"><a href="../talent.html">Talent</a> / Past collaboration</p>' if former else '<p class="kicker"><a href="../talent.html">Talent</a></p>'
    role = f'{t["org"]}. {t["role"]}' if former else t["role"]
    blurb = t["text"] if former else t["about"]
    inq = "Representation" if former else "Partnerships"
    page(f'talent/{t["slug"]}.html', f'{t["name"]}: {role}', f'{t["name"]}, {role.lower()}. {blurb}'[:300],
         f'''<section class="phead wrap profile">{tag}<div class="ptop"><div><h1>{re.sub(r"(?<=[a-z])(?=[A-Z])", "<wbr>", e(t["name"]))}</h1><p class="sub big-sub">{e(role)}</p>
<p class="lede">{e(blurb)}</p>
{f'<ul class="chips">{socials}</ul>' if socials else ""}
<p class="actions"><a class="btn light" href="../contact.html?type={inq}">Business inquiries</a></p></div>
<div class="media tall">{pic(t["img"], alt, "../", eager=True)}</div></div></section>
<section class="band wrap two"><h2>{"What we did" if former else "What we do together"}</h2><ul class="ticks">{"".join(f"<li>{e(x)}</li>" for x in t["we_do"])}</ul></section>
<section class="band wrap"><div class="split"><h2>Videos</h2></div>{video_block(t)}</section>
{f'<section class="band wrap"><div class="split"><h2>Work</h2></div>{work_cards("../", work)}</section>' if work else ""}''',
         "talent.html", schema=[{"@context": "https://schema.org", "@type": "ProfilePage", "mainEntity": {"@type": "Person", "name": t["name"], "description": role,
                                 **({"sameAs": [u for u in t["socials"].values() if u]} if any(t["socials"].values()) else {})}}],
         crumbs=[("Home", ""), ("Talent", "talent.html"), (t["name"], f'talent/{t["slug"]}.html')])


def styling_cards(prefix):
    return '<div class="duo">' + "".join(
        f'<article class="look"><div class="media wide">{pic(s["img"], "Styling photo of " + s["name"] + " to come", prefix)}</div>'
        f'<h3>{e(s["name"])}</h3><p>{e(s["role"])}. {e(s["credit"])}.</p></article>' for s in STYLING) + "</div>"


def past_block(prefix=""):
    return "".join(f'<a class="past" href="{prefix}talent/{p["slug"]}.html"><div><h3>{e(p["name"])}</h3><p class="sub">{e(p["org"])}<br>{e(p["role"])}</p></div><p>{e(p["text"])} <span class="go">View profile &rarr;</span></p></a>' for p in PAST)


# ---------------------------------------------------------------- build
def build():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    shutil.copytree(os.path.join(HERE, "static"), OUT)
    w = where()
    cur = C["currency"]
    budget = [f"Under {cur}1,000", f"{cur}1,000 to {cur}5,000", f"{cur}5,000 to {cur}15,000", f"{cur}15,000+", "Not sure yet"]

    # Home
    parts = [x.strip().rstrip(".") + "." for x in C["headline"].split(". ")]
    h1 = "<br>".join(e(x) for x in parts[:-1]) + f'<br><span class="em">{e(parts[-1])}</span>'
    page("index.html", f"{C['brand']}: talent management and creative agency{w}",
         f"{C['brand']} is an independent talent management and creative agency{w} for artists, influencers and athletes: management, creative direction, brand partnerships and styling.",
         f'''<section class="hero">
<div class="hero-bg" aria-hidden="true"><div class="stage">{pic("work/chrome-heart", "", "", eager=True)}
<div class="beat">{pic("work/chrome-heart", "", "")}</div><div class="glow"></div>
<svg class="ecg" viewBox="0 0 1000 1000" preserveAspectRatio="none"><path pathLength="100" d="M716 174 H758 L766 168 L774 174 H788 L796 182 L806 126 L816 204 L824 174 H846 L858 162 L872 174 H904 L912 182 L922 126 L932 204 L940 174 H966"/></svg>
<div class="scan"></div></div></div>
<div class="hero-in wrap">
<p class="kicker">Independent talent management and creative agency{e(w)}</p>
<h1>{h1}</h1>
<p class="lede">{e(C["intro"])}</p>
<div class="actions"><a class="btn light" href="work.html">Explore our work</a><a class="btn ghost" href="contact.html">Work with us</a></div>
</div>
<p class="credit wrap">Chrome Heart for connor. Creative direction by {e(C["brand"])}.</p>
</section>
<section class="band wrap"><div class="split"><h2>What we do</h2><a class="link" href="services.html">All services &rarr;</a></div>{svc_cards("")}</section>
<section class="band wrap"><div class="split"><h2>Selected work</h2><a class="link" href="work.html">View all work &rarr;</a></div>{work_cards("", WORK[:3])}</section>
<section class="band wrap"><div class="split"><h2>Our talent</h2><a class="link" href="talent.html">Meet the roster &rarr;</a></div>{talent_cards("")}</section>
<section class="band char"><div class="wrap"><div class="split"><h2>Selected styling</h2><span class="links"><a class="link" href="styling.html">View styling portfolio &rarr;</a><a class="link" href="contact.html?type=Styling">Inquire &rarr;</a></span></div>{styling_cards("")}</div></section>
<section class="band wrap statement"><p class="huge">We believe in building careers, <span class="em">not just moments.</span></p><a class="link" href="about.html">About the agency &rarr;</a></section>''',
         "index.html", crumbs=[("Home", "")])

    # About
    team = "".join(f'<a class="member talent" href="founder.html"><div class="media tall">{pic(m["img"] or FOUNDER["img"], m["name"] + " headshot to come", "")}</div><h3>{e(m["name"])}</h3><p class="sub">{e(m["role"])}</p><span class="go">Read his story &rarr;</span></a>' for m in TEAM)
    page("about.html", f"About {C['brand']}",
         f"About {C['brand']}, an independent talent management and creative agency{w} building careers in music, sports, fashion and digital culture.",
         head_block('Building careers, <span class="em">not just moments.</span>', ABOUT[0], "About us") +
         f'''<section class="band wrap two"><h2>Our approach</h2><p class="lede">{e(ABOUT[1])}</p></section>
<section class="band wrap"><div class="split"><h2>Our team</h2></div><div class="roster">{team}</div></section>''',
         "about.html", crumbs=[("Home", ""), ("About", "about.html")])

    # Founder profile
    F = FOUNDER
    bio = "".join(f"<p>{e(x)}</p>" for x in F["bio"]) or '<p class="sub">Keenan\'s full biography is on its way.</p>'
    gal = "".join(f'<div class="media tall">{pic(g, "Photo of " + C["owner"] + " to come", "")}</div>' for g in F["gallery"])
    soc = "".join(f'<li><a href="{e(u)}" rel="me noopener">{e(n)}</a></li>' for n, u in F["socials"].items() if u)
    roster = "".join(f'<li><a href="talent/{t["slug"]}.html">{e(t["name"])}</a></li>' for t in TALENT + PAST)
    page("founder.html", f"{C['owner']}, founder of {C['brand']}",
         f"Meet {C['owner']}, founder of {C['brand']}: {F['title'].lower()} working across music, sports, fashion and digital culture.",
         f'''<section class="phead wrap profile"><p class="kicker"><a href="about.html">About</a> / Founder</p><div class="ptop"><div><h1>{e(C["owner"])}</h1><p class="sub big-sub">{e(F["title"])}</p>
<p class="lede">{e(F["intro"])}</p>{f'<ul class="chips">{soc}</ul>' if soc else ""}
<p class="actions"><a class="btn light" href="contact.html">Work with Keenan</a></p></div>
<div class="media tall">{pic(F["img"], C["owner"] + " portrait to come", "", eager=True)}</div></div></section>
<section class="band wrap two"><h2>His story</h2><div class="prose-lg">{bio}</div></section>
<section class="band wrap two"><h2>What he does</h2><ul class="ticks">{"".join(f"<li>{e(x)}</li>" for x in F["roles"])}</ul></section>
<section class="band wrap"><div class="split"><h2>Photos</h2></div><div class="roster">{gal}</div></section>
<section class="band wrap two"><h2>Who he works with</h2><ul class="chips">{roster}</ul></section>''',
         "about.html", schema=[{"@context": "https://schema.org", "@type": "ProfilePage", "mainEntity": {"@type": "Person", "name": C["owner"], "jobTitle": F["title"],
                                "worksFor": {"@id": C["domain"] + "/#org"}, **({"sameAs": [u for u in F["socials"].values() if u]} if any(F["socials"].values()) else {})}}],
         crumbs=[("Home", ""), ("About", "about.html"), (C["owner"], "founder.html")])

    # Services
    page("services.html", f"Talent management, creative and styling services{w}",
         f"Talent management, content creation and creative direction, brand partnerships and styling services from {C['brand']}{w}.",
         head_block("Four core pillars.", "Management, creative, partnerships and styling, run by one team so every part of a career pulls in the same direction.", "Services") +
         f'<section class="band wrap">{svc_cards("")}</section>',
         "services.html", crumbs=[("Home", ""), ("Services", "services.html")])

    for i, s in enumerate(SERVICES, 1):
        faq = "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in s["faq"])
        others = "".join(f'<li><a href="{o["slug"]}.html">{e(o["name"])}</a></li>' for o in SERVICES if o is not s)
        alt = s["name"] if s["img"] else f'{s["name"]} visual to come'
        page(f'services/{s["slug"]}.html', f'{s["title"]}{w}', s["desc"],
             f'''<section class="phead wrap svc-top"><div><p class="kicker"><a href="../services.html">Services</a> / {i:02d}</p><h1>{e(s["name"])}</h1>
<p class="lede">{e(s["lede"])}</p><a class="btn light" href="../contact.html?type={e(s["inquiry"])}">Inquire about {e(s["short"].lower())}</a></div>
<div class="media svc-visual">{pic(s["img"], alt, "../", eager=True)}</div></section>
<section class="band wrap two"><h2>What's included</h2><ul class="ticks">{"".join(f"<li>{e(x)}</li>" for x in s["includes"])}</ul></section>
<section class="band wrap two faq"><h2>Questions</h2><div>{faq}</div></section>
<section class="band wrap"><h2>Other services</h2><ul class="chips">{others}</ul></section>''',
             "services.html",
             schema=[{"@context": "https://schema.org", "@type": "Service", "name": s["title"], "serviceType": s["name"],
                      "description": s["desc"], "provider": {"@id": C["domain"] + "/#org"}, "url": f'{C["domain"]}/services/{s["slug"]}.html'},
                     {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
                         {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in s["faq"]]}],
             crumbs=[("Home", ""), ("Services", "services.html"), (s["name"], f'services/{s["slug"]}.html')])

    # Talent
    page("talent.html", "Our talent: roster and past collaborations",
         f"The artists and creators {C['brand']} works with today, and past collaborations.",
         head_block("Our talent.", "The artists and creators we work with today, and the people we have helped along the way.", "Talent") +
         f'''<section class="band wrap"><div class="split"><h2>Current talent and creative partnerships</h2></div>{talent_cards("")}</section>
<section class="band wrap"><div class="split"><h2>Past collaborations</h2><p>Former representation, listed separately from the current roster.</p></div>{past_block()}</section>
<section class="band wrap two"><h2>Looking for representation?</h2><div><p class="lede">Send your links, socials and a short note on where you want to go next.</p><a class="btn light" href="contact.html?type=Representation">Apply for representation</a></div></section>''',
         "talent.html", crumbs=[("Home", ""), ("Talent", "talent.html")])

    for t in TALENT:
        profile(t)
    for t in PAST:
        profile(t, former=True)

    # Styling
    page("styling.html", f"Athlete and artist styling{w}",
         f"Styling and image development for athletes, artists and cultural figures: tunnel fits, editorial, music video wardrobe and event looks by {C['brand']}.",
         head_block("Selected styling.", "Dapaah Management works at the intersection of fashion, sports and entertainment, providing styling and image development for athletes, artists and cultural figures.", "Styling") +
         f'''<section class="band wrap">{styling_cards("")}</section>
<section class="band wrap two"><h2>Styling services</h2><div><ul class="ticks">{"".join(f"<li>{e(x)}</li>" for x in SERVICES[3]["includes"])}</ul><p class="actions"><a class="btn light" href="contact.html?type=Styling">Inquire about styling</a></p></div></section>''',
         "styling.html", crumbs=[("Home", ""), ("Styling", "styling.html")])

    # Work
    kinds = ["All"] + sorted({x["kind"] for x in WORK})
    filt = "".join(f'<button type="button" data-f="{e(k)}" aria-pressed="{"true" if k == "All" else "false"}">{e(k)}</button>' for k in kinds)
    page("work.html", "Selected work",
         f"Selected work from {C['brand']}: creative direction, music videos, artist development, branding and athlete styling.",
         head_block("Selected work.", "Projects across management, creative direction, branding and styling, with what the agency did on each.", "Work") +
         f'<section class="band wrap"><div class="filters" role="group" aria-label="Filter work">{filt}</div>{work_cards("", WORK, filt=True)}</section>',
         "work.html", crumbs=[("Home", ""), ("Selected Work", "work.html")])

    for i, x in enumerate(WORK):
        nxt = WORK[(i + 1) % len(WORK)]
        alt = f'{x["title"]} for {x["client"]}' if x["img"] else f'{x["title"]}: images and video to come'
        page(f'work/{x["slug"]}.html', f'{x["title"]}: {x["contribution"]}', f'{x["title"]} for {x["client"]}: {x["contribution"].lower()} by {C["brand"]}.',
             f'''<section class="phead wrap"><p class="kicker"><a href="../work.html">Selected work</a> / {e(x["kind"])}</p><h1>{e(x["title"])}</h1></section>
<section class="wrap project"><div class="media big{" natural" if x.get("natural") else ""}">{pic(x["img"], alt, "../", eager=True)}</div>
<div class="pinfo"><dl class="facts"><div><dt>Client</dt><dd>{e(x["client"])}</dd></div><div><dt>Our role</dt><dd>{e(x["contribution"])}</dd></div></dl>
<p class="lede">{e(x["text"])}</p></div></section>
<section class="band wrap next"><a href="{nxt["slug"]}.html"><span class="sub">Next project</span><span class="huge">{e(nxt["title"])} &rarr;</span></a></section>''',
             "work.html", schema=[{"@context": "https://schema.org", "@type": "CreativeWork", "name": x["title"],
                                   "creator": {"@id": C["domain"] + "/#org"}, "description": x["text"]}],
             crumbs=[("Home", ""), ("Selected Work", "work.html"), (x["title"], f'work/{x["slug"]}.html')])

    # Contact
    opt = lambda xs: "".join(f'<option>{e(v)}</option>' for v in xs)
    page("contact.html", "Contact: work with us",
         f"Get in touch with {C['brand']} about representation, partnerships, creative services or styling.",
         f'''<section class="phead wrap two contact"><div><p class="kicker">Contact</p><h1>Let's create something <span class="em">meaningful.</span></h1>
<p class="lede">Tell us who you are and what you have in mind. Every inquiry is read by the team.</p>
<p>Prefer email? <a href="mailto:{e(C["email"])}">{e(C["email"])}</a></p></div>
<form id="contact" class="form" novalidate data-endpoint="{e(C["form_endpoint"])}">
<div class="row"><div><label for="f-name">Name</label><input id="f-name" name="name" autocomplete="name" required></div>
<div><label for="f-email">Email</label><input id="f-email" name="email" type="email" autocomplete="email" required></div></div>
<div class="row"><div><label for="f-org">Company or artist</label><input id="f-org" name="company"></div>
<div><label for="f-social">Social handle</label><input id="f-social" name="social" placeholder="@"></div></div>
<div class="row"><div><label for="f-type">Inquiry type</label><select id="f-type" name="inquiry_type">{opt(INQUIRY)}</select></div>
<div><label for="f-budget">Estimated budget</label><select id="f-budget" name="budget">{opt(budget)}</select></div></div>
<label for="f-msg">Project details</label><textarea id="f-msg" name="details" rows="5" required></textarea>
<div class="hp" aria-hidden="true"><label for="f-web">Leave this empty</label><input id="f-web" name="website" tabindex="-1" autocomplete="off"></div>
<button class="btn light" type="submit">Send inquiry</button>
<p class="form-msg" role="status" aria-live="polite"></p>
</form></section>''',
         "contact.html", crumbs=[("Home", ""), ("Contact", "contact.html")])

    # Privacy (draft; needs legal review before launch)
    page("privacy.html", "Privacy policy", f"How {C['brand']} collects and uses personal information.",
         head_block("Privacy policy.", "Draft policy, to be reviewed before launch.") +
         f'''<section class="band wrap prose">
<h2>What we collect</h2><p>When you send an inquiry we collect the details you give us: your name, email, company or artist name, social handle, budget and project details.</p>
<h2>How we use it</h2><p>Only to reply to your inquiry and to manage any work that follows. We do not sell your information.</p>
<h2>How long we keep it</h2><p>We keep inquiry details for as long as needed to respond and for our business records, then delete them.</p>
<h2>Your rights</h2><p>You can ask to see, correct or delete the information we hold about you by emailing <a href="mailto:{e(C["email"])}">{e(C["email"])}</a>.</p>
</section>''', crumbs=[("Home", ""), ("Privacy policy", "privacy.html")])

    today = date.today().isoformat()
    urls = "".join(f'<url><loc>{e(C["domain"] + "/" + ("" if p == "index.html" else p))}</loc><lastmod>{today}</lastmod></url>' for p in PAGES)
    open(os.path.join(OUT, "sitemap.xml"), "w").write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
    open(os.path.join(OUT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nSitemap: {C['domain']}/sitemap.xml\n")
    print(f"Built {len(PAGES)} pages into {OUT}")


if __name__ == "__main__":
    build()
