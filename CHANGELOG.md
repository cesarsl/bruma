# Changelog

## Unreleased

- Added an optional installer with dry runs and uninstall support for nine applications, plus dark and light previews for Neovim, delta and Starship.
- Added palette field checks and duplicate output detection before writing themes. Split the Neovim renderer and grouped tests by application family.
- Added application tests for bat, delta, Neovim, fzf, Starship and tmux, plus CI checks for Python 3.11–3.15 and the extracted release ZIP.
- Adjusted bat and Neovim syntax colors for at least 4.5:1 contrast on delta and Neovim diff backgrounds in both appearances.
- Made the renderer report an error when shifting a color toward black or white cannot meet the contrast target on every requested surface.
- Reorganized the generator into the `bruma/` stdlib package with a declarative target registry, shared `.tmTheme` builder, and unified contrast helpers.
- Fixed light-mode contrast on tinted surfaces across Neovim, tmux, fzf, delta, Claude Code and OpenCode, and verified contrast across rendered exports.
- Added Bruma Dark and Light for bat, delta, fzf, Neovim, Starship and tmux.
- Added Bruma Dark and Light for Codex CLI, Claude Code and the Pi coding agent.
- Introduced Bruma Dark and Bruma Light for Ghostty, Herdr desktop, iTerm2, OpenCode and Zed.
- Added Ghostty, Zed and OpenCode previews, palette swatches and installation instructions.
- Added contrast checks for terminal colors, semantic roles and Zed syntax on selected text.
