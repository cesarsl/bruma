# Bruma

A quiet, warm color scheme for terminals, editors and coding agents. Bruma pairs muted
syntax colors with a charcoal background at night and soft gray in daylight.

| Bruma Dark | Bruma Light |
| --- | --- |
| ![Ghostty in Bruma Dark showing a sample diff and ANSI colors](assets/screenshots/ghostty-dark.png) | ![Ghostty in Bruma Light showing the same diff and ANSI colors](assets/screenshots/ghostty-light.png) |
| ![Bruma Dark in Zed](assets/screenshots/zed-dark.png) | ![Bruma Light in Zed](assets/screenshots/zed-light.png) |

Ghostty shows sample terminal output in Adwaita Mono. Zed shows Bruma’s own renderer.

[View Bruma Dark in OpenCode](assets/screenshots/opencode-dark.png)

### Editor and shell previews

| Bruma Dark | Bruma Light |
| --- | --- |
| ![Dark Python syntax, diff and prompt](assets/preview-dark.svg) | ![Light Python syntax, diff and prompt](assets/preview-light.svg) |

These illustrations use the theme colors for Neovim, delta and Starship.
Fonts and spacing depend on your terminal.

## Install

Clone Bruma once in a location you plan to keep. The manual setup only needs Git.

```sh
git clone https://github.com/cesarsl/bruma.git
cd bruma
```

Choose the helper below or run the manual commands for your apps from the repository root. Both create
symbolic links to the theme files in this clone. Moving or deleting the
clone breaks the links. If you previously copied Bruma files, move those
copies out of the app’s themes directory before linking. Existing files
are left untouched.

To update, run `git pull --ff-only` in the clone and reload or restart your
apps. The links stay in place. If you use bat or delta, run
`bat cache --build` after pulling to refresh the cached syntax themes.
For iTerm2, reimport the updated presets.

### Optional installer

With Python 3.11 or newer, choose the apps you use. For example, preview
the links for Ghostty, Neovim and bat, then apply them with the second command.

```sh
python3 -m bruma.install --dry-run ghostty nvim bat
python3 -m bruma.install ghostty nvim bat
bat cache --build
```

Available names are `bat`, `claude`, `codex`, `ghostty`, `herdr-app`, `nvim`,
`opencode`, `pi` and `zed`. The helper links both appearances. It checks
for conflicts first and skips links already pointing to this clone.
Follow the setup links below to select the theme in each app. Skip the
manual linking commands if you used the helper.

To uninstall, switch away from Bruma in the affected apps and run the
following with your chosen app names.

```sh
python3 -m bruma.install --uninstall ghostty nvim bat
bat cache --build
```

Use `--dry-run` with either Python command to inspect the links first. Uninstall
removes only absolute links pointing directly to the matching files in
this clone, including links made by the manual commands. Run it before
moving the clone. Refresh bat’s cache whenever you add or remove its
themes. Use `batcat` in place of `bat` if that is your executable name.

### Application setup

iTerm2, delta, fzf, Starship and tmux use the manual steps below.
The helper leaves your existing settings and shell configuration untouched.

| Application | Theme files | Setup |
| --- | --- | --- |
| Codex CLI | [Dark](codex/bruma-dark.tmTheme) · [Light](codex/bruma-light.tmTheme) | [Configure Codex CLI](#codex-cli) |
| Claude Code | [Dark](claude/bruma-dark.json) · [Light](claude/bruma-light.json) | [Configure Claude Code](#claude-code) |
| Pi coding agent | [Dark](pi/bruma-dark.json) · [Light](pi/bruma-light.json) | [Configure Pi coding agent](#pi-coding-agent) |
| Ghostty | [Dark](ghostty/Bruma%20Dark) · [Light](ghostty/Bruma%20Light) | [Configure Ghostty](#ghostty) |
| Herdr desktop | [Dark](herdr-app/bruma-dark.json) · [Light](herdr-app/bruma-light.json) | [Configure Herdr](#herdr-desktop) |
| iTerm2 | [Dark](iterm/Bruma%20Dark.itermcolors) · [Light](iterm/Bruma%20Light.itermcolors) | [Import presets](#iterm2) |
| OpenCode V2 | [Both variants](opencode/bruma.json) | [Configure OpenCode](#opencode-v2) |
| Zed | [Both variants](zed/bruma.json) | [Configure Zed](#zed) |
| bat | [Dark](bat/Bruma%20Dark.tmTheme) · [Light](bat/Bruma%20Light.tmTheme) | [Configure bat](#bat) |
| delta | [Dark](delta/bruma-dark.gitconfig) · [Light](delta/bruma-light.gitconfig) | [Configure delta](#delta) |
| fzf | [Dark](fzf/bruma-dark.sh) · [Light](fzf/bruma-light.sh) | [Configure fzf](#fzf) |
| Neovim | [Dark](nvim/colors/bruma-dark.lua) · [Light](nvim/colors/bruma-light.lua) | [Configure Neovim](#neovim) |
| Starship | [Dark](starship/bruma-dark.toml) · [Light](starship/bruma-light.toml) | [Configure Starship](#starship) |
| tmux | [Dark](tmux/bruma-dark.conf) · [Light](tmux/bruma-light.conf) | [Configure tmux](#tmux) |

### Codex CLI

```sh
themes="${CODEX_HOME:-$HOME/.codex}/themes"
mkdir -p "$themes"
ln -s "$PWD"/codex/*.tmTheme "$themes/"
```

Start Codex and run `/theme` to select `bruma-dark` or `bruma-light`.
The TextMate theme highlights code blocks and diffs. For the surrounding
interface, use the matching terminal palette.

### Claude Code

```sh
themes="${CLAUDE_CONFIG_DIR:-$HOME/.claude}/themes"
mkdir -p "$themes"
ln -s "$PWD"/claude/*.json "$themes/"
```

Run `/theme` and choose **Bruma Dark** or **Bruma Light**. Restart Claude
Code if the new themes don't appear. The overrides cover the prompt,
status indicators, messages and diffs. Match your terminal background
to the selected variant.

### Pi coding agent

```sh
themes="${PI_CODING_AGENT_DIR:-$HOME/.pi/agent}/themes"
mkdir -p "$themes"
ln -s "$PWD"/pi/*.json "$themes/"
```

In Pi, run `/reload`, then open **/settings → Theme** and select
`bruma-dark` or `bruma-light`. To follow the terminal appearance, merge
this light/dark pair into `~/.pi/agent/settings.json`.

```json
{
  "theme": "bruma-light/bruma-dark"
}
```

### Herdr desktop

```sh
themes="$HOME/.config/herdr-app/themes"
mkdir -p "$themes"
ln -s "$PWD"/herdr-app/*.json "$themes/"
```

In **Settings → Look**, select `bruma-dark` or `bruma-light`. To follow the
system appearance in a custom layout, set its root `theme` to
`{"dark": "bruma-dark", "light": "bruma-light"}`.

### Ghostty

```sh
themes="$HOME/.config/ghostty/themes"
mkdir -p "$themes"
ln -s "$PWD"/ghostty/Bruma* "$themes/"
```

Add this line to your Ghostty config for automatic switching:

```ini
theme = light:Bruma Light,dark:Bruma Dark
```

For a fixed appearance, use `theme = Bruma Dark` or `theme = Bruma Light`.

### iTerm2

In **Settings → Profiles → Colors → Color Presets → Import**, select
the `.itermcolors` files in [`iterm/`](./iterm/). Choose the imported
Bruma preset from the same menu.

### OpenCode V2

```sh
themes="$HOME/.config/opencode/themes"
mkdir -p "$themes"
ln -s "$PWD"/opencode/bruma.json "$themes/"
```

On the next launch, use `/themes` to select `bruma`, or merge the `theme`
setting into `~/.config/opencode/cli.json`:

```json
{
  "$schema": "https://opencode.ai/v2/cli.json",
  "theme": { "name": "bruma", "mode": "system" }
}
```

Use `dark` or `light` instead of `system` to lock the appearance.

### Zed

```sh
themes="$HOME/.config/zed/themes"
mkdir -p "$themes"
ln -s "$PWD"/zed/bruma.json "$themes/"
```

Run `theme selector: toggle` in Zed's command palette and choose **Bruma Dark**
or **Bruma Light**. To follow the system appearance, merge this into your Zed settings:

```json
{
  "theme": {
    "mode": "system",
    "dark": "Bruma Dark",
    "light": "Bruma Light"
  }
}
```

### bat

```sh
themes="$(bat --config-dir)/themes"
mkdir -p "$themes"
ln -s "$PWD"/bat/*.tmTheme "$themes/"
bat cache --build
```

Add `--theme="Bruma Dark"` (or `"Bruma Light"`) to `$(bat --config-dir)/config`.

### delta

Install the [bat](#bat) themes first so delta can use `syntax-theme`, then
include either variant in `~/.gitconfig`:

```ini
[include]
	path = /path/to/bruma/delta/bruma-dark.gitconfig
```

### fzf

Source either variant from your shell config:

```sh
. /path/to/bruma/fzf/bruma-dark.sh
```

### Neovim

```sh
themes="${XDG_CONFIG_HOME:-$HOME/.config}/${NVIM_APPNAME:-nvim}/colors"
mkdir -p "$themes"
ln -s "$PWD"/nvim/colors/bruma-*.lua "$themes/"
```

Then run `:colorscheme bruma-dark` (or `bruma-light`), or set it in `init.lua`:

```lua
vim.cmd.colorscheme("bruma-dark")
```

### Starship

Merge `starship/bruma-dark.toml` (or `bruma-light.toml`) into
`~/.config/starship.toml`. Both define `[palettes.bruma_dark]` /
`[palettes.bruma_light]`, set `palette` accordingly, and include matching
module styles (such as `[character]`, `[directory]`, `[git_branch]` and
`[git_status]`).

### tmux

Source either variant from `~/.tmux.conf`:

```tmux
source-file /path/to/bruma/tmux/bruma-dark.conf
```

## Palette

Each column pairs a normal ANSI color with its bright variant below.
See [`palette.json`](./palette.json) for the full list of color values and semantic roles.

![Bruma Dark: UI swatches and 16 ANSI colors with hex values](./assets/palette-dark.svg)

![Bruma Light: UI swatches and 16 ANSI colors with hex values](./assets/palette-light.svg)

## Contrast targets

| Color pair | Dark | Light |
| --- | ---: | ---: |
| Normal ANSI text on background (1–7) | ≥ 7:1 | ≥ 4.5:1 |
| Bright ANSI text on background (9–15) | ≥ 7:1 | ≥ 7:1 |
| Foreground on background | ≥ 7:1 | ≥ 7:1 |
| Semantic text on background | ≥ 4.5:1 | ≥ 4.5:1 |
| Cursor against background | ≥ 3:1 | ≥ 3:1 |
| Selection against background | ≥ 3:1 | ≥ 3:1 |
| Foreground on selection | ≥ 4.5:1 | ≥ 4.5:1 |

ANSI black and bright black are separators. These checks cover palette
pairs. Applications can choose their own foregrounds for selected text.

Zed keeps syntax colors when selecting text. Bruma uses a translucent
selection and shifts syntax colors in light mode as needed so each mapped
token keeps at least 4.5:1 contrast on ordinary, active, and selected lines.
Actual rendering can vary.

The generator also enforces ≥ 4.5:1 contrast on tinted surfaces via
`ensure_contrast()` in [`bruma/color.py`](./bruma/color.py), and tests check
those pairs across Neovim, tmux, fzf, delta, Claude Code, Pi, OpenCode
(canvas and raised surfaces), and Zed.

The tests check bat syntax colors against highlighted lines and delta’s
added, removed and emphasized text backgrounds. They also check Neovim
syntax colors against all four diff backgrounds.

## Maintaining the themes

Edit [`palette.json`](./palette.json) for shared color changes. The root
defines dark colors; `light` stores the light variant explicitly. Its
starting point was OKLCH lightness inversion, with greens shifted toward
sage. When changing a color, review both variants and the `wcag` metadata.
[`palette.schema.json`](./palette.schema.json) provides editor validation.
Use lowercase six-digit hex colors such as `#b5bd68`. The renderer checks
field paths, color formats and output names before writing any exports.

[`bruma/render.py`](./bruma/render.py) orchestrates theme generation using
shared color/contrast helpers in [`bruma/color.py`](./bruma/color.py) and
[`bruma/palette.py`](./bruma/palette.py), with terminal/OpenCode mappings in
[`bruma/terminals.py`](./bruma/terminals.py), coding agent mappings in
[`bruma/agents.py`](./bruma/agents.py), CLI mappings in
[`bruma/cli.py`](./bruma/cli.py), Neovim mappings in
[`bruma/nvim.py`](./bruma/nvim.py), Zed mappings in
[`bruma/zed.py`](./bruma/zed.py), and shared TextMate helpers in
[`bruma/textmate.py`](./bruma/textmate.py). ANSI order is
explicit so reordering JSON keys is safe. OpenCode's intermediate shades
and orange scale are interpolated from the palette. Change app-specific
role mappings in the renderer, then run these commands with Python 3.11 or newer:

```sh
make render  # regenerate themes, previews and palette SVGs
make check   # check contrast floors and detect missing or stale outputs
```

See [Contributing](CONTRIBUTING.md) for schema validation, application
checks with `make integration`, and packaging.
The [changelog](CHANGELOG.md) tracks release changes.

## License

[MIT](LICENSE)
