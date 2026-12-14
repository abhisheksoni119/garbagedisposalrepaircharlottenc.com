# garbagedisposalrepaircharlottenc

Static referral site for garbage disposal repair in Charlotte, NC.
**Live:** https://abhisheksoni119.github.io/garbagedisposalrepaircharlottenc.com/

No domain is registered. The name is the keyword with the spaces removed, and the
site is served from the free GitHub Pages subdomain — see `claude/HOST-MAP.md`.

## Layout

    docs/   the built site   <- GitHub Pages serves this (Settings > Pages > main, /docs)
    src/    the generator

`.nojekyll` sits in `docs/` so GitHub Pages serves the files as-is instead of
running Jekyll over them.

## Rebuilding

    cd src
    TARGET=free FREE_HOST="abhisheksoni119.github.io/garbagedisposalrepaircharlottenc.com" \
      OUTDIR=../docs python3 build.py
    python3 check_compliance.py      # banned words, forms, links, schema, headings
    python3 check_quality.py         # duplication bands, Jaccard, interlinking
    python3 check_ui.py              # needs: python3 -m http.server 8777 --directory ../docs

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
