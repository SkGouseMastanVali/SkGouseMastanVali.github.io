# Gouse Shaik — Data Engineer Portfolio

A static portfolio site, hosted free on GitHub Pages at
**https://skgousemastanvali.github.io/**.

- **All content lives in one file:** [`content/profile.yaml`](content/profile.yaml)
- A ~150-line Python script ([`build.py`](build.py)) turns that YAML into the site.
- GitHub Actions rebuilds and deploys automatically on every push to `main`.
- No backend, no database, no paid services, no JavaScript framework.

```
portfolio/
├── content/profile.yaml          ← edit this to change anything on the site
├── static/
│   ├── logos/org/ · logos/tech/  ← company, college and tool logos
│   ├── resume/Gouse_Shaik_Data_Engineer_Resume.pdf   ← replace to update resume
│   ├── img/og-image.png          ← LinkedIn share preview (1200×630)
│   ├── css/styles.css            ← colours at the top (:root)
│   ├── js/main.js                ← menu, scroll fade-in (optional enhancements)
│   └── favicon.svg
├── templates/index.html.j2       ← page layout (rarely needs touching)
├── scripts/make_og_image.py      ← regenerates the share preview image
├── build.py                      ← builds ./dist and checks links
└── .github/workflows/deploy.yml  ← build + deploy to GitHub Pages
```

---

## Everyday updates

You never need to touch HTML. Edit, preview, push.

### Preview locally

```bash
cd ~/git_repos/portfolio
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt   # first time only
```

```bash
.venv/bin/python build.py --check && python3 -m http.server 8000 --directory dist
```

Open http://localhost:8000.

### Update your resume

Replace `static/resume/Gouse_Shaik_Data_Engineer_Resume.pdf` with the new PDF,
**keeping the same file name**, then push. Every View/Download button picks it up.

### Change your title, intro or summary

Edit `person:` and `summary:` in `content/profile.yaml`. The `highlights:` are the
four headline numbers. Keep every one traceable to your resume.

### Add a new job

Copy an existing block under `experience:` to the **top** of the list:

```yaml
  - company: "New Company"
    role: "Senior Data Engineer"
    type: "Employer"          # or "Contract"; for your records, not displayed
    location: "USA"
    start: "Mar 2027"
    end: "Present"
    summary: "One line on what the team does."
    points:
      - "What you built, with what, and the measurable result."
    tech: ["BigQuery", "Airflow"]
```

Remember to change the previous job's `end:` from `"Present"`.

**New title at the same company** (promotion or title change): don't add a second
company entry. Add a role at the top of that company's `roles:` list instead, and
the site shows both titles under one company. See the first entry under `experience:` in `content/profile.yaml` for the format.

### Add a personal GitHub project

Add a block under `projects:`:

```yaml
  - title: "Streaming pipeline demo"
    repo: "https://github.com/SkGouseMastanVali/your-repo"
    description: "Two or three sentences on the problem and design."
    result: "Optional one-line outcome."
    tech: ["Kafka", "PySpark", "Docker"]
```

### Add a professional case study

Copy a block under `case_studies:` and give it a unique `id`. The `diagram:` list
draws the architecture flow, left to right on desktop and top to bottom on mobile.
Keep stages generic (e.g. "Object storage", "Warehouse"), with **no internal
project names, hostnames, table names or numbers you aren't allowed to share**.

### Add a skill or certification

Add to the right `skills:` category. `also:` holds tools you know but haven't used
in a production role; they display separately under "Working knowledge".
For certifications, paste a verification URL into `url:` if you have one.

### Logos and tool icons

- **Company or college logo:** put the file in `static/logos/org/` (SVG or PNG on a
  transparent or white background) and set `logo: "logos/org/<file>"` on that
  job or school. Leave `logo: ""` to show initials instead.
- **Tool icon:** put an SVG in `static/logos/tech/` and add a line under `icons:` at
  the bottom of `profile.yaml`, e.g. `snowflake: snowflake`. From then on, any chip,
  hero logo or diagram step with that name shows the icon. Free sources:
  [Devicon](https://devicon.dev) (MIT) and [Simple Icons](https://simpleicons.org) (CC0).
- **Hero logo strip:** edit `hero_stack:` near the top of `profile.yaml`.
- **Diagram step icons:** each step uses the logo matching its `label`. Override it
  with `icon: "BigQuery"`, or use a plain symbol with `glyph: arrow` (also: clock,
  ai, chat, doc, flow, database, cloud).

The build stops with a clear message if `icons:` points at a file that doesn't exist.

### Changed your name or title?

Regenerate the LinkedIn preview image:

```bash
.venv/bin/pip install pillow && .venv/bin/python scripts/make_og_image.py
```

### Publish your changes

```bash
git add -A && git commit -m "Update portfolio" && git push
```

The site updates about a minute later. Progress is in the repo's **Actions** tab.
If a link is broken, the build fails and the live site is left unchanged.

---

## One-time deployment (free)

> Publish from your personal GitHub account (`SkGouseMastanVali`). If `gh` holds more
> than one account, check which is active with `gh auth status` before pushing.

1. **Create the repository.** Signed in to github.com as `SkGouseMastanVali`, create a
   new **public** repository named exactly **`SkGouseMastanVali.github.io`**.
   Don't add a README (this folder already has one).
2. **Turn on Pages from Actions.** In the new repo: **Settings → Pages → Build and
   deployment → Source: GitHub Actions**. "Enforce HTTPS" is on by default.
3. **Push this folder:**

   ```bash
   cd ~/git_repos/portfolio
   git init -b main
   git add -A
   git commit -m "Initial portfolio"
   git remote add origin https://github.com/SkGouseMastanVali/SkGouseMastanVali.github.io.git
   git push -u origin main
   ```

   When asked to sign in, use your personal account. (A personal access token with
   `repo` and `workflow` scopes works as the password.)
4. **Watch the Actions tab.** When "Build and deploy to GitHub Pages" goes green, the
   site is live at https://skgousemastanvali.github.io/.
5. **Add the URL** to your LinkedIn (Contact info → Website, and Featured), your
   GitHub profile's website field, and your resume header.

To check the LinkedIn preview, paste the URL into
https://www.linkedin.com/post-inspector/.

---

## What's built in

- **SEO:** title/description/keywords, canonical URL, `robots.txt`, `sitemap.xml`,
  and schema.org `Person` structured data.
- **Sharing:** Open Graph and Twitter card tags with a 1200×630 preview image.
- **Accessibility:** skip link, semantic landmarks, one `h1`, keyboard-operable
  menu (Esc closes it), visible focus rings, `aria-current` nav highlight, labelled
  diagrams, text contrast ≥ 7:1, animations off under `prefers-reduced-motion`.
- **Performance:** one HTML file, one small CSS file, one small JS file, no web
  fonts or frameworks to download, inline SVG icons.
- **Link safety:** `python build.py --check` verifies every internal link, anchor and
  file. `--check-external` also requests every external URL.
