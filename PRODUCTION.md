[← Fathoms High](README.md)　·　[The workbench](journal/README.md)　·　[Reference shelf](journal/Reference%20shelf.md)

# Behind the gallery

*Production notes for the December 2026 cut. Some of the file and scene names reveal the ending.*

## What travels with the film

The [programme](https://fathoms-high.datarelic.dev/screening-room/) has a web edition and a self-contained local edition. To use the local one, extract the repository and open **Whistler’s Reach.html** inside **cinema**. A recent desktop browser with H.264, AAC, Web Audio and FLAC support can play everything straight from disk. I tested the local files in Chromium with the network disabled. To move the screening to another machine, copy **all of `cinema`**.

| Place | Contents |
|:--|:--|
| [Fathoms High.html](https://fathoms-high.datarelic.dev/) | The offline production book. Keep it at the top of the extracted folder beside the original Markdown and media. |
| [cinema](cinema) | The four films, captions, playbill, music, camera book and interactive listening rooms. [SHA256SUMS](cinema/SHA256SUMS) covers every file in this edition except itself. |
| [journal](journal) | The brief, early renders, original tapes, nine dailies, listening notebook, samples from the books, three portable Blender shots, the afterword and the 24-second invitation. |
| [source](source) | The work used to write the scores, build and animate the sets, expose and finish the picture, mix the sound and bind the books. |
| [audio](audio) | The feature [performance](audio/performance.csv), [synchronisation cues](audio/cues.json), [MIDI](audio/Fathoms%20High.mid), both films’ sound cue sheets, mix levels and the written piano part. |
| [assets](assets) | Original studio lighting, project icon and the exact orchestral library inventory. |

Rebuilding the film produces several large directories. The following working files are kept outside Git.

| Local directory | What to keep |
|:--|:--|
| `screening` | First-generation viewing copy, books and music. The feature in `cinema` is a second encode from the same 16-bit pictures with the same AAC stream. |
| `masters` | The two complete cuts as intraframe FFV1, full-range RGB at 16 bits per channel, with 24-bit stereo PCM in Matroska. These preserve the colour prints and the mix. |
| `scenes` | 59 individual Blender scenes, two native Video Sequencer edits and a workroom edition of the camera book. Each individual set carries its own light maps and animation. |
| `work/picture` | The original camera passes in `plates`, finished 16-bit PNGs in `frames` and exposure records in `prints`. The edits reference the PNGs. |
| `audio` | Floating-point session stems, 24-bit stereo recordings, sampled 3D sound paths and effects tracks. The edits reference the WAV files. |
| `assets/music` and `assets/wheels` | The verified source recordings and an offline copy of the pinned Windows Python packages. |

## Watching on the web

In the web edition, the film page, book cover and screening room open the [YouTube edition](https://www.youtube.com/watch?v=jH0lYIGHf3w) on request. **Play MP4** uses the [repository print](https://fathoms-high.datarelic.dev/watch/) with 69 English sound captions. The camera book and the orchestra read their local media directly so they can seek to exact exposures. The [web build and checks](source/web) explain how to reproduce the twelve pages.

For the short invitation, keep the original feature and *Pavilion* frames, the orchestral recordings and the feature effects mix. Run `python source/tools/three_notes.py` in the production environment to write the cut, stereo WAV and WebVTT to `masters/Launch`. Run `python source/tools/thumbnail.py` with the original cover plate to print the 1280 × 720 artwork. The selected files in `journal/Screening` are recorded in [the inventory](journal/Record.csv).

## Take one shot apart

Open [Copycat](journal/Blender/Copycat.blend), [The works](journal/Blender/The%20works.blend) or [Dot](journal/Blender/Dot.blend) in Blender 5.2 LTS. These three animated sets include the audible tracks for their own frame ranges. Press **Space** for playback and **Numpad 0** for the camera. Use the Sequencer to isolate individual sounds. The files play without enabling Python scripts.

The camera looks out over a transparent stage. The atmosphere and final colour belong to a second pass. A render from Blender alone shows the lit set. [Five pages](https://fathoms-high.datarelic.dev/five-pages/) illustrates the separation. For the film version use the pipeline below.

## Three clocks

The unit shared by picture and sound is an exposure. The first frame is inclusive and the end is exclusive. **24 exposures equal one second. One exposure equals 2,000 stereo sample frames at 48 kHz.** The players can enter between exposures. The tracks in the recording session keep those fractional positions.

| Roll | Blender takes | Global exposures | Running time |
|:--|:--|:--|--:|
| Fathoms High | 01–51 | 0–5103 | 212⅔ s |
| Wingbeat | 90 | 6000–6143 | 6 s |
| Special Delivery | 91–95 | 6200–6913 | 29¾ s |
| Playbill and cover studies | 96 | 7000–7004 | 5 stills |
| Bless You! | 97 | 7100–7196 | 97 positions at one instant |
| Pavilion | Sky only | 4302–4517 on its own roll | 9 s |

The [conductor’s track](source/tide.py) gives each 6/8 bar a length in frames. [The cut](source/editorial.py) takes its shot boundaries from that track. [Special Delivery](source/delivery.py) has a separate clock. Its sound file begins at global frame 6200. [Wingbeat](source/sound/wingbeat.py) has a four-bar score. [Pavilion](source/tools/pavilion.py) borrows four bars of the main clock and has its own camera and arrangement.

## Rebuild on Windows

Use a fresh copy to reconstruct the original cut. The tested toolchain is Windows 11, Blender 5.2 LTS, CPython 3.13.5 x64 and FFmpeg / FFprobe 8.1.1. Cycles uses available OptiX devices. Set `FATHOMS_GPU` to part of a device name to limit which GPUs it uses. [The volume renderer](source/post/air.py) uses an OpenGL 4.3 compute context. FFmpeg needs libx264 and the optional quality comparison uses libvmaf. The printed piano part uses Times New Roman and its italic face from Windows.

Allow about **90 GiB of free space** for a new full-size build including room for the archive check. I kept the prints, source passes, sound sessions and lossless copies separately. Check the GPU, memory and disk before each long run. A full shoot takes hours.

### 1. Set up the studio

Run these PowerShell commands from the project root. This shell keeps the two Python installations separate. The Blender scripts run inside Blender.

```powershell
$env:FATHOMS_BLENDER = Join-Path $env:ProgramFiles 'Blender Foundation\Blender 5.2\blender.exe'
$blender = $env:FATHOMS_BLENDER
uv venv --python 3.13.5 .venv
$py = (Resolve-Path '.venv\Scripts\python.exe').Path
uv pip install --python $py --require-hashes -r requirements.lock
& $py -m playwright install chromium
& $py source/tools/library.py
```

Set `FATHOMS_BLENDER` to your executable if you installed Blender elsewhere. For a custom colour configuration set `FATHOMS_OCIO` to its `config.ocio` file. The [lock file](requirements.lock) fixes the Windows wheels. Playwright is used for checks. The [library tool](source/tools/library.py) verifies the Git blob digest for each recording and retrieves missing or altered entries from the pinned public sources. The bank is about 2.12 GB. [The players](journal/Reference%20shelf.md#the-players) gives the two CC0 credits and revisions. After setup all production steps run locally.

### 2. Establish the musical timing

```powershell
& $py source/score/record.py
& $py source/score/dispatch.py
& $py source/sound/wingbeat.py
& $py source/tools/pavilion.py
```

The [orchestral session](source/score/record.py) records ten dry stereo groups plus the lantern room. It also writes 3,072 performed entries, the MIDI arrangement and 953 cues for the animators. The MIDI is a portable arrangement. The [acoustic sampler](source/score/orchestra.py), [character voices](source/score/calls.py), articulations, pitch bends and room determine the finished timbres. For a picture-only experiment, the committed cue sheet is ready to use. After changing notes, `record.py --cues` rewrites timing data without recording the orchestra.

The first four audio sketches are historical takes. [The notebook](source/tools/notebook.py) binds the preserved 24-bit tapes. Playing [the first three readings](source/score/sketches.py) and [the first duet](source/score/duet.py) through the finished instruments puts new performances in `work/readings`.

### 3. Build the set and photograph it

For one proof without changing a saved shot, use the following. The full production script and volume renderer are used for this test.

```powershell
nvidia-smi
Get-PSDrive C
& $py source/studio.py 13 --scratch --output proofing --frames 1027 --size 616 --samples 24
```

The result is `work/proofing/frames/001027.png`. For the original viewing format, use the production budgets in [editorial.py](source/editorial.py).

```powershell
& $py source/studio.py '1-51,90-97' --build --output picture
```

**`--build` replaces the named Blender files.** `--scenes-only` also rebuilds them, skipping all exposures. Omit both options to work from the saved, editable shots. Store experiments in another batch name.

Creating an empty file called `work/HOLD` stops the shot runner at an exposure boundary. Once ready, remove the hold and use `--resume` on the same saved shots and batch with the same settings. Resume assumes the set and its animation have not changed. If the first build stopped halfway through shot 13, for example, resume the saved shots with `& $py source/studio.py 1-13 --resume --output picture`. Then run `& $py source/studio.py '14-51,90-97' --build --output picture` to make the remaining scenes.

Each [shooting script](source/film/reels) stages a native scene. The [camera](source/film/stage.py) records lens, iris, focus, pose, shutter and atmosphere. Cycles exposes multilayer OpenEXRs. The feature uses adaptive sampling with a ceiling of 364 to 516 paths per pixel depending on the lens and subject. The [printer](source/post/printing.py) matches the camera to the [moving atmosphere](source/post/tide.glsl), combines [set and light passes](source/post/finish.py) and makes the [colour print](source/post/grade.py). After changing just the look, `--grade-only --reprint` works from existing passes.

```powershell
& $py source/studio.py 13 --output alternate --strip 5
& $py source/studio.py 13 --output alternate --strip 5 --grade-only --reprint
```

Keep the same selection when reprinting a strip. With no selection the runner checks that the entire shot is present.

For a later resolution change, keep the aspect at 11:5 and use `--size` with a width of at least 88 pixels divisible by 22. Work from the saved scenes, choose a **new** batch and check a strip of frames before a full run. The same size option exists for `pavilion.py`. The books, artwork, repository edition and projection checks target the 1232 × 560 edition. Preserve that edition separately. No 4K run is part of this build.

### 4. Position the sound

```powershell
& $blender -b --factory-startup -t 12 --python-exit-code 1 -P source/tools/spot.py -- '2,6,9-19,25,27-49,91-95'
& $py source/sound/soundtrack.py
& $py source/sound/postage.py
```

[Spotting](source/tools/spot.py) reopens the actual animation and samples the listener, heads, wings, tails, fish, bells and other moving sound sources. The main film has eleven effects tracks alongside the orchestra. The two [mix](audio/foley/mix.json) [sheets](audio/Special%20Delivery/foley/mix.json) give the track gains, final trims and timing. Repeat this step after changing animation or retiming. Rebuild the music first if its clock has changed.

### 5. Make the viewing room and the editable cuts

```powershell
& $py source/tools/deliver.py all
& $py source/tools/leaves.py
& $py source/tools/notebook.py
& $py source/tools/open_sets.py
foreach ($cut in 'all','postal') {
    & $blender -b --factory-startup -t 12 --python-exit-code 1 -P source/tools/assembly.py -- $cut
    & $blender -b --factory-startup -t 12 --python-exit-code 1 -P source/tools/assembly.py -- $cut --check
    & $py source/tools/conform.py $cut
}
```

[Delivery](source/tools/deliver.py) builds the 1232 × 560 Rec.709 H.264 copies with 320 kb/s AAC stereo, captions, interactive scores, 24-bit FLAC recordings, the two editions of the camera book and the house programme. Named sections can be printed independently. The order for a complete run is `feature postal wingbeat pavilion music book programme`. `music` also builds the portable excerpt of the [listening desk](source/tools/pit.py). The following three commands refresh the camera sampler, the historic listening notebook and the three sets on the workbench.

The editor saves `scenes/00_Fathoms_High.blend` and `scenes/89_Special_Delivery.blend`. The video strips reference `work/picture/frames` with one strip per shot. The sound strips reference `audio`. Move these folders together. Rebuilding the edit replaces edits to its strips. The check reopens the edit, inspects its references, renders one frame from every shot and compares the mixdown to the stereo master.

### 6. Inspect a print

```powershell
& $blender -b --factory-startup -t 12 --python-exit-code 1 -P source/tools/register.py -- '1-51,90-97'
& $py source/tools/motion.py picture '1-51,90-95'
& $py source/tools/projection.py
& $py source/tools/exhibition.py
& $py source/tools/camera_check.py
& $py source/tools/camera_check.py --book 'screening/Camera Book.html'
& $py source/tools/camera_check.py --book 'journal/Five pages.html'
& $py source/tools/pit_check.py --listen
```

[Registration](source/tools/register.py) checks the saved camera against its exposure records, including the shutter endpoints. [Motion analysis](source/tools/motion.py) flags exposures for visual inspection. A turning lamp or a rapidly moving foreground object can produce a large change. Review the neighbouring pictures before treating a reading as a fault. [Projection](source/tools/projection.py) decodes the prints and tests the video timestamps, colour tags, resolution, sound levels and channel offsets. The remaining checks use local headless playback. The desk’s long test listens in real time and checks the stereo sum against the album.

For a short sound-on review, the following uses the actual performance time of the chosen shots. The final number in an exposure range is exclusive.

```powershell
& $py source/tools/screen.py picture 12-13 'work/greeting.mp4' --audio 'audio/Fathoms High - soundtrack.wav'
```

### 7. Bind the album and preserve the archival masters

```powershell
& $py source/tools/deliver.py masters
& $py source/tools/edition.py
& $py source/tools/diary.py
& $py source/tools/diary.py --check
& $py source/tools/reading_check.py
& $py source/tools/exhibition.py --root cinema
& $py source/tools/camera_check.py --book 'cinema/Camera Book.html'
& $py source/tools/pit_check.py --root cinema
```

The archive transfer decodes the result and compares SHA-256 digests of the complete packed RGB and PCM streams before accepting a master. The album printer budgets the feature across two video passes and transfers the original AAC without re-encoding it. Each shot begins at a random access point for the books. All other programme files transfer byte for byte. `edition.py film`, `quality` and `bind` can be run separately in that order.

The [book printer](source/tools/diary.py) reads the two README files, brief, afterword, reference shelf, shooting notes and this guide. After an editorial change run it again at the root of the project. It checks the programme and historical inventories, then takes nine contact prints from the preserved previews and binds the reading copy. Use `--check` to compare without writing. The [reader test](source/tools/reading_check.py) exercises playback, captions, comparisons, keyboard navigation and small screens from a local file.

To verify an extracted album on Windows without installing the production software, use PowerShell in the project root.

```powershell
Get-Content -LiteralPath 'cinema/SHA256SUMS' | ForEach-Object {
    $digest, $entry = $_ -split '  ', 2
    $file = Join-Path 'cinema' $entry
    if ((Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash -ne $digest) {
        throw "Changed file $entry"
    }
}
```

The original high-resolution light maps are packed into the saved shots and kept in [assets/light](assets/light) for rebuilding. Preserve them. [New dome studies](source/post/domes.py) go into `work/light`. Different GPU drivers, render builds and encoders can change pixels or file hashes. The inventory above verifies the issued files.

## What a fresh build reproduced

On the morning of 14 December I extracted the production sources into a separate directory, created an isolated Python environment and used the pinned recordings from the local cache. I rebuilt the 59 sets, the music, the moving sound sources and both mixes. I kept the original exposures on hand for comparison.

* The camera, lens, focus and shutter records for **6,064 exposures** agreed within the floating-point tolerances in [register.py](source/tools/register.py). That includes the five cover studies and the 97 angles of the sneeze.
* The five-frame strip from *Copycat* used frames 979, 997, 1016, 1034 and 1052. Across all the RGB values, the root mean square difference was 0.042 on a scale of 0 to 255. Rounded to eight bits, the largest difference was one level. This was a repeat photograph of five frames. The rest of the camera test compared scene data.
* The five stereo music recordings and the two full soundtracks matched sample for sample at 24 bits. The feature mix has 10,208,000 stereo sample frames and *Special Delivery* has 1,428,000.

For exact recovery of the finished picture, use the lossless masters. For changes to light, timing or performance, return to the individual shots.

## The issued prints

| Feature check | Local screening | Repository edition |
|:--|--:|--:|
| Frames at 24 fps | 5,104 | 5,104 |
| File size in bytes | 275,296,181 | 100,108,613 |
| Median luma PSNR against the encoder input | 47.43 dB | 43.22 dB |
| Integrated loudness | −17.31 LUFS | −17.31 LUFS |
| Estimated true peak | −1.72 dBTP | −1.72 dBTP |

Both editions use the same AAC packets. I compared both channels to the studio mix at three places in the film. The measured offset was zero samples at each place. The repository edition scored 99.05 mean VMAF over 5,104 frames against the Rec.709 encoder input. I reviewed the movement and music separately as well.

The two reopened Blender edits have one picture strip per shot. Across the 56 frames I checked, the maximum difference from the RGB prints was one level out of 65,535. Both archival transfers passed full-stream comparisons of decoded RGB and 24-bit PCM. The [programme inventory](cinema/SHA256SUMS) is for the repository edition.

[Back to the journal](README.md)　·　[Open the programme](https://fathoms-high.datarelic.dev/screening-room/)
