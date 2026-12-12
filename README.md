# Dapaah Management website

Static website for Dapaah Management, an independent talent management and creative agency.

## Layout

- `dapaah-site-src/build.py`: the site generator. All copy and data (services, talent, work, founder) live in the dictionaries at the top of the file.
- `dapaah-site-src/static/`: CSS, JS, favicon and optimised images, copied into the build as is.
- `dapaah-site-src/originals/`: full-size source photos and logo.
- `dapaah-site/`: the built site, ready to upload to any static host.

## Rebuild

Needs Python 3 only, no dependencies.

```sh
python3 dapaah-site-src/build.py
```

This wipes and regenerates `dapaah-site/`. Pass a different folder to build somewhere else: `python3 dapaah-site-src/build.py /tmp/preview`.

## Preview locally

```sh
python3 -m http.server -d dapaah-site 8000
```

Then open http://localhost:8000.

## Adding an image

Put responsive copies in `dapaah-site-src/static/assets/<folder>/` named `<name>-700.webp`, `<name>-1200.webp` and `<name>-1200.jpg`, then set `"img": "<folder>/<name>"` in `build.py` and rebuild.

## Adding a video

Needs `ffmpeg`. Run `python3 dapaah-site-src/video.py <input-file> <name> [snippet_start_seconds]`. It writes a poster, an 8 s silent snippet and a full web version (around 22 MB, under the 25 MiB Cloudflare Workers asset limit) to `dapaah-site-src/static/assets/video/`. Then add `{"src": "video/<name>", "title": "..."}` to that person's `videos` list in `build.py` and rebuild.
