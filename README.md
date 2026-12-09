# armanghavami.github.io

Personal research page of Arman Ghavami: papers, data and code.

## Adding a paper

1. Put the PDF in `papers/` and a figure in `img/`.
2. Put the abstract (HTML) in `content/<slug>.abstract.html`.
3. Add an entry to `content/site.json` (copy an existing one).
4. Run `python3 tools/build.py`. It rewrites `index.html`, the paper page and `sitemap.xml`.
5. Commit and push. Google reads the sitemap again on its own; Request indexing in Search Console speeds it up.

Never delete `google9bc735908ddbcdb5.html` (Search Console verification).
