[← Fathoms High](README.md)　·　[Screening notes](journal/Screening/README.md)　·　[Rebuilding the film](PRODUCTION.md)

# Production log

The [illustrated diary](README.md#a-question-for-the-night-shift) tells the story of the shoot. This log records the editions of the film, the books and the projection equipment. Times are UTC.

## 20 December 2026 · 4K screening

* Switched the YouTube links and embedded player to the [4K upload](https://www.youtube.com/watch?v=jH0lYIGHf3w).

## 14 December 2026 · Screening edition

### The illustrated book online

DataRelic commissioned the film as a private experiment and approved this public edition after the screening.

* The [cover](https://fathoms-high.datarelic.dev/) opens the whole book. Play the film there, visit the [listening notebook](https://fathoms-high.datarelic.dev/listening-notebook/) or sit at the [orchestral desk](https://fathoms-high.datarelic.dev/from-the-pit/).
* Linked the interactive pages, scores and recordings directly from the production diary. The same pages remain playable offline in the extracted collection.
* Checked all 35 destinations linked from the collection, including the first, middle and final passages of the film, trailer, companion short and album. The player checks now follow the film frame independently of other frames supplied by the website host.

### A portable collection

* The downloaded book plays the film from disk and links to its own copies of the studies, scores and captions.
* The web builder accepts a site address at build time. The same project files can be served from any compatible static host.
* Repacked all three Blender studies with relative light map paths. Reopened the files in Blender and compared each stereo mix with its original.

### 11:37 · Three Notes

* Cut a 24-second invitation from four passages of the picture. Reorchestrated the joins and wrote a cadence under the new title, with a glockenspiel note on the star above the *i*.
* Added the preview, its ten English sound captions, the 1280 × 720 YouTube artwork and their [production notes](journal/Screening/README.md). Recorded the files in the [SHA-256 inventory](journal/Record.csv).
* A second build reproduced the MP4, 24-bit WAV, captions and thumbnail byte for byte. The seven-part journal played all 22 recordings with networking disabled.
* Kept a separate stereo master and the launch drafts on the production workstation. The [preview](source/tools/three_notes.py) and [thumbnail](source/tools/thumbnail.py) can be regenerated from the original exposures.

### 11:23 · The film on YouTube

* Connected the original upload supplied by DataRelic to the cover of the journal, the programme and the dedicated watch page. The embedded player opens on a gesture. A direct YouTube link and a captioned MP4 option sit beside it.
* Reworked the film page for narrow screens and added three stops after the film. Meet Pip at the first fitting, compare the discarded tunes and follow the piano score.
* Checked a signed-out screening and the switch back to the original print. Added tests for a missing embed, keyboard access, mobile sizing, return focus, seeking and the closed afterword.

### 11:00 · The web edition

* Gave the book, films and listening rooms their own web addresses. The [web notes](source/web/README.md) record the build and test commands.
* Brought twelve pages online. The book opens with lightweight images and keeps the originals for close inspection. Corrected a WebP length error on encoders writing to a pipe and added a check for every image.
* Split the eleven-part orchestral desk into fifteen passages using the original FLAC streams. Tested the entire 10,208,000-frame stereo performance against the album. No missing audio blocks. The difference signal was 76.26 dB below the reference.
* Kept the offline books independent of the network. Both editions use the same local picture for frame-accurate camera loops and orchestral playback.

### 10:14 · First screening

* Completed the 5,104-frame cut at 24 fps with original music and stereo sound. The [production report](PRODUCTION.md#the-issued-prints) compares the two viewing copies and the local archival masters.
* Bound the diary, nine dailies, music studies, three portable Blender scenes and the afterword into the project. Preserved the four films, sound captions, scores, camera book and interactive instruments in [cinema](cinema).
* Named the project **Fathoms High** and assembled the [film collection](cinema) for the first screening.

## 13 December 2026 · The night shift

DataRelic gave Astra [the brief](journal/The%20brief.md). The first camera tests and the three competing melodies are preserved [on the workbench](journal/README.md).
