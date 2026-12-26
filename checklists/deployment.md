# Deployment checklist

## Before the first deploy

- [ ] One Cloudflare Pages project per site
- [ ] Build command set, for example `python3 build.py harbor-city`
- [ ] Build output directory set, for example `sites/harbor-city/dist`
- [ ] Secrets (API keys, tokens) stored as Pages environment variables, never in the repository
- [ ] `.gitignore` excludes `dist/`, `node_modules/`, `.wrangler/`, and `.env` files

## Preview

- [ ] Build locally: `python3 build.py`
- [ ] Open the output locally and click through navigation and internal links
- [ ] Deploy to a preview branch and review it on the preview URL
- [ ] Check `sitemap.xml` and `robots.txt` on the preview

## Production

- [ ] Deploy to the production branch
- [ ] Custom domain resolves and serves https
- [ ] Spot-check the home page, a content page, and the 404 page
- [ ] Confirm forms (Pages Functions) work on production
- [ ] Confirm analytics, if used, records a visit

## After changes to shared files

- [ ] Rebuild and redeploy **every** site, since `shared/` affects all of them
- [ ] Spot-check at least one page on each site
