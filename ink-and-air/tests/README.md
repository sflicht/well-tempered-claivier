# Browser integration checks

Use Python 3.8+ and a current desktop browser with Web Audio. No server, packages or browser driver are required. From the edition’s root, prepare a test copy of the assembled Live player.

```sh
python3 tests/prepare.py
```

Open `tests/live.generated.html` in the browser and click **Run checks**. It plays short bursts of music. Keep the tab visible and the controls untouched. The banner shows the count or first failure. The console lists the checks. Reload to repeat.

For Studio playback, keep `index.html` alongside its `air`, `ink` and `garden` recording folders. Run `python3 tests/prepare.py --album` and open `tests/album.generated.html`. This run also requires MP3 decoding.

Preparation leaves the original pages intact and gives test bookmarks a separate storage key. Remove the generated HTML files after testing. Prepare fresh copies after rebuilding the player.

The checks dispatch DOM events, inspect playback clocks, sample the live audio graph and compare canvas thumbnails. They cover seeking, loops, mix and bookmark recall, edition changes, note selection, motif search, highlights, all eleven experiments, Garden routes and choir combinations in Five Windows. They cannot assess musical balance, hardware output, physical touch input or visual quality.
