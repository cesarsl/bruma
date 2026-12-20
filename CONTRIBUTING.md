# Contributing to Bruma

For a rendering issue, include the application version, operating system,
appearance and steps to reproduce it. A cropped screenshot with sample content
helps show which colors overlap.

Edit `palette.json` for shared colors, or the matching renderer under `bruma/`:

- `bruma/terminals.py` for Ghostty, Herdr desktop, iTerm2, OpenCode and palette SVGs
- `bruma/agents.py` for Codex CLI, Claude Code and Pi
- `bruma/cli.py` for bat, delta, fzf, Starship and tmux
- `bruma/nvim.py` for Neovim
- `bruma/preview.py` for the editor, diff and prompt illustrations
- `bruma/install.py` for the optional symlink installer
- `bruma/zed.py` for Zed
- `bruma/textmate.py` for shared TextMate (`.tmTheme`) helpers
- `bruma/color.py` and `bruma/palette.py` for color math, palette validation and WCAG checks

Run `make render` and include the regenerated files in your change. Run
`make check` with Python 3.11 or newer and Make.

Theme names start with an ASCII letter and may contain ASCII letters,
digits, underscores and hyphens. The name becomes part of output paths
and application identifiers.

Rendering checks the field rules in `palette.schema.json` with the Python
standard library. For full JSON Schema validation as in CI, use a virtual
environment.

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements-dev.txt
make verify
```

## Application checks

Run `make integration` on Linux with Git, Neovim 0.9+, bat (or batcat),
git-delta, fzf, Starship and tmux on your PATH. The suite requires all
six applications. It runs separately from `make check` and `make verify`.

The tests use temporary home directories, build a private bat cache and
start a tmux server on a private socket. They check both variants in
Neovim, render a Python diff in delta, filter input with fzf, render
success and error prompts in Starship and inspect the tmux selection style.

Check both appearances in the affected application, especially comments,
selected text, diagnostics and diffs. Describe what you tested.

## Preparing a release

Update the version in `palette.json` and date the matching changelog entry.
Run `make package` in the environment above. Unpack the ZIP from `dist/`
in a fresh directory and test the README instructions before tagging the release.
