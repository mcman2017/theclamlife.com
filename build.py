#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build theclamlife.com into dist/. Python 3.9 standard library only.

    python3 build.py            build
    python3 build.py --draft    build, and only warn about facts no page shows yet
    python3 build.py --serve    build, then serve dist/ on http://127.0.0.1:8377

How it works
  content/*.html   one file per page: a comment block of metadata, then the body
  templates/       base.html and partials/ (shared pieces and inline SVG)
  assets/          CSS, JS and images; each is copied under a content hash
  facts.py         every number the site shows
  data/resume.py   the resume, which also feeds the Experience page

Tokens a page may use
  {{f:name}}             a number from facts.py, wrapped so verify.py can find it
  {{fw:name}}            the same number as a word ("twelve"); {{Fw:name}} capitalized
  {{fs:name}}            the same number inside SVG text (a tspan)
  {{v:name}}             the same number as bare text (titles, attributes);
                         {{vw:name}} and {{Vw:name}} give the bare word
  {{t:name}}             a string from facts.TEXT
  {{d:2026-09-08}}       a date, written out, in a <time> element
  {{ds:2026-09-08}}      day and month       {{dm:2026-07}}  month and year
  {{dy:2024}}            a year
  {{asset:style.css}}    the hashed URL of an asset
  {{>name}}              templates/partials/name.html (or .svg)
  {{jobs:era}}           the roles of one era from data/resume.py
  {{#if flag}}..{{/if}}  kept when facts.FLAGS[flag] is true ({{#unless}} is the opposite)

The build stops on an unknown token, flag, fact or asset. It never guesses.
"""
import datetime as dt
import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "data"))

import facts  # noqa: E402
import resume as R  # noqa: E402

DIST = os.path.join(ROOT, "dist")
esc = html.escape
MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]
WORDS = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight",
         "nine", "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen",
         "sixteen", "seventeen", "eighteen", "nineteen", "twenty"]


def read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as f:
        return f.read()


def write(rel, text):
    path = os.path.join(DIST, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def stop(msg):
    raise SystemExit("build: " + msg)


# ------------------------------------------------------------------- stamps

def git_sha():
    sha = os.environ.get("SITE_COMMIT") or os.environ.get("GITHUB_SHA", "")
    if not sha:
        try:
            sha = subprocess.run(["git", "-C", ROOT, "rev-parse", "HEAD"], check=True,
                                 capture_output=True, text=True).stdout.strip()
        except Exception:
            sha = ""
    return sha if re.fullmatch(r"[0-9a-f]{40}", sha or "") else ""


def long_date(d):
    return "{} {} {}".format(d.day, MONTHS[d.month - 1], d.year)


# ------------------------------------------------------------------- assets

def build_assets():
    """Copy each asset, byte for byte, under a name that contains its hash."""
    out = {}
    src = os.path.join(ROOT, "assets")
    for name in sorted(os.listdir(src)):
        path = os.path.join(src, name)
        if name.startswith(".") or not os.path.isfile(path):
            continue
        with open(path, "rb") as f:
            data = f.read()
        stem, ext = os.path.splitext(name)
        hashed = "{}.{}{}".format(stem, hashlib.sha256(data).hexdigest()[:10], ext)
        dest = os.path.join(DIST, "assets", hashed)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with open(dest, "wb") as f:
            f.write(data)
        out[name] = "/assets/" + hashed
    return out


# ------------------------------------------------------------------- resume

def cert_items():
    items = []
    for issuer, names, year in R.CERTS:
        for n in names:
            if issuer == "Google Cloud" and n.startswith("Cloud "):
                full = "Google " + n
            elif issuer == "Microsoft Certified":
                full = issuer + ": " + n
            else:
                full = issuer + " " + n
            items.append((full, year))
    return items


def job_html(job, heading="h3"):
    out = ['<article class="job" id="{}" data-source="resume">'.format(esc(job["key"])),
           '<header class="job-head"><{h} class="job-title"><span class="org">{}</span> '
           '<span class="role">{}</span></{h}><p class="job-meta">{} · {}</p></header>'
           .format(esc(job["org"]), esc(job["title"]), esc(job["dates"]), esc(job["place"]), h=heading)]
    if job.get("note"):
        out.append('<p class="job-note">{}</p>'.format(esc(job["note"])))
    out.append("<ul>")
    for b in job["bullets"]:
        out.append("<li>{}</li>".format(esc(b)))
    out.append("</ul>")
    if job.get("stack"):
        out.append('<p class="job-stack"><b>Stack</b> {}</p>'.format(esc(job["stack"])))
    out.append("</article>")
    return "\n".join(out)


def jobs_html(era):
    jobs = [j for j in R.JOBS if j["era"] == era]
    if not jobs:
        stop("no roles in era '{}'".format(era))
    return "\n".join(job_html(j) for j in jobs)


def certs_html():
    return "\n".join('<li data-source="resume">{} <span class="yr">{}</span></li>'.format(esc(full), esc(year))
                     for full, year in cert_items())


def resume_head_html():
    links = " · ".join('<a href="{}" rel="me noopener">{}</a>'.format(esc(url), esc(text)) for text, url in R.LINKS)
    return ('<h1>{}</h1>\n<p class="resume-line">{} · {}</p>\n<p class="resume-line" data-source="resume">{}</p>\n'
            '<p class="resume-line small" data-source="resume">{}</p>'.format(
                esc(R.NAME), esc(R.HEADLINE), esc(R.LOCATION), links, esc(R.KEYWORDS)))


def resume_html():
    out = ['<div class="resume" data-source="resume">']
    out.append('<section><h2>Summary</h2><p>{}</p></section>'.format(esc(R.SUMMARY)))
    out.append('<section><h2>Selected results</h2><ul class="results">')
    for lead, text in R.RESULTS:
        out.append('<li><b>{}</b> {}</li>'.format(esc(lead), esc(text)))
    out.append('</ul></section>')
    out.append('<section><h2>Certifications</h2><ul class="cert-list">')
    out.append(certs_html())
    out.append('</ul></section>')
    out.append('<section><h2>Technical skills</h2><dl class="skills">')
    for label, text in R.SKILLS:
        out.append('<dt>{}</dt><dd>{}</dd>'.format(esc(label), esc(text)))
    out.append('</dl></section>')
    out.append('<section><h2>Experience</h2>')
    out.extend(job_html(j) for j in R.JOBS)
    out.append('</section>')
    out.append('<section><h2>Education</h2>')
    for school, degree, when, note in R.EDUCATION:
        out.append('<p class="edu"><b>{}</b> · {}{}</p>'.format(
            esc(school), esc(degree), ' <span class="yr">{}</span>'.format(esc(when)) if when else ""))
        if note:
            out.append('<p class="edu-note">{}</p>'.format(esc(note)))
    out.append('</section>')
    out.append('<section><h2>Published</h2>')
    for title, kind, url in R.PUBLISHED:
        out.append('<p class="edu"><b><a href="{}" rel="noopener">{}</a></b></p>'.format(esc(url), esc(title)))
        out.append('<p class="edu-note">{}</p>'.format(esc(kind)))
    out.append('</section></div>')
    return "\n".join(out)


# ------------------------------------------------------- career timeline (SVG)

SECOND_ROW_ERA = "bluesail"      # the era drawn on the second row of the timeline
MONTH_KEYS = {"jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6, "jul": 7,
              "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12}


def month_index(text, present):
    """'Sept 2019' -> months since January 2007. 'Present' -> the month after AS_OF."""
    text = text.strip()
    if text.lower() == "present":
        return present
    m = re.fullmatch(r"([A-Za-z]+)\.? (\d{4})", text)
    if not m or m.group(1)[:3].lower() not in MONTH_KEYS:
        stop("cannot read the date '{}' in data/resume.py".format(text))
    return (int(m.group(2)) - 2007) * 12 + MONTH_KEYS[m.group(1)[:3].lower()] - 1


# The timeline is drawn twice. On one row it needs about 620 pixels, so a phone
# would have to scroll it sideways and would open on the oldest years. Below the
# breakpoint in style.css the same bars are wrapped onto two rows instead.
STRIP_WIDE = {"cls": "career career-wide", "id": "career", "width": 1000.0, "pad": 4.0, "top": 12,
              "tick_in": 8, "gap": 12, "bar": 30, "between": 8, "year_drop": 20, "tail": 8,
              "row_gap": 0, "rx": 5, "label_dx": 11, "label_dy": 20, "font": 13}
STRIP_NARROW = {"cls": "career career-narrow", "id": "career-n", "width": 360.0, "pad": 4.0, "top": 6,
                "tick_in": 6, "gap": 9, "bar": 26, "between": 6, "year_drop": 14, "tail": 8,
                "row_gap": 4, "rx": 4, "label_dx": 9, "label_dy": 17.5, "font": 12}


def career_strip(rows, scale, desc, g):
    """One drawing of the timeline. rows: (first_year, last_year, spans), top to bottom."""
    body, y0 = [], g["top"]
    for first, last, spans in rows:
        lines = 2 if any(era == SECOND_ROW_ERA for _, era, _, _ in spans) else 1
        bottom = y0 + 2 * g["gap"] + lines * g["bar"] + (lines - 1) * g["between"]

        def x(m, first=first):
            return g["pad"] + (m - (first - 2007) * 12) * scale

        for year in range(first, last + 1):
            major = (year - 2007) % 4 == 0
            xx = x((year - 2007) * 12)
            body.append('<line class="career-tick{}" x1="{:.1f}" y1="{}" x2="{:.1f}" y2="{}"/>'.format(
                " major" if major else "", xx, y0 if major else y0 + g["tick_in"], xx, bottom))
            if major and year < last:
                body.append('<text class="career-year" x="{:.1f}" y="{}">{}</text>'.format(
                    xx + 2, bottom + g["year_drop"], year))
        for org, era, a, b in spans:
            y = y0 + g["gap"] + (g["bar"] + g["between"] if era == SECOND_ROW_ERA else 0)
            w = max((b - a) * scale - 2, 3)
            body.append('<g class="career-span era-{}"><title>{}</title>'
                        '<rect x="{:.1f}" y="{}" width="{:.1f}" height="{}" rx="{}"/>'.format(
                            esc(era), esc(org), x(a) + 1, y, w, g["bar"], g["rx"]))
            short = org.replace(" Markets", "").replace(" Technologies", "")
            text_w = len(short) * g["font"] * 0.55
            if w > text_w + 2 * g["label_dx"]:
                body.append('<text x="{:.1f}" y="{}">{}</text>'.format(
                    x(a) + g["label_dx"], y + g["label_dy"], esc(short)))
            elif era == SECOND_ROW_ERA and x(a) - 6 - text_w > g["pad"]:
                # too short for its name: the name goes to the left, where the line is empty
                body.append('<text class="career-out" text-anchor="end" x="{:.1f}" y="{}">{}</text>'.format(
                    x(a) - 5, y + g["label_dy"], esc(short)))
            body.append('</g>')
        y0 = bottom + g["year_drop"] + g["tail"] + g["row_gap"]
    height = y0 - g["row_gap"]
    head = ['<svg class="{0}" viewBox="0 0 {1:.0f} {2:g}" role="img" data-source="resume" '
            'aria-labelledby="{3}-title {3}-desc">'.format(g["cls"], g["width"], height, g["id"]),
            '<title id="{}-title">Career timeline</title>'.format(g["id"]),
            '<desc id="{}-desc">{}</desc>'.format(g["id"], esc(desc))]
    return "\n".join(head + body + ['</svg>'])


def timeline_svg():
    """One bar per employer, drawn from the resume's dates. Blue Sail runs
    alongside Kyndryl, so it has a line of its own."""
    as_of = facts.AS_OF
    present = (as_of.year - 2007) * 12 + as_of.month
    spans = []          # [org, era, start, end]
    for job in reversed(R.JOBS):
        a, b = [month_index(p, present) for p in job["dates"].split("\u2013")]
        if spans and spans[-1][0] == job["org"]:
            spans[-1][3] = max(spans[-1][3], b)
        else:
            spans.append([job["org"], job["era"], a, b])
    first_year, last_year = 2007, as_of.year + 1
    desc = "; ".join("{} {} to {}".format(o, first_year + a // 12,
                                          "now" if b >= present else first_year + b // 12)
                     for o, e, a, b in spans)

    wide = STRIP_WIDE
    one_row = [(first_year, last_year, spans)]
    scale = (wide["width"] - 2 * wide["pad"]) / ((last_year - first_year) * 12)
    out = [career_strip(one_row, scale, desc, wide)]

    # Two rows: the first era on the upper one, everything after it on the lower one,
    # both at one scale so a year is the same length on each.
    first_era = spans[0][1]
    upper = [s for s in spans if s[1] == first_era]
    lower = [s for s in spans if s[1] != first_era]
    if not lower:
        stop("the career timeline has nothing after its first era to put on a second row")
    turn = first_year + min(s[2] for s in lower) // 12            # the year the lower row starts
    upper_end = first_year + max(s[3] for s in upper) // 12 + 1   # room for the upper row's last bar
    narrow = STRIP_NARROW
    months = max((upper_end - first_year) * 12, (last_year - turn) * 12)
    scale = (narrow["width"] - 2 * narrow["pad"]) / months
    out.append(career_strip([(first_year, upper_end, upper), (turn, last_year, lower)], scale, desc, narrow))
    return "\n".join(out)


def facts_table():
    """Every number the site shows, with where it comes from."""
    rows = []
    for name in sorted(facts.FACTS):
        value, source = facts.FACTS[name]
        rows.append('<tr><td>{}</td><td class="num">{}</td><td>{}</td></tr>'.format(
            esc(name), esc(value), esc(source)))
    return ('<div class="tbl-wrap"><table class="facts-table" data-source="facts">'
            '<thead><tr><th>Name</th><th class="num">Shown as</th><th>Where it comes from</th></tr></thead>'
            '<tbody>\n{}\n</tbody></table></div>'.format("\n".join(rows)))


# -------------------------------------------------- wide tables, for a phone

# A wide table does not fit a phone. Below a breakpoint style.css shows each of
# its rows as a block, one cell under another, and a cell then needs the name
# of its column beside it. The stylesheet takes that name from data-th, which
# is written here from the table's own headings so that the two cannot differ.
WIDE_TABLE = re.compile(r'(<div class="tbl-wrap [^"]*">\s*<table\b[^>]*>)(.*?)(</table>)', re.S)
WIDE_CLASSES = {"wide", "envs"}
TABLE_ROW = re.compile(r"(<tr\b[^>]*>)(.*?)(</tr>)", re.S)
TABLE_CELL = re.compile(r"<(th|td)\b([^>]*)>")


def label_cells(page, where):
    def table(m):
        classes = set(re.search(r'class="([^"]*)"', m.group(1)).group(1).split())
        if not classes & WIDE_CLASSES:
            return m.group(0)
        head = re.search(r"<thead>(.*?)</thead>", m.group(2), re.S)
        body = re.search(r"<tbody>(.*?)</tbody>", m.group(2), re.S)
        if not head or not body or "colspan" in m.group(2) or "rowspan" in m.group(2):
            stop("{}: a wide table needs a thead, a tbody and no spanning cells".format(where))
        names = [html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
                 for h in re.findall(r"<th\b[^>]*>(.*?)</th>", head.group(1), re.S)]

        def row(r):
            cells = TABLE_CELL.findall(r.group(2))
            if len(cells) != len(names):
                stop("{}: a row of a wide table has {} cells under {} headings".format(where, len(cells), len(names)))
            column = iter(names)

            def cell(c):
                name = next(column)
                if c.group(1) == "th" or "data-th=" in c.group(2):
                    return c.group(0)
                return '<td{} data-th="{}">'.format(c.group(2), esc(name))
            return r.group(1) + TABLE_CELL.sub(cell, r.group(2)) + r.group(3)

        labelled = TABLE_ROW.sub(row, body.group(1))
        inner = m.group(2)[:body.start(1)] + labelled + m.group(2)[body.end(1):]
        return m.group(1) + inner + m.group(3)
    return WIDE_TABLE.sub(table, page)


# ----------------------------------------------------------------- templates

TOKEN = re.compile(r"\{\{([^{}]+)\}\}")
BLOCK = re.compile(r"\{\{#(if|unless) ([a-z_]+)\}\}((?:(?!\{\{#).)*?)\{\{/\1\}\}", re.S)


def as_word(value, where):
    if not re.fullmatch(r"\d+", value) or int(value) >= len(WORDS):
        stop("{}: '{}' has no word form; use {{{{f:...}}}}".format(where, value))
    return WORDS[int(value)]


class Renderer(object):
    def __init__(self, assets, ctx):
        self.assets = assets
        self.ctx = ctx
        self.facts_used = set()

    def partial(self, name, where):
        for ext in (".html", ".svg"):
            if os.path.exists(os.path.join(ROOT, "templates", "partials", name + ext)):
                return self.render(read("templates", "partials", name + ext), "partial " + name)
        stop("{}: no partial named '{}'".format(where, name))

    def blocks(self, text, where):
        def rep(m):
            kind, flag, body = m.group(1), m.group(2), m.group(3)
            if flag not in facts.FLAGS:
                stop("{}: unknown flag '{}'".format(where, flag))
            keep = facts.FLAGS[flag] if kind == "if" else not facts.FLAGS[flag]
            return body if keep else ""
        prev = None
        while prev != text:          # innermost blocks first, then outwards
            prev = text
            text = BLOCK.sub(rep, text)
        if "{{#" in text or "{{/" in text:
            stop("{}: unbalanced {{{{#if}}}} block".format(where))
        return text

    def fact(self, kind, name, where):
        if name not in facts.FACTS:
            stop("{}: no fact named '{}'".format(where, name))
        self.facts_used.add(name)
        value = facts.FACTS[name][0]
        if kind == "v":
            return esc(value)
        if kind in ("vw", "Vw"):
            word = as_word(value, where)
            return word.capitalize() if kind == "Vw" else word
        if kind in ("fw", "Fw"):
            word = as_word(value, where)
            value = word.capitalize() if kind == "Fw" else word
        if kind == "fs":
            return '<tspan class="fact" data-fact="{}">{}</tspan>'.format(name, esc(value))
        return '<span class="fact" data-fact="{}" title="{}">{}</span>'.format(
            name, esc("Source: " + facts.FACTS[name][1]), esc(value))

    def token(self, key, where):
        if key.startswith(">"):
            return self.partial(key[1:].strip(), where)
        kind, _, arg = key.partition(":")
        if kind in ("f", "fw", "Fw", "fs", "v", "vw", "Vw") and arg:
            return self.fact(kind, arg, where)
        if kind == "t" and arg:
            if arg not in facts.TEXT:
                stop("{}: no text named '{}'".format(where, arg))
            return esc(facts.TEXT[arg])
        if kind in ("d", "ds") and arg:
            d = dt.date.fromisoformat(arg)
            shown = long_date(d) if kind == "d" else "{} {}".format(d.day, MONTHS[d.month - 1])
            return '<time datetime="{}">{}</time>'.format(arg, shown)
        if kind == "dm" and arg:
            y, m = arg.split("-")
            return '<time datetime="{}">{} {}</time>'.format(arg, MONTHS[int(m) - 1], y)
        if kind == "dy" and arg:
            if not re.fullmatch(r"\d{4}", arg):
                stop("{}: bad year '{}'".format(where, arg))
            return '<time datetime="{0}">{0}</time>'.format(arg)
        if kind == "asset" and arg:
            if arg not in self.assets:
                stop("{}: no asset named '{}'".format(where, arg))
            return self.assets[arg]
        if kind == "jobs" and arg:
            return jobs_html(arg)
        if key in self.ctx:
            return self.ctx[key]
        stop("{}: unknown token {{{{{}}}}}".format(where, key))

    def render(self, text, where):
        text = self.blocks(text, where)
        return TOKEN.sub(lambda m: self.token(m.group(1).strip(), where), text)


META = re.compile(r"\A\s*<!--(.*?)-->\s*", re.S)


def parse_page(name):
    text = read("content", name)
    m = META.match(text)
    if not m:
        stop("content/{}: missing the metadata comment".format(name))
    meta = {}
    for line in m.group(1).strip().splitlines():
        key, sep, value = line.partition(":")
        if not sep:
            stop("content/{}: bad metadata line '{}'".format(name, line))
        meta[key.strip()] = value.strip()
    for need in ("title", "description", "path"):
        if need not in meta:
            stop("content/{}: metadata needs '{}'".format(name, need))
    return meta, text[m.end():]


def out_path(url_path):
    if url_path.endswith("/"):
        return url_path.strip("/") + ("/" if url_path != "/" else "") + "index.html"
    return url_path.lstrip("/")


def nav_html(pages, current):
    items = []
    for meta in pages:
        if not meta.get("nav"):
            continue
        cur = ' aria-current="page"' if meta["path"] == current else ""
        items.append('<a href="{}"{}>{}</a>'.format(esc(meta["path"]), cur, esc(meta["nav"])))
    return "\n".join(items)


def main():
    draft = "--draft" in sys.argv
    if os.path.isdir(DIST):
        shutil.rmtree(DIST)
    os.makedirs(DIST)
    assets = build_assets()

    sha = git_sha()
    now = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
    stamp = {
        "sha": sha or "dev",
        "sha_short": sha[:7] if sha else "dev",
        "built_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "built_at_text": "{} at {} UTC".format(long_date(now.date()), now.strftime("%H:%M")),
    }

    loaded = []
    for name in sorted(os.listdir(os.path.join(ROOT, "content"))):
        if name.endswith(".html"):
            meta, body = parse_page(name)
            meta["file"] = name
            loaded.append((meta, body))
    loaded.sort(key=lambda p: int(p[0].get("order", "99")))
    metas = [m for m, _ in loaded]
    paths = [m["path"] for m in metas]
    if len(set(paths)) != len(paths):
        stop("two pages share a path")

    origin = facts.TEXT["origin"]
    base = read("templates", "base.html")
    used = set()
    for meta, body in loaded:
        where = "content/" + meta["file"]
        hidden = meta.get("index") == "no"
        ctx = dict(stamp)
        r = Renderer(assets, ctx)
        ctx.update({
            "title": r.render(esc(meta["title"]), where),
            "description": r.render(esc(meta["description"]), where),
            "path": esc(meta["path"]),
            "slug": esc(os.path.splitext(meta["file"])[0]),
            "nav": nav_html(metas, meta["path"]),
            "resume_main": resume_html(),
            "resume_head": resume_head_html(),
            "certs": certs_html(),
            "timeline": timeline_svg(),
            "facts_table": facts_table(),
            "head_extra": '<meta name="robots" content="noindex">' if hidden else
                          '<link rel="canonical" href="{}{}">'.format(esc(origin), esc(meta["path"])),
        })
        ctx["body"] = label_cells(r.render(body, where), where)
        page = r.render(base, "templates/base.html")
        if "{{" in page or "}}" in page:
            stop("{}: a token was left unrendered".format(where))
        write(out_path(meta["path"]), page)
        used |= r.facts_used

    unused = sorted(set(facts.FACTS) - used - set(getattr(facts, "RESUME_ONLY", ())))
    if unused:
        msg = "facts.py has entries no page shows: " + ", ".join(unused)
        if not draft:
            stop(msg)
        print("draft: " + msg)

    listed = [m for m in metas if m.get("index") != "no" and m["path"].endswith("/")]
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n'
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
          "".join("  <url><loc>{}{}</loc><lastmod>{}</lastmod></url>\n".format(
              origin, m["path"], now.date().isoformat()) for m in listed) + "</urlset>\n")
    write("robots.txt", "User-agent: *\nAllow: /\nSitemap: {}/sitemap.xml\n".format(origin))
    write("build.json", json.dumps({"sha": stamp["sha"], "built_at": stamp["built_at"]}) + "\n")
    if not os.environ.get("CI"):
        # The server writes the real one at deploy time. This lets a local preview work.
        write("deploy.json", json.dumps({"channel": "local", "sha": stamp["sha"],
                                         "deployed_at": stamp["built_at"]}) + "\n")
    print("built {} pages, {} assets, {} of {} facts shown, commit {}".format(
        len(loaded), len(assets), len(used), len(facts.FACTS), stamp["sha_short"]))

    if "--serve" in sys.argv:
        import functools
        import http.server
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=DIST)
        print("serving http://127.0.0.1:8377  (Ctrl-C to stop)")
        http.server.ThreadingHTTPServer(("127.0.0.1", 8377), handler).serve_forever()


if __name__ == "__main__":
    main()
