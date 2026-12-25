# theclamlife.com

The source of [theclamlife.com](https://theclamlife.com): a small static site about my work on large enterprise distributed systems and hybrid cloud, and about Blue Sail Technologies, the AI-native company I founded in 2025.

There is no framework and nothing to install. A Python script builds the pages, a second one checks them, and both use only the standard library (Python 3.9 or later).

```
python3 build.py            # writes dist/
python3 verify.py           # exits 1 if any check fails
python3 build.py --serve    # builds, then serves dist/ on http://127.0.0.1:8377
```

## Every number has one source

No page contains a typed number. Each figure is a named entry in `facts.py` with a note saying where it comes from, and a page asks for it by name:

```
The estate had {{f:servers}} servers.              ->  The estate had 2,000+ servers.
{{Fw:years_wall_street}} years on Wall Street.    ->  Twelve years on Wall Street.
```

`build.py` stops on a name it does not know and on a fact no page shows. `verify.py` then reads the built pages and fails if

- a number appears in prose that is not a listed fact;
- a fact disagrees with what the checker works out for itself from the resume's dates, AWS's prices and the counts in `data/resume.py`;
- a link, an anchor or an asset does not resolve;
- a page uses inline script or style, or loads anything from another origin (the server's Content-Security-Policy would block it anyway);
- a page, with its CSS, JavaScript and images, weighs more than the budget in `facts.py`;
- text contrast in either theme falls below 4.5 to 1;
- a box that scrolls sideways is not the positioning parent of what it holds, which would let a hidden label make a page wider than a phone screen;
- a cell of a wide table does not carry the name of its column, which a phone shows beside it;
- anything that looks like an account number, an IP address or an email address appears in the source or the output.

The list of every fact, with its source, is published on the site under "How this site runs".

## Layout

| Path | What it holds |
|---|---|
| `content/` | One file per page: a comment block of metadata, then the body |
| `templates/` | The page shell and shared pieces |
| `assets/` | One stylesheet, two small scripts, the icon and the share image. Each is served under a name that contains its hash |
| `facts.py` | Every number and link the site shows, and the switches for things that are not true yet |
| `data/resume.py` | The resume. It feeds the Resume and Experience pages, and the PDF is made from the same data |
| `build.py` | Builds `dist/` |
| `verify.py` | Checks `dist/` |
| `tools/og.py` | Redraws the share image. Run by hand; it needs Chrome |

`facts.py` has a few switches (`FLAGS`), such as whether a repository is public yet or whether the rebuild drill has been run. A page can show one sentence before and another after, so the site never claims something ahead of time.

## Small screens

No page is wider than the screen it is on. Three things keep that true:

- The drawing on the home page is drawn twice, side by side and stacked, and the stylesheet shows the one that fits.
- A table that needs more width than the screen has is shown as one card for each row: the row's heading, then each cell under the name of its column. `build.py` copies that name from the table's own headings into `data-th`, so the two cannot differ.
- The diagrams and the menu scroll sideways inside their own boxes, and the page around them does not.

## How a change reaches the site

1. A push to `main` runs the build and the checker in GitHub Actions.
2. The output is uploaded to S3 as one archive named for the commit.
3. The workflow points the preview at that commit, and the server unpacks it and switches a symbolic link. A test then fetches `/deploy.json` from the preview and fails the run unless it reports the new commit.
4. Promoting a commit to the live site is a second workflow, started by hand.

GitHub Actions signs in to AWS with OIDC. No AWS key is stored in this repository, in its settings or on the server. The server, its network and its configuration are in [aws-infra](https://github.com/mcman2017/aws-infra).

## How it was written

I planned the site, chose what it says and reviewed every page. An AI coding agent wrote most of the code and the first drafts, working to that plan, and its commits carry a co-author line. The claims are mine: each one is in a repository or in my own notes, and I can talk about any of them.
