"""Builds the Pespeni Lab website into the _site folder.

You normally never run this yourself: GitHub runs it automatically every time
a file changes. To preview on your own computer:
    pip install markdown pyyaml jinja2
    python build.py
then open _site/index.html in a browser.
"""
import datetime
import hashlib
import html
import os
import re
import shutil

import markdown
import yaml
from jinja2 import Environment, FileSystemLoader
from markupsafe import Markup

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "_site")


def load_yaml(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        return yaml.safe_load(f)


def read_front_matter(path):
    """Split a Markdown file into its settings (between the --- lines) and its text."""
    text = open(path, encoding="utf-8").read()
    if text.startswith("---"):
        _, fm, body = text.split("---", 2)
        return yaml.safe_load(fm) or {}, body.strip()
    return {}, text.strip()


def youtube(match):
    vid, poster = match.group(1), match.group(2)
    if poster:
        # Our own preview image; the video loads only when someone clicks play.
        return (f'<div class="video"><a class="video-poster" href="https://www.youtube.com/watch?v={vid}" '
                f'data-embed="https://www.youtube-nocookie.com/embed/{vid}?autoplay=1" aria-label="Play video">'
                f'<img src="/{poster.lstrip("/")}" alt="" loading="lazy"><span class="play" aria-hidden="true"></span></a></div>')
    return (f'<div class="video"><iframe src="https://www.youtube-nocookie.com/embed/{vid}" '
            'title="YouTube video" allowfullscreen loading="lazy"></iframe></div>')


def md(text):
    """Markdown to HTML. {{youtube:ID}} becomes an embedded video;
    {{youtube:ID|images/some-picture.jpg}} uses that picture as the preview."""
    out = markdown.markdown(text or "", extensions=["extra", "sane_lists"])
    out = re.sub(r"<p>\{\{youtube:([\w-]+)(?:\|([^}]+))?\}\}</p>", youtube, out)
    return Markup(out)


MENTEE = re.compile(r"((?:[A-Z][\w’'\-]*\s?)+,\s(?:[A-Z]\.\s?)+)\((P|G|U|R)\)")


MENTEES = []


def authors(text):
    """Bold Pespeni and lab trainees (listed under `mentees` in _config.yml)."""
    t = html.escape(text)
    for m in MENTEES:
        surname, initial = [x.strip() for x in m.split(",", 1)]
        t = re.sub(r"(?<![\w>])(" + re.escape(html.escape(surname)) + r",\s*" + re.escape(initial[0])
                   + r"[A-Z.\s]*?\.?)(?=[,†*]| and|\s*$|\s\()", r'<strong class="mentee">\1</strong>', t)
    t = re.sub(r"(Pespeni,\s*M\.\s?H\.?|M\.\s?H\.\s*Pespeni)", r"<strong>\1</strong>", t)
    return Markup(t)


def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


EXTERNAL_LINK = re.compile(r'<a (?![^>]*\btarget=)([^>]*\bhref="https?://(?!(?:www\.)?pespenilab\.org)[^"]*"[^>]*)>')


FILE_LINK = re.compile(r'href="(/files/[^"?#]+)"')
_file_versions = {}


def versioned_file(m):
    url = m.group(1)
    local = os.path.join(ROOT, url.lstrip("/"))
    if not os.path.isfile(local):
        return m.group(0)
    if url not in _file_versions:
        _file_versions[url] = hashlib.md5(open(local, "rb").read()).hexdigest()[:8]
    return f'href="{url}?v={_file_versions[url]}"'


PAGES = []  # real pages (not redirects or 404) for the sitemap


def write(path, content):
    # Links that leave the site (papers, press, profiles) open in a new tab;
    # links between our own pages stay in the same tab.
    if path.endswith("index.html") and 'http-equiv="refresh"' not in content:
        PAGES.append(path[: -len("index.html")])
    if path.endswith(".html"):
        content = EXTERNAL_LINK.sub(r'<a \1 target="_blank" rel="noopener">', content)
        # Files we host (CV, PDFs) get a version tag that changes when the file
        # changes, so browsers always fetch the newest copy.
        content = FILE_LINK.sub(versioned_file, content)
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)


def redirect(old_path, new_url):
    """A small page at an old address that forwards to the new one."""
    write(os.path.join(old_path.strip("/"), "index.html"),
          f'<!doctype html><meta charset="utf-8"><title>Moved</title>'
          f'<link rel="canonical" href="{new_url}"><meta http-equiv="refresh" content="0; url={new_url}">'
          f'<p>This page has moved to <a href="{new_url}">{new_url}</a>.</p>')


ROLE_ORDER = ["Postdoc", "PhD", "MS", "Technician", "Undergraduate"]
ROLE_GROUP = {"Postdoc": "Postdocs", "PhD": "Graduate students", "MS": "Graduate students",
              "Technician": "Research technicians", "Undergraduate": "Undergraduates and interns"}


def build_timeline(people, first_year=2014):
    """Rows for the lab timeline graphic, from each person's `years` entries."""
    this_year = datetime.date.today().year
    last = this_year + 1
    span = last - first_year
    rows = []
    for person in people.get("current", []) + people.get("alumni", []):
        stints = person.get("years") or []
        if not stints:
            continue
        segs = []
        for st in stints:
            start = int(st["start"])
            ongoing = st.get("end") in (None, "", "present")
            end = this_year if ongoing else int(st["end"])
            segs.append({"role": st["role"], "cls": slugify(st["role"]), "start": start,
                         "end": None if ongoing else end, "ongoing": ongoing,
                         "left": round((start - first_year) / span * 100, 2),
                         "width": round((end + 1 - start) / span * 100, 2),
                         "label": f"{st['role']}, {start}–{'present' if ongoing else end}"})
        top = min((ROLE_ORDER.index(sg["role"]) for sg in segs if sg["role"] in ROLE_ORDER), default=4)
        rows.append({"name": person["name"], "segs": segs, "rank": top,
                     "first": min(sg["start"] for sg in segs)})
    rows.sort(key=lambda r: (r["rank"], r["first"], r["name"]))
    groups = []
    for r in rows:
        g = ROLE_GROUP[ROLE_ORDER[r["rank"]]]
        if not groups or groups[-1]["name"] != g:
            groups.append({"name": g, "rows": []})
        groups[-1]["rows"].append(r)
    ticks = [{"year": y, "left": round((y - first_year) / span * 100, 2)} for y in range(first_year, last + 1, 2)]
    return {"groups": groups, "ticks": ticks, "first": first_year, "count": len(rows)}


def main():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)

    site = load_yaml("_config.yml")
    MENTEES[:] = site.get("mentees", [])
    people = load_yaml("_data/people.yml")
    pubs = load_yaml("_data/publications.yml")
    research = load_yaml("_data/research.yml")
    photos = load_yaml("_data/photos.yml")

    # News posts: one Markdown file each in news/
    news = []
    for name in sorted(os.listdir(os.path.join(ROOT, "news")), reverse=True):
        if not name.endswith(".md"):
            continue
        fm, body = read_front_matter(os.path.join(ROOT, "news", name))
        date = fm.get("date")
        if isinstance(date, str):
            date = datetime.date.fromisoformat(date)
        slug = name[11:-3] if re.match(r"\d{4}-\d{2}-\d{2}-", name) else name[:-3]
        plain = re.sub(r"!\[[^\]]*\]\([^)]*\)|[#*_>`]|\{\{[^}]*\}\}", "", body)
        plain = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", plain).strip()
        news.append({**fm, "date": date, "slug": slug, "url": f"/news/{slug}/",
                     "html": md(body), "excerpt": (plain[:180] + "…") if len(plain) > 180 else plain})
    news.sort(key=lambda n: n["date"], reverse=True)

    # Publications: in review/in press first, then published papers numbered
    # newest first (counting down, like the CV)
    unpublished = [p for p in pubs if p.get("status")]
    published = sorted([p for p in pubs if not p.get("status")],
                       key=lambda p: p["year"], reverse=True)

    timeline = build_timeline(people)

    alumni_groups = {}
    for a in people.get("alumni", []):
        alumni_groups.setdefault(a.get("group", "Alumni"), []).append(a)

    env = Environment(loader=FileSystemLoader(os.path.join(ROOT, "templates")), autoescape=True)
    env.filters["md"] = md
    env.filters["authors"] = authors
    env.filters["slugify"] = slugify
    env.filters["nicedate"] = lambda d: d.strftime("%B %-d, %Y") if d else ""
    env.filters["monthyear"] = lambda d: d.strftime("%B %Y") if d else ""
    # A fingerprint of the stylesheet, so browsers load the new one after every change
    css_version = hashlib.md5(open(os.path.join(ROOT, "assets", "site.css"), "rb").read()).hexdigest()[:8]
    common = dict(site=site, year=datetime.date.today().year, css_version=css_version)

    def render(template, out_path, **kw):
        write(out_path, env.get_template(template).render(**common, **kw))

    render("home.html", "index.html", page="home", research=research,
           featured=[p for p in pubs if p.get("featured")][:5],
           alumni=[a for a in people["alumni"] if a.get("highlight")][:5]
                  or [a for a in people["alumni"] if a.get("now")][:5],
           news=[n for n in news if not n.get("archived")][:3])
    render("research.html", "research/index.html", page="research", title="Research", research=research)
    render("publications.html", "publications/index.html", page="publications", title="Publications",
           published=published, unpublished=unpublished, count=len(pubs))
    render("people.html", "people/index.html", page="people", title="People",
           current=people["current"], alumni_groups=alumni_groups, timeline=timeline)
    render("news_list.html", "news/index.html", page="news", title="News", news=news)
    for n in news:
        render("news_post.html", f"news/{n['slug']}/index.html", page="news", title=n["title"], post=n)
    for name in ("join", "resources"):
        fm, body = read_front_matter(os.path.join(ROOT, "pages", f"{name}.md"))
        render("page.html", f"{name}/index.html", page=name, title=fm.get("title"), fm=fm, body=md(body))
    render("photos.html", "photos/index.html", page="photos", title="Photos", photos=photos)
    render("404.html", "404.html", page="404", title="Page not found")

    # Old WordPress addresses forward to their new pages
    redirect("/home/", "/")
    redirect("/join-us/", "/join/")
    redirect("/photos/maine-gallery/", "/photos/")
    for n in news:
        if n.get("old_url"):
            redirect(n["old_url"], n["url"])

    for folder in ("images", "files", "assets"):
        if os.path.isdir(os.path.join(ROOT, folder)):
            shutil.copytree(os.path.join(ROOT, folder), os.path.join(OUT, folder))
    if os.path.exists(os.path.join(ROOT, "CNAME")):
        shutil.copy(os.path.join(ROOT, "CNAME"), OUT)
    # Sitemap and robots.txt so search engines find every page
    base = site["url"].rstrip("/")
    today = datetime.date.today().isoformat()
    urls = "".join(f"<url><loc>{base}/{p}</loc><lastmod>{today}</lastmod></url>\n" for p in sorted(set(PAGES)))
    with open(os.path.join(OUT, "sitemap.xml"), "w") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n'
                '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "</urlset>\n")
    with open(os.path.join(OUT, "robots.txt"), "w") as f:
        f.write(f"User-agent: *\nAllow: /\nSitemap: {base}/sitemap.xml\n")

    print(f"Built {len(news)} news posts, {len(pubs)} publications into _site/")


if __name__ == "__main__":
    main()
