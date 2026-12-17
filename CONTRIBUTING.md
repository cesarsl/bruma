# Contributing to Bruma

For a rendering issue, include the application version, operating system,
appearance and steps to reproduce it. A cropped screenshot with sample content
helps show which colors overlap.

Edit `palette.json` for shared colors, `zed_theme.py` for Zed,
`agent_themes.py` for Codex, Claude Code and Pi, or
`render.py` for the other apps. Run `make render` and include the regenerated
files in your change. Run `make check` with Python 3 and Make.

For the same schema validation as CI, use a virtual environment.

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements-dev.txt
make verify
```

Check both appearances in the affected application, especially comments,
selected text, diagnostics and diffs. Describe what you tested.

## Preparing a release

Update the version in `palette.json` and date the matching changelog entry.
Run `make package` in the environment above. Unpack the ZIP from `dist/`
in a fresh directory and test the README instructions before tagging the release.
