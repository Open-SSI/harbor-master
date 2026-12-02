# Archived presentations

## Chinese Harbor materials demo, 2026-12-02

`harbor-materials-demo-zh-20261202/` preserves the first Chinese edition before the English/JHU revision. It contains source, components, presenter notes, the static build, the web archive, planning/evidence documents and browser validation. The archive excludes installed dependencies and bulk QA screenshots.

`ARCHIVE_MANIFEST.json` records the original SHA256 of every archived file. Treat the snapshot as immutable. The active English edition is `../harbor-materials-demo/`.

To view the archived Chinese static deck:

```bash
python3 -m http.server 3059 --bind 127.0.0.1 --directory slides/archive/harbor-materials-demo-zh-20261202/dist
```

Open http://127.0.0.1:3059/#/1. No new scientific results are created by viewing this archive.
