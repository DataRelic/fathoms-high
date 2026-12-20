[← Production notes](../../PRODUCTION.md)　·　[Production log](../../CHANGELOG.md)　·　[The screening](../../journal/Screening/README.md)

# Projecting Fathoms High on the web

The [illustrated book](https://fathoms-high.datarelic.dev/) and [screening room](https://fathoms-high.datarelic.dev/screening-room/) work directly from an extracted copy of the project. To serve the same collection on the web, build a directory of static files and serve it at the root of a site.

## How the editions fit together

[The route table](routes.py) maps twelve addresses to the files that travel with the project. The book binder translates those addresses back to local paths for the offline edition. The [web builder](build.py) reads the same files and checks the [cinema inventory](../../cinema/SHA256SUMS) and [journal records](../../journal/Record.csv) before writing a site. The source tree, working renders, deployment files and workstation masters stay outside the web root.

| Address | What opens |
|:--|:--|
| `/` | The seven-part illustrated production journal, with original prints behind the smaller WebP images |
| `/watch/` | The feature, its alternate print, caption file and three ways into the book |
| `/screening-room/` | The programme, companions, music and downloads |
| `/camera-book/` and `/five-pages/` | Every shot, or a short selection from the camera book |
| `/from-the-pit/` and `/a-visitor/` | The complete orchestral desk, or one short passage |
| `/listening-notebook/` | Three candidate melodies and the first duet |
| `/piano/`, `/wind-chest/`, `/bless-you/` and `/small-steps/` | The four playable studies |

**The feature** opens in the same [player](feature.js) on the journal, programme and watch page. The local poster loads first. Choosing Play loads the [YouTube film](https://www.youtube.com/watch?v=jH0lYIGHf3w) in a privacy-enhanced iframe and sends the site origin as the referrer. Closing or switching removes that player. **Play MP4** opens the repository print with English WebVTT. Switching restarts the film. The reader can open the afterword explicitly after watching.

**Music and timing.** [Media preparation](media.py) pulls embedded recordings into files named by content. Camera loops, the other films and the orchestra use their original sources. HTTP byte ranges support seeking. The desk requests the current passage and prepares the next one. Each group’s original FLAC bytes are decoded separately, with a sample count and format check.

## Rebuild and check

Run these commands from the project root. The builder needs Python 3.11 or later and FFmpeg with libwebp. The journal and browser checks use the production environment from [PRODUCTION.md](../../PRODUCTION.md). Give the builder an empty destination and replace `https://example.org` with the address where you will serve the site. It validates local links before finishing.

```text
python source/web/routes.py
python source/tools/diary.py --check
python source/web/build.py work/site --origin https://example.org
```

If a folio changes, run `python source/tools/diary.py` to print the book before checking it. The approved offline collection can be tested without a server.

```text
python source/tools/reading_check.py
python source/tools/exhibition.py --root cinema
python source/tools/camera_check.py --book "cinema/Camera Book.html"
python source/tools/pit_check.py --root cinema
```

Serve only the contents of `work/site`. Use HTTPS, directory indexes, HTTP range requests and the correct MIME types for MP4, FLAC, WebVTT, PDF and MIDI. If you set a content security policy, allow scripts and media from the same origin, inline styles, data images and fonts, and frames from `https://www.youtube-nocookie.com`. The generated scripts and previews in `media/` have content-based names.

Run the browser checks against the address serving the site.

```text
python source/web/check.py https://example.org
```

The test exercises all twelve pages, including the phone layout, keyboard controls, spoiler guard, caption cues, downloads and byte ranges. It returns an empty response to the embed request so it can verify the alternate player without sending test plays to YouTube. Check the actual embedded upload separately in a signed-out browser.

For a full audio comparison, add `--review` when building, serve that build with an `X-Robots-Tag: noindex` header, then run `python source/web/check.py https://example.org from-the-pit --review --listen`. The optional AudioWorklet compares every stereo sample with the album and checks every transition. It reads no microphone input and sends no recording to the site.

## Links in the collection

The Markdown links open the web edition. The book binder recognises the address in “Open the illustrated book” in the root README and turns those links back into local paths. The cover of the bound book plays the film from disk.

`python source/web/routes.py` checks the links against the edition on disk. To use a different host, run `python source/web/routes.py --origin https://example.org --write` with its real address. To use relative paths throughout the Markdown, run `python source/web/routes.py --write`. Run `python source/tools/diary.py --check` after either change.
