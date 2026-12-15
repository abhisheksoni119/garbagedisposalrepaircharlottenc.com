# garbagedisposalrepaircharlottenc

Static referral site for garbage disposal repair in Charlotte, NC.
**Live:** https://garbagedisposalrepaircharlottenc.pages.dev/

No domain is registered. The name is the keyword with the spaces removed, and the
site is served from the free GitHub Pages subdomain — see `claude/HOST-MAP.md`.

## Layout

    dist/   the built site   <- Cloudflare Pages build output directory
    src/    the generator

Cloudflare Pages, Git-connected to this repo on `main`. Pushing to `main`
redeploys automatically; rollback is one click in the Deployments tab.

## Rebuilding

    cd src
    TARGET=free FREE_HOST="garbagedisposalrepaircharlottenc.pages.dev" \
      OUTDIR=../dist python3 build.py
    python3 check_compliance.py      # banned words, forms, links, schema, headings
    python3 check_quality.py         # duplication bands, Jaccard, interlinking
    python3 check_ui.py              # needs: python3 -m http.server 8777 --directory ../dist

### The TARGET switch

| TARGET | canonical / sitemap / schema | robots |
|---|---|---|
| `free` (default) | the free subdomain | indexable, full crawler allowlist |
| `staging` | the free subdomain | `noindex` + `Disallow: /` |
| `prod` | `DOMAIN` from `site_conf.py` | indexable |

Only `src/site_conf.py` may contain a hostname. Nothing else in the build does.

## Outstanding

- **Phone is a placeholder:** `(704) 555-0100`, the reserved non-connecting range.
  Lead Smart review explicitly allows a placeholder. When the number is allocated
  there is a 3-day clock: change `PHONE_DISPLAY` and `PHONE_HREF` in
  `src/site_conf.py`, set `PHONE_IS_PLACEHOLDER = False`, rebuild, push.
  **Never sed the built output** — that is what silently reinstated a placeholder
  across 48 pages on an earlier site.
- Published email `hello@…` is not routed; `EMAIL_LIVE = False` keeps it off the
  rendered pages until it works.
