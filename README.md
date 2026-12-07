# Turri Productions — Brand Assets

The page clients use to preview and download Turri logos. It rebuilds and
publishes itself (GitHub Pages) every time something changes here.

## Adding a new logo

**Quick way:** upload the file(s) into `files/` (Add file → Upload files).
It shows up in the **New** section within about a minute, with a preview,
size and download buttons generated for you. Give a PNG and its source files
the same name (e.g. `Turri-Productions_Logo_Holiday.png` + `.ai`) and
they'll share one card.

**Polished way:** also add an entry to `assets.json` to give it a proper
title, description and section:

```json
{
  "group": "wordmark",
  "title": "TURRI Wordmark — Holiday",
  "description": "Seasonal version for December social posts.",
  "files": [
    { "name": "Turri-Productions_Logo_Holiday.png" },
    { "name": "Turri-Productions_Logo_Holiday.ai" }
  ]
}
```

Sections: `stacked`, `arched`, `lockup`, `wordmark`, `new`, `archive`.
Optional extras: `"stage"` (`fill`, `check` for transparent dark artwork,
`dark` for white artwork), `"background"`, `"dims"`, and `"preview"` (an
image in `previews/`, needed only for AI/EPS/PSD files that have no PNG).

## Removing a logo
Delete it from `files/` and remove its entry from `assets.json`.
If the two disagree, the build stops and lists the missing file
(Actions tab), and the live page stays as it was.

## Embedding on turriproductions.com (Wix)
Embed Code → Embed HTML → Code:

```html
<iframe src="https://YOUR-USERNAME.github.io/turri-brand-assets/"
        style="width:100%;height:2400px;border:0;"
        title="Turri Productions Brand Assets"></iframe>
```
