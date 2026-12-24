# littlewaygroup.ca

The website of Little Way Group Inc.: the company page, a privacy policy and
terms of use for every app, a support page, and `app-ads.txt` for AdMob.

It is a plain static site served by GitHub Pages. The pages are generated
from two files:

- `site.json`: company name, address, contact email, domain, AdMob publisher ID
- `apps.json`: one entry per app (name, description, what services it uses)

## Add or change an app

1. Copy an entry in `apps.json` and edit it. `slug` becomes the web address:
   `littlewaygroup.ca/privacy/<slug>/` and `littlewaygroup.ca/terms/<slug>/`.
   Set `ads`, `analytics`, `crash_reports`, `purchases` and `reminders` to
   match what the app really does. The privacy policy is written from them.
2. Run `python3 tools/build.py`.
3. Commit and push. GitHub Pages updates the site within a minute or two.

When an app goes live, put its store link in `play_url` / `app_store_url`.
If you change what an app collects, also change its `effective` date.

## One-time setup

1. **GitHub Pages:** in this repository, Settings → Pages → Build and
   deployment → Source: *Deploy from a branch*, Branch: `main`, folder `/ (root)`.
   Custom domain: `littlewaygroup.ca` (already in the `CNAME` file).
2. **Domain (DNS)**, at the company where littlewaygroup.ca is registered:
   - four `A` records for `@`: `185.199.108.153`, `185.199.109.153`,
     `185.199.110.153`, `185.199.111.153`
   - a `CNAME` record for `www` pointing to `bibleandchristianheroes-pixel.github.io`
   - remove any other `A` or `AAAA` records for `@` (for example a parked page)
3. Back in Settings → Pages, tick **Enforce HTTPS** once it becomes available
   (it can take up to a day after the DNS change).
4. In each store listing, set the website to `https://littlewaygroup.ca` so
   AdMob finds `https://littlewaygroup.ca/app-ads.txt`.

Leave the MX (email) records alone: email for ave@littlewaygroup.ca is set up
separately and keeps working.
