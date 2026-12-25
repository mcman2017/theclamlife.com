#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Check dist/ before it ships. Python 3.9 standard library only.

    python3 verify.py            all checks; exits 1 if any fails
    python3 verify.py --online   also fetch every external link

What is checked
  structure  every page parses, tags balance, one h1, a title, a description
  links      every internal link, asset and #anchor resolves
  numbers    every figure shown matches facts.py, and facts.py matches values
             re-derived here from the resume's dates, AWS prices and counts;
             a number in prose that is not a listed fact fails the build
  policy     no inline script or style and nothing loaded from another origin,
             which is what the server's Content-Security-Policy enforces
  privacy    no account numbers, IP addresses, email addresses or 32-character
             ids, and no word from a private deny list kept out of this repository
  weight     each page with its CSS, JS and images stays under the budget
  theme      the two dark blocks in style.css match; text contrast is 4.5 or more
  layout     every box that scrolls sideways is the positioning parent of what
             it holds, so a hidden label cannot make a page wider than a phone;
             every cell of a wide table carries the name of its column, which
             a phone shows beside it
"""
import gzip
import html
import os
import re
import sys
from decimal import Decimal as D
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "data"))

import facts  # noqa: E402
import resume as R  # noqa: E402

DIST = os.path.join(ROOT, "dist")
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
QUIET = {"script", "style", "code", "pre", "time", "title", "desc"}   # text here is not prose
WORDS = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight",
         "nine", "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen",
         "sixteen", "seventeen", "eighteen", "nineteen", "twenty"]

# Technical names that contain digits and are not figures.
TERM_OK = re.compile(
    r"^(SHA-(1|256)|MD5|ARM64|R640|S3|EC2|IMDSv2|AL2023|IPv[46]|HTTP/[123]|Sev-1|Tier-3|K8s|"
    r"t4g\.(nano|micro|small)|gp3|us-east-1|P-256|ML-KEM-768|ML-DSA-65|x86|L[47]|24x7|OAuth2|Web3|"
    r"H\.264|Db2|pgvector|[Dd]ay-2|Route\s?53|i18n|v[0-9]+|(github\.com/)?mcman2017(/[A-Za-z0-9._-]+)?)$")
# Product names and versions that are two words long. Removed before the digit scan.
TERM_PHRASE_OK = re.compile(r"\b(TLS 1\.[0-3]|Route 53|Apache-2\.0|OpenStack 16(, 17 and 18)?|Fortune 100|Muse Glimmer 30B)(?!\w|\.\d)")
# Spelled-out counts that are about the page itself, not claims. Add with care.
PHRASE_OK = set()
NUMBER_WORD = re.compile(
    r"\b(three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|"
    r"seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|"
    r"thousand|million|billion|dozen)\b(?:[\s-]+(\w+))?", re.I)
DIGIT_TOKEN = re.compile(r"[^\s()\[\],;:!?\"\u201c\u201d\u2018\u2019]*\d[^\s()\[\],;:!?\"\u201c\u201d\u2018\u2019]*")

problems = []
notes = []


def fail(area, msg):
    problems.append("{:<10} {}".format(area, msg))


def ok(area, msg):
    notes.append("{:<10} {}".format(area, msg))


# --------------------------------------------------------------- page parser

class Page(HTMLParser):
    def __init__(self, rel):
        HTMLParser.__init__(self, convert_charrefs=True)
        self.rel = rel
        self.stack = []            # (tag, quiet?)
        self.ids = set()
        self.refs = []             # (tag, attribute, value, rel attribute)
        self.h1 = 0
        self.title = ""
        self.description = None
        self.lang = None
        self.has_canonical = False
        self.noindex = False
        self.prose = []            # text that must not hold unlisted numbers
        self.facts = []            # (name, shown text)
        self._fact = None
        self._in_title = False
        self.errors = []

    def quiet(self):
        return any(q for _, q in self.stack)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.element(tag, a)
        if tag not in VOID:
            cls = (a.get("class") or "").split()
            q = tag in QUIET or "data-source" in a or "fact" in cls
            self.stack.append((tag, q))
            if "fact" in cls and "data-fact" in a:
                if self._fact is not None:
                    self.errors.append("a fact inside a fact")
                self._fact = [a["data-fact"], "", len(self.stack)]
            if tag == "title" and len(self.stack) == 3:
                self._in_title = True

    def handle_startendtag(self, tag, attrs):
        self.element(tag, dict(attrs))

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if not self.stack or self.stack[-1][0] != tag:
            self.errors.append("</{}> closes <{}> near line {}".format(
                tag, self.stack[-1][0] if self.stack else "nothing", self.getpos()[0]))
            return
        if self._fact is not None and self._fact[2] == len(self.stack):
            self.facts.append((self._fact[0], self._fact[1].strip()))
            self._fact = None
        self.stack.pop()
        if tag == "title":
            self._in_title = False

    def handle_data(self, data):
        if self._fact is not None:
            self._fact[1] += data
        if self._in_title:
            self.title += data
        if not self.quiet() and any(t == "body" for t, _ in self.stack):
            self.prose.append(data)

    def element(self, tag, a):
        if "id" in a:
            if a["id"] in self.ids:
                self.errors.append("id '{}' is used twice".format(a["id"]))
            self.ids.add(a["id"])
        if tag == "html":
            self.lang = a.get("lang")
        if tag == "h1":
            self.h1 += 1
        if tag == "meta" and a.get("name") == "description":
            self.description = a.get("content", "")
        if tag == "meta" and a.get("name") == "robots" and "noindex" in a.get("content", ""):
            self.noindex = True
        if tag == "link" and a.get("rel") == "canonical":
            self.has_canonical = True
        for key in ("href", "src"):
            if key in a:
                self.refs.append((tag, key, a[key], a.get("rel", "")))
        # what the Content-Security-Policy would block, caught here first
        if tag == "style":
            self.errors.append("a <style> element (the policy allows only the stylesheet)")
        if tag == "script" and not a.get("src"):
            self.errors.append("an inline <script>")
        if tag in ("iframe", "object", "embed", "form", "base"):
            self.errors.append("a <{}> element".format(tag))
        for key in a:
            if key == "style":
                self.errors.append("a style attribute on <{}>".format(tag))
            if key.startswith("on"):
                self.errors.append("an {} attribute on <{}>".format(key, tag))
        if tag == "img" and not a.get("alt") and a.get("alt") != "":
            self.errors.append("an <img> without alt text")


def dist_files():
    out = []
    for base, _, names in os.walk(DIST):
        for n in sorted(names):
            out.append(os.path.relpath(os.path.join(base, n), DIST))
    return sorted(out)


def url_to_file(url):
    path = url.split("#")[0].split("?")[0]
    if path.endswith("/"):
        path += "index.html"
    return path.lstrip("/")


# ------------------------------------------------------- numbers, re-derived

def month_number(text):
    keys = {"jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6, "jul": 7,
            "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12}
    text = text.strip()
    if text.lower() == "present":
        return facts.AS_OF.year * 12 + facts.AS_OF.month - 1
    name, year = text.split()
    return int(year) * 12 + keys[name[:3].lower()] - 1


def expected_facts():
    """Values worked out here, without using the sums in facts.py."""
    spans = {}
    for job in R.JOBS:
        a, b = [month_number(p) for p in job["dates"].split("\u2013")]
        lo, hi = spans.get(job["org"], (a, b))
        spans[job["org"]] = (min(lo, a), max(hi, b))
    fid, tw, ibm, kyn = spans["Fidessa"], spans["Tradeweb Markets"], spans["IBM"], spans["Kyndryl"]
    exp = {
        "years_fidessa": (fid[1] - fid[0]) // 12,
        "years_tradeweb": (tw[1] - tw[0]) // 12,
        "years_wall_street": (tw[1] - fid[0]) // 12,
        "years_enterprise": (kyn[1] - ibm[0]) // 12,
        "years_total": (kyn[1] - fid[0] + 6) // 12,       # first role to now, to the nearest year
        "career_start_year": fid[0] // 12,
    }
    exp = dict((k, str(v)) for k, v in exp.items())

    # AWS prices, typed a second time on purpose (us-east-1, on demand).
    ipv4 = (D("0.005") * 730).quantize(D("0.01"))
    disk = (D("0.08") * 10).quantize(D("0.01"))
    month = ipv4 + disk
    inst = (D("0.0168") * 730).quantize(D("0.01"))
    credit = D("16.83")
    exp.update({
        "site_ipv4_month": "${}".format(ipv4), "site_disk_month": "${}".format(disk),
        "site_storage_month": "$0.00", "site_month": "${}".format(month),
        "site_instance_month": "${}".format(inst),
        "site_month_after_trial": "${}".format(month + inst),
        "aws_credit": "${}".format(credit),
        "credit_months": str((credit / month).quantize(D("0.1"))),
        "site_disk_gb": "10",
    })
    return exp


def resume_text():
    parts = [R.SUMMARY] + [t for _, t in R.RESULTS]
    for job in R.JOBS:
        parts.append(job.get("note", ""))
        parts.extend(job["bullets"])
    return " ".join(parts)


# Facts that must also appear, in these words, in the resume.
IN_RESUME = {
    "hosted_firms": "50+ hosted client", "perl_lines": "800+ line", "control_m_jobs": "500+ production",
    "fix_uptime_before": "from 65%", "fix_uptime_after": "to 99%", "hardening_years": "two-year",
    "axoni_people": "under 100", "servers": "2,000+ Dell", "data_centers": "three data centers",
    "openstack_clusters": "20 OpenStack clusters", "ocp_months_before": "six months or more",
    "ocp_hours_after": "about an hour", "splunk_dashboards": "11 dashboards",
    "namespaces": "70 namespaces", "pods": "364 running pods", "reloads_per_day": "288 model reloads a day",
    "dr_failover_window_s": "for 35 and", "dr_failback_window_s": "38 seconds", "vault_nodes": "three-node Raft",
    "years_total": "20 years", "gateway_tenants": "19 tenants",
    "qr_kinds": "six CRDs", "backup_hours": "every six hours",
}


def check_numbers(pages):
    exp = expected_facts()
    for name, want in sorted(exp.items()):
        if name not in facts.FACTS:
            fail("numbers", "facts.py has no '{}'".format(name))
        elif facts.FACTS[name][0] != want:
            fail("numbers", "{}: facts.py says {}, re-derived {}".format(name, facts.FACTS[name][0], want))
    text = resume_text()
    for name, phrase in sorted(IN_RESUME.items()):
        if name not in facts.FACTS:
            fail("numbers", "{}: cross-checked with the resume, but facts.py has no such entry".format(name))
        elif phrase not in text:
            fail("numbers", "{}: the resume no longer says '{}'".format(name, phrase))

    shown = 0
    for rel, page in pages:
        for name, text_shown in page.facts:
            shown += 1
            if name not in facts.FACTS:
                fail("numbers", "{}: shows unknown fact '{}'".format(rel, name))
                continue
            want = facts.FACTS[name][0]
            forms = {want}
            if want.isdigit() and int(want) < len(WORDS):
                forms.add(WORDS[int(want)])
            if text_shown.lower() not in forms:
                fail("numbers", "{}: {} shows '{}', facts.py says '{}'".format(rel, name, text_shown, want))
        prose = TERM_PHRASE_OK.sub(" ", " ".join(page.prose))
        for token in DIGIT_TOKEN.findall(prose):
            token = token.strip(".\u2013-\u00b7")
            if token and not TERM_OK.match(token):
                fail("numbers", "{}: '{}' is not a listed fact (use a fact token, <code> or <time>)".format(rel, token))
        for m in NUMBER_WORD.finditer(prose):
            phrase = " ".join(p for p in (m.group(1), m.group(2)) if p).lower()
            if phrase not in PHRASE_OK:
                fail("numbers", "{}: '{}' is a spelled-out figure outside a fact".format(rel, phrase))
    ok("numbers", "{} facts, {} re-derived, {} cross-checked with the resume, {} shown on pages".format(
        len(facts.FACTS), len(exp), len(IN_RESUME), shown))


# --------------------------------------------------------------------- links

def check_links(pages, files, online):
    known = set(files)
    ids = dict((rel, page.ids) for rel, page in pages)
    internal, external = 0, set()
    for rel, page in pages:
        for tag, key, value, rel_attr in page.refs:
            if value.startswith(("http://", "https://")):
                if tag in ("script", "img", "source", "video", "audio") or (tag == "link" and rel_attr != "canonical"):
                    fail("policy", "{}: <{}> loads {} from another origin".format(rel, tag, value))
                elif tag == "a":
                    external.add(value)
                    if "noopener" not in rel_attr:
                        fail("links", "{}: external link {} lacks rel=noopener".format(rel, value))
                    if value.startswith("http://"):
                        fail("links", "{}: {} is not https".format(rel, value))
                continue
            if value.startswith(("mailto:", "tel:", "javascript:", "data:")):
                fail("policy", "{}: a {} link".format(rel, value.split(":")[0]))
                continue
            internal += 1
            if value.startswith("#"):
                if value[1:] not in page.ids:
                    fail("links", "{}: no element with id '{}'".format(rel, value[1:]))
                continue
            if not value.startswith("/"):
                fail("links", "{}: '{}' should be an absolute path".format(rel, value))
                continue
            target = url_to_file(value)
            if target not in known:
                fail("links", "{}: {} does not exist".format(rel, value))
            elif "#" in value and value.split("#")[1] not in ids.get(target, set()):
                fail("links", "{}: {} has no such anchor".format(rel, value))
            if tag == "script" and not value.startswith("/assets/"):
                fail("policy", "{}: script {} is not under /assets/".format(rel, value))
    ok("links", "{} internal references resolve, {} external links".format(internal, len(external)))
    if online:
        import urllib.request
        for url in sorted(external):
            try:
                req = urllib.request.Request(url, method="GET", headers={"User-Agent": "link-check"})
                with urllib.request.urlopen(req, timeout=20) as r:
                    status = r.status
            except Exception as e:  # noqa: BLE001
                status = getattr(e, "code", None) or str(e)
            line = "{} -> {}".format(url, status)
            # LinkedIn answers automated clients with 999; that is not a broken link.
            if status in (200, 999) or (isinstance(status, int) and 300 <= status < 400):
                ok("online", line)
            else:
                fail("online", line)


# ----------------------------------------------------------------- structure

def check_structure(pages):
    titles, descriptions = {}, {}
    for rel, page in pages:
        for e in page.errors:
            fail("structure" if e.startswith(("</", "id ", "a fact")) else "policy", "{}: {}".format(rel, e))
        if page.stack:
            fail("structure", "{}: unclosed <{}>".format(rel, page.stack[-1][0]))
        if page.h1 != 1:
            fail("structure", "{}: {} h1 elements, want 1".format(rel, page.h1))
        if page.lang != "en":
            fail("structure", "{}: <html> needs lang=\"en\"".format(rel))
        title = page.title.strip()
        if not title:
            fail("structure", "{}: empty title".format(rel))
        if title in titles:
            fail("structure", "{}: same title as {}".format(rel, titles[title]))
        titles[title] = rel
        d = page.description
        if not d or not (50 <= len(d) <= 230):
            fail("structure", "{}: description is {} characters, want 50 to 230".format(rel, len(d or "")))
        if d in descriptions:
            fail("structure", "{}: same description as {}".format(rel, descriptions[d]))
        descriptions[d] = rel
        if not (page.has_canonical or page.noindex):
            fail("structure", "{}: needs a canonical link or noindex".format(rel))
    ok("structure", "{} pages parse, each with one h1, a title and a description".format(len(pages)))


# -------------------------------------------------------------------- weight

def check_weight(pages):
    budget = int(facts.FACTS["page_budget_kb"][0]) * 1024
    worst = (0, "")
    for rel, page in pages:
        seen, total, zipped = set(), 0, 0
        parts = [rel] + [url_to_file(v) for t, k, v, r in page.refs
                         if v.startswith("/assets/") and (t in ("script", "img") or (t == "link"))]
        for part in parts:
            path = os.path.join(DIST, part)
            if part in seen or not os.path.isfile(path):
                continue
            seen.add(part)
            with open(path, "rb") as fh:
                data = fh.read()
            total += len(data)
            zipped += len(gzip.compress(data, 9))
        if total > budget:
            fail("weight", "{}: {:.1f} KB with its assets, budget {} KB".format(rel, total / 1024.0, budget // 1024))
        if total > worst[0]:
            worst = (total, "{} at {:.1f} KB ({:.1f} KB gzipped)".format(rel, total / 1024.0, zipped / 1024.0))
    ok("weight", "heaviest page: {}; budget {} KB".format(worst[1], budget // 1024))


# --------------------------------------------------------------------- theme

def luminance(hex_color):
    v = [int(hex_color[i:i + 2], 16) / 255.0 for i in (1, 3, 5)]
    v = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in v]
    return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]


def contrast(a, b):
    la, lb = sorted([luminance(a), luminance(b)], reverse=True)
    return (la + 0.05) / (lb + 0.05)


def check_theme():
    with open(os.path.join(ROOT, "assets", "style.css"), encoding="utf-8") as fh:
        css = fh.read()
    blocks = re.findall(r"/\* dark:begin \*/(.*?)/\* dark:end \*/", css, re.S)
    norm = [" ".join(b.split()) for b in blocks]
    if len(norm) != 2 or norm[0] != norm[1]:
        fail("theme", "style.css: want two identical dark blocks, found {}".format(len(norm)))
        return
    light = css.split("@media (prefers-color-scheme:dark)")[0]
    lowest = 99.0
    for label, block in (("light", light), ("dark", norm[0])):
        tok = dict(re.findall(r"(--[a-z0-9-]+):\s*(#[0-9a-fA-F]{6})\b", block))
        pairs = [("--text", "--page"), ("--text", "--surface"), ("--text", "--surface-2"),
                 ("--text-2", "--page"), ("--text-2", "--surface"), ("--text-2", "--surface-2"),
                 ("--link", "--page"), ("--link", "--surface"),
                 ("--warn-ink", "--surface"), ("--live-ink", "--surface"), ("--warn-ink", "--page")]
        for fg, bg in pairs:
            if fg not in tok or bg not in tok:
                fail("theme", "{}: token {} or {} is missing".format(label, fg, bg))
                continue
            c = contrast(tok[fg], tok[bg])
            lowest = min(lowest, c)
            if c < 4.5:
                fail("theme", "{}: {} on {} has contrast {:.2f}, want 4.5".format(label, fg, bg, c))
    era = dict(re.findall(r"(--era-[a-z]+):\s*(#[0-9a-fA-F]{6})\b", light))
    for name, color in era.items():
        c = contrast("#ffffff", color)
        lowest = min(lowest, c)
        if c < 4.5:
            fail("theme", "white on {} has contrast {:.2f}, want 4.5".format(name, c))
    ok("theme", "dark blocks match; lowest text contrast {:.2f}".format(lowest))


# -------------------------------------------------------------------- layout

SCROLLS = re.compile(r"overflow(?:-x)?\s*:\s*(?:auto|scroll)")
POSITIONED = re.compile(r"position\s*:\s*(?:relative|absolute|fixed|sticky)")


def check_layout():
    """A box that scrolls sideways must be the positioning parent of what it holds.

    .vh hides a label from sight by positioning it absolutely, and such a label is
    placed from its nearest positioned ancestor. If that is the page and not the
    scrolling box, the box does not clip it: in a wide table the label lands past
    the right edge of a phone screen, the page becomes as wide as the table, and
    the phone shows the whole page at a fraction of its size."""
    with open(os.path.join(ROOT, "assets", "style.css"), encoding="utf-8") as fh:
        css = re.sub(r"/\*.*?\*/", "", fh.read(), flags=re.S)
    scrolls, positioned = set(), set()
    for selectors, body in re.findall(r"([^{}]+)\{([^{}]*)\}", css):
        names = [" ".join(part.split()) for part in selectors.split(",") if part.strip()]
        if SCROLLS.search(body):
            scrolls.update(names)
        if POSITIONED.search(body):
            positioned.update(names)
    for name in sorted(scrolls - positioned):
        fail("layout", "style.css: '{}' scrolls sideways but is not a positioning parent; "
                       "add it to the position:relative rule".format(name))
    if not scrolls:
        fail("layout", "style.css: found no box that scrolls sideways, so this check is not reading the file")
    ok("layout", "{} boxes scroll sideways and each is the positioning parent of what it holds".format(len(scrolls)))


WIDE_TABLE = re.compile(r'<div class="tbl-wrap ([^"]*)">\s*<table\b[^>]*>(.*?)</table>', re.S)


def check_tables(files):
    """A cell of a wide table must carry the name of its column.

    A table that needs more width than a phone has is shown there as one card
    for each row, with the column headings hidden. style.css then prints each
    cell's data-th above it, so a cell without one, or with another column's,
    would be shown with no label or the wrong one."""
    tables = cells = 0
    for rel in files:
        if not rel.endswith(".html"):
            continue
        with open(os.path.join(DIST, rel), encoding="utf-8") as fh:
            page = fh.read()
        for m in WIDE_TABLE.finditer(page):
            if not set(m.group(1).split()) & {"wide", "envs"}:
                continue
            tables += 1
            head = re.search(r"<thead>(.*?)</thead>", m.group(2), re.S)
            body = re.search(r"<tbody>(.*?)</tbody>", m.group(2), re.S)
            if not head or not body:
                fail("layout", "{}: a wide table has no thead or no tbody".format(rel))
                continue
            names = [html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
                     for h in re.findall(r"<th\b[^>]*>(.*?)</th>", head.group(1), re.S)]
            for row in re.findall(r"<tr\b[^>]*>(.*?)</tr>", body.group(1), re.S):
                found = re.findall(r"<(th|td)\b([^>]*)>", row)
                if len(found) != len(names):
                    fail("layout", "{}: a row of a wide table has {} cells under {} headings".format(rel, len(found), len(names)))
                    continue
                for name, (tag, attrs) in zip(names, found):
                    if tag != "td":
                        continue
                    cells += 1
                    label = re.search(r'data-th="([^"]*)"', attrs)
                    if not label or html.unescape(label.group(1)) != name:
                        fail("layout", "{}: a cell under '{}' in a wide table does not carry that name in data-th".format(rel, name))
    if not tables:
        fail("layout", "found no wide table in dist/, so this check is not reading the pages")
    ok("layout", "{} wide tables: each of their {} cells carries the name of its column for a phone".format(tables, cells))


# ------------------------------------------------------------------- privacy

TEXT_EXT = (".html", ".css", ".js", ".json", ".txt", ".xml", ".svg", ".py", ".md", ".yml", ".yaml", ".toml", "")
SKIP_DIRS = {"dist", ".git", "__pycache__", "node_modules"}
ACCOUNT = re.compile(r"(?<![\d.])\d{12}(?![\d.])|(?<!\d)\d{4}[- ]\d{4}[- ]\d{4}(?!\d)")
IPV4 = re.compile(r"(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}(?![\d.])")
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")
HEX32 = re.compile(r"(?<![0-9a-fA-F])[0-9a-f]{32}(?![0-9a-fA-F])")   # the shape of an account or zone id
IP_OK = {"127.0.0.1", "0.0.0.0"}


def deny_list():
    path = os.environ.get("SITE_DENYLIST_FILE") or os.path.join(ROOT, "..", "career", "denylist.txt")
    if not os.path.isfile(path):
        return None
    with open(path, encoding="utf-8") as fh:
        terms = [line.strip() for line in fh if line.strip() and not line.startswith("#")]
    return [(t, re.compile(r"(?<![A-Za-z0-9])" + re.escape(t) + r"(?![A-Za-z0-9])", re.I)) for t in terms]


def scan_tree(base, label, deny):
    count = 0
    for folder, dirs, names in os.walk(base):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS or base == DIST]
        for n in sorted(names):
            if os.path.splitext(n)[1].lower() not in TEXT_EXT or n.startswith(".DS_"):
                continue
            path = os.path.join(folder, n)
            rel = label + os.path.relpath(path, base)
            try:
                with open(path, encoding="utf-8") as fh:
                    text = fh.read()
            except (UnicodeDecodeError, OSError):
                continue
            count += 1
            for m in ACCOUNT.finditer(text):
                fail("privacy", "{}: a 12-digit number".format(rel))
            for m in IPV4.finditer(text):
                if m.group(0) not in IP_OK:
                    fail("privacy", "{}: an IP address".format(rel))
            for m in EMAIL.finditer(text):
                fail("privacy", "{}: an email address".format(rel))
            for m in HEX32.finditer(text):
                fail("privacy", "{}: a 32-character hex id".format(rel))
            for term, rx in deny or []:
                if rx.search(text):
                    # the term itself is not printed: this output can end up in a public log
                    fail("privacy", "{}: a deny-listed term ({} letters, starts '{}')".format(rel, len(term), term[:1]))
    return count


def check_privacy():
    deny = deny_list()
    n = scan_tree(DIST, "dist/", deny) + scan_tree(ROOT, "", deny)
    ok("privacy", "{} files scanned for account numbers, IP addresses and email addresses; deny list: {}".format(
        n, "{} terms".format(len(deny)) if deny is not None else "not present here, pattern checks only"))


# ---------------------------------------------------------------------- main

def main():
    if not os.path.isdir(DIST):
        raise SystemExit("verify: run build.py first")
    files = dist_files()
    pages = []
    for rel in files:
        if rel.endswith(".html"):
            p = Page(rel)
            with open(os.path.join(DIST, rel), encoding="utf-8") as fh:
                p.feed(fh.read())
            p.close()
            pages.append((rel, p))
    check_structure(pages)
    check_links(pages, files, "--online" in sys.argv)
    check_numbers(pages)
    check_weight(pages)
    check_theme()
    check_layout()
    check_tables(files)
    check_privacy()
    for line in notes:
        print("ok    " + line)
    for line in problems:
        print("FAIL  " + line)
    if problems:
        raise SystemExit("verify: {} problem(s)".format(len(problems)))
    print("verify: all checks passed")


if __name__ == "__main__":
    main()
