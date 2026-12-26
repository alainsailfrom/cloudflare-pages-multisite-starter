# Cloudflare Pages multi-site starter

A small, generic starter for running **several related static websites from one repository** and deploying each one to its own [Cloudflare Pages](https://developers.cloudflare.com/pages/) project.

The example is a fictional network of city guide sites ("Example City Guides": Harbor City, Lake City, and Hill City). Replace the example content with your own.

## Why one repository for several sites

- Shared layout, styles, and SEO rules live in one place (`shared/`).
- Each site keeps its own content and settings (`sites/<site>/`).
- A fix to the header, footer, or metadata is made once and rebuilt into every site.

## Repository layout

```
.
├── build.py                 # Builds one site or all sites (Python 3, standard library only)
├── shared/
│   ├── templates/           # Page layout shared by every site
│   └── static/              # Styles shared by every site
├── sites/
│   ├── harbor-city/
│   │   ├── site.json        # Site name, URL, description, navigation
│   │   └── pages/           # Markdown-lite content files for this site
│   ├── lake-city/
│   └── hill-city/
├── functions/
│   └── api/contact.js       # Example Pages Function (form endpoint)
├── checklists/
│   ├── seo.md
│   ├── sitemap.md
│   └── deployment.md
└── .github/workflows/build.yml
```

## Build

Requires Python 3.9 or newer. No packages to install.

```bash
python3 build.py            # build every site
python3 build.py harbor-city  # build one site
```

Each site is written to `sites/<site>/dist/`. Preview one locally:

```bash
cd sites/harbor-city/dist && python3 -m http.server 8787
```

## Content format

Each page is a text file in `sites/<site>/pages/`. The first lines are simple `key: value` metadata, followed by a blank line and the body:

```
title: Things to do in Harbor City
description: A short summary used for search results and link previews.
slug: things-to-do

# Things to do in Harbor City

Paragraph text. Lines starting with "## " become section headings.
```

The file named `index.txt` becomes the site's home page.

## Deploy to Cloudflare Pages

Create one Pages project per site. With [Wrangler](https://developers.cloudflare.com/workers/wrangler/):

```bash
python3 build.py harbor-city
npx wrangler pages deploy sites/harbor-city/dist --project-name harbor-city
```

Or connect the repository in the Cloudflare dashboard and set, for each project:

| Setting | Example value (Harbor City) |
| --- | --- |
| Build command | `python3 build.py harbor-city` |
| Build output directory | `sites/harbor-city/dist` |
| Root directory | `/` |

If you use the example contact function, copy `functions/` next to the deployed output or keep it at the project root, and set any secrets as Pages environment variables. Never commit secrets.

See [checklists/deployment.md](checklists/deployment.md) before going live.

## Checklists

- [SEO checklist](checklists/seo.md)
- [Sitemap checklist](checklists/sitemap.md)
- [Deployment checklist](checklists/deployment.md)

## License

[MIT](LICENSE)
