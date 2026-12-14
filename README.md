# herdr ambience

A [herdr](https://herdr.dev) plugin for the look of your workspace: theme
presets and pixel-art backdrops. It needs a herdr build with backdrop support
(`[theme] backdrop`), such as herdr-termux.

herdr only plays the GIF/PNG files in `<config dir>/backdrops/`; everything
else lives here:

- **themes/**: colour presets. Applying one writes `[theme] name` and
  `[theme.custom]` and, inside Termux, `~/.termux/colors.properties`.
- **backdrops/**: bundled scenes (see `backdrops/CREDITS.txt`).
- **online**: browse moewalls.com (animated, converted to GIF) and
  wallpaperaccess.com (stills by pixel-art category) with previews; only what
  you choose is downloaded. That art belongs to its artists: personal use only.

## Install

    herdr plugin link /path/to/herdr-ambience

Bind the popup in `config.toml`:

    [[keys.command]]
    key = "prefix+shift+b"
    type = "plugin_action"
    command = "ycinhdj.ambience.browse"
    description = "themes and backdrops"

In the popup: arrows or tap to move, Enter or a second tap to choose, Esc
goes back, q quits. The script is also a CLI: `python3 herdr-ambience --help`.

Needs python3 (3.11+) and ffmpeg.

Tuning lives in herdr's `[theme]`: `backdrop_detail = "high"` draws 2x2
pixels per cell for sharper scenes, and a lower `backdrop_fps` (such as 4)
keeps the cursor steadier on terminals that redraw slowly, like Termux.

## Tools

- `tools/render_synthwave.py` renders `backdrops/synthwave.gif`.
- `tools/make_backdrops.py` rebuilds the OpenGameArt scenes from their assets.
