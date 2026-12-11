# Zhuoxu Qi’s academic website

Source for [Zhuoxu Qi’s academic website](https://qi-zhuoxu.github.io/). Python 3 generates the public HTML from JSON. GitHub Pages publishes the root of `master` directly using `.nojekyll`.

## Build and preview

Run from the repository root.

```bash
python3 build.py
python3 -m http.server 8000 --bind 127.0.0.1
```

Open [the local preview](http://127.0.0.1:8000/). The static site uses root-relative paths. Stop the server with Ctrl+C when finished.

## Maintain the content

| File | Content |
| --- | --- |
| `content/profile.json` | Current name, position, affiliation, email, `appointment_start` (`YYYY-MM`), home introduction, education, academic service, and CV experience. `featured` lists the papers shown on the home page. `practice` contains the underlying entries and a `selected` flag for public display. |
| `content/publications.json` | Papers, conference papers and patents. Retain original author and inventor order, titles, bibliographic metadata, approved links and existing `slug` values. |
| `content/research.json` | Research themes. A publication’s `theme` field connects it to the matching theme `id`. |
| `content/honors.json` | English award and project fields with original source labels where applicable. Preserve the distinction between individual awards and team recognition. |
| `build.py`, `assets/site.css`, `assets/site.js` | HTML generation, layout and print styles, mobile navigation, and publication filters. |

For a new publication, follow an existing entry in `lead_articles`, `coauthored_articles`, or `conference_papers`. Set a unique `slug` and `/publication/slug/` path. Chinese papers retain their original bibliographic text, with `language`, `venue_original`, and `pubnote_original` where applicable. Write editorial summaries in English.

Use `patents` for granted invention patents. Keep the original patent title, inventors, and holders in the source fields, and supply approved English titles or standard romanisation in `title_en`, `inventors_en`, and `patent_holders_en`. Check the patent number, grant publication number and grant date. `summary_en` is used when the source summary is in Chinese.

The six navigation pages and established URLs are part of the site’s public structure. The home page contains the introduction, About me, Research interests, and Selected publications. Keep the site in English apart from the original bibliographic text of Chinese papers. Use the existing typography and palette, with a simple text-first layout. Omit news, numerical outcome banners, journal-metric badges, and unrequested visual or navigation changes. Use the latest confirmed profile information and publish only authorised material.

## Publish

After editing the source, rebuild the site, review the generated HTML and links, and preview desktop and mobile layouts. Check publication filters and CV printing when relevant. Commit the source and generated files together and push to `master`. Verify that the successful Pages deployment matches the commit and that the expected pages load at the public address.
