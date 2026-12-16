# herdr ambience

**Pixel-art backdrops and theme presets for [herdr](https://herdr.dev).** Your
agents keep working; the city behind them keeps glowing.

![Claude, Codex, Gemini and a shell in a herdr grid over the synthwave backdrop](docs/hero.gif)

<sub>Real herdr sessions (Claude Code, Codex, Gemini CLI and a shell), captured
from a terminal and rendered frame by frame. Backdrop: `synthwave`, with
`backdrop_detail = "high"`.</sub>

## What you get

- **Backdrops**: four animated scenes ship with the plugin. Pick one and herdr
  paints it behind every empty cell. Text keeps a clean background, so it stays
  readable.
- **Theme presets**: colours that match the art. Applying one sets herdr's
  `[theme]` and, inside Termux, the terminal palette too.
- **A browser with previews**: a herdr popup (`prefix+shift+b`) for themes,
  bundled scenes, the backdrops you have installed, and animated pixel art from
  moewalls.com and wallpaperaccess.com. Thumbnails render right in the
  terminal, and only what you pick is downloaded.

## Bundled scenes

| `warped-city` | `neon-skyline` | `night-skyline` |
| :-: | :-: | :-: |
| ![warped-city](docs/warped-city.gif) | ![neon-skyline](docs/neon-skyline.gif) | ![night-skyline](docs/night-skyline.gif) |

`synthwave` (the hero above) is original and rendered by
`tools/render_synthwave.py`. The other three are built from public-domain
(CC0) art on OpenGameArt; see [`backdrops/CREDITS.txt`](backdrops/CREDITS.txt).

## Made on a phone

<img src="docs/phone.gif" width="300" align="right" alt="Claude above Codex on a phone-sized herdr with the warped-city backdrop">

This plugin was built, and the GIFs here were recorded, in Termux on an Android
phone. herdr-termux runs there natively, so a phone is a full agent workstation:
Claude on top, Codex below, a skyline behind them.

On a narrow screen the image fills the whole terminal and crops the sides.
Tall art crops least.

<br clear="right">

## Requirements

- A herdr build with backdrop support (`[theme] backdrop`). Today that is
  [herdr-termux](https://github.com/ycinhdj/herdr-termux) termux-v0.9.5-3 or
  newer (v0.9.5-2 has backdrops without the steady cursor), on either channel:
  `herdr update`.
- Python 3.11+ and ffmpeg (`pkg install python ffmpeg` in Termux).

## Install

```sh
git clone https://github.com/ycinhdj/herdr-ambience
herdr plugin link ./herdr-ambience
```

Bind the popup in `~/.config/herdr/config.toml`:

```toml
[[keys.command]]
key = "prefix+shift+b"
type = "plugin_action"
command = "ycinhdj.ambience.browse"
description = "themes and backdrops"
```

## Use

In the popup, use the arrows or a tap to move, then Enter or a second tap to
choose. Esc goes back and q quits. Choosing applies the change right away; herdr reloads
its config live.

The script is also a CLI. Run `python3 herdr-ambience --help`, or put a small
wrapper on your `PATH` like the examples below assume:

```sh
herdr-ambience themes             # theme presets
herdr-ambience theme synthwave    # apply one
herdr-ambience bundled            # bundled scenes
herdr-ambience use warped-city    # make one the backdrop
herdr-ambience walls city         # browse a wallpaperaccess category
herdr-ambience list               # what is installed
```

## Tuning

These keys live under herdr's `[theme]`:

```toml
[theme]
backdrop = "synthwave"     # a name from <config dir>/backdrops/, or "off"
backdrop_opacity = 100     # 0-100; even 100 stays muted for readability
backdrop_fps = 10          # animation cap; 0 = still frame
backdrop_detail = "high"   # 2x2 pixels per cell instead of 1x2
```

- **Termux**: Termux has no synchronized output and redraws partway through
  each animation frame, which would make the native cursor flicker. From
  herdr-termux termux-v0.9.5-3, herdr draws the cursor itself while an animated
  backdrop plays, so it stays steady at any `backdrop_fps`; the cost is a block
  cursor that doesn't blink. On older builds, set `host_cursor = "drawn"` under
  herdr's `[ui]` for the same effect.
- **Panels**: set `panel_bg = "reset"` under `[theme.custom]` and the backdrop
  shows behind panels too. The `synthwave` preset already does this.
- **Cost**: a still image costs nothing after the first frame. An animation
  repaints the empty cells at most `backdrop_fps` times a second, and pauses
  while you type or scroll.

## Art from the web

The online browser downloads art that belongs to its artists. Keep it for
personal use, and don't redistribute it. Only the bundled scenes ship with this
repo.

## License

MIT; see [LICENSE](LICENSE). The bundled OpenGameArt scenes are CC0, credited
in [`backdrops/CREDITS.txt`](backdrops/CREDITS.txt).
