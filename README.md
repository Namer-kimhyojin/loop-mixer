# Loop Mixer

Make your own song without knowing music: tap squares to build a beat, record any sound and play it as an instrument, pick from 14 instruments, and save the song as a file. Works offline.

- Website: https://namer-kimhyojin.github.io/loop-mixer/
- Microsoft Store: https://apps.microsoft.com/detail/9NJWJKKV7HK5
- Google Play: coming soon
- Privacy policy: https://namer-kimhyojin.github.io/loop-mixer/privacy/
- Licences: https://namer-kimhyojin.github.io/loop-mixer/licenses/

## Support

Questions and bug reports: open an [issue](https://github.com/namer-kimhyojin/loop-mixer/issues).

This repository holds the website only. The app itself is not open source.

## Editing the site

The pages are generated, and `tools/build.py` is the only generator for this site (the app repository no longer builds it). Edit `src/strings.json` (text for all 8 languages) or `src/site.css` (style), then run:

```
python tools/build.py
```

Demo songs live in `audio/` (from the app's `audition/<set>/demo.wav`, AAC 128k) and their waveforms in `src/tracks.json`.

The build writes `index.html` (English), `<lang>/index.html` for the other languages, `sitemap.xml`, and the share images in `img/og/` (needs Pillow). Commit the generated files too; GitHub Pages serves them as they are.

`privacy/` and `licenses/` are plain HTML files: edit them directly. When the app's third-party licences change, update `licenses/index.html` by hand.
