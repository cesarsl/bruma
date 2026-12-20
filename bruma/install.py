"""Link selected Bruma themes without editing application settings."""
import argparse
import os
import shutil
import subprocess
from pathlib import Path

from bruma.palette import ROOT, load_palette
from bruma.render import output_paths

APPS = ("bat", "claude", "codex", "ghostty", "herdr-app", "nvim", "opencode", "pi", "zed")


def destination(app):
    home = Path.home()
    config = home / ".config"
    xdg = Path(os.getenv("XDG_CONFIG_HOME") or config)
    if app == "nvim":
        return xdg / (os.getenv("NVIM_APPNAME") or "nvim") / "colors"
    if app == "bat":
        bat = shutil.which("bat") or shutil.which("batcat")
        if not bat:
            raise ValueError("Install bat or batcat first to locate its configuration directory.")
        directory = subprocess.check_output([bat, "--config-dir"], text=True).strip()
        if not directory:
            raise ValueError("bat returned an empty configuration directory.")
        return Path(directory) / "themes"

    roots = {
        "codex": os.getenv("CODEX_HOME") or home / ".codex",
        "claude": os.getenv("CLAUDE_CONFIG_DIR") or home / ".claude",
        "pi": os.getenv("PI_CODING_AGENT_DIR") or home / ".pi/agent",
    }
    return Path(roots.get(app, config / app)) / "themes"


def plan(apps, uninstall):
    """Check the full selection before creating any links."""
    exports = output_paths(load_palette())
    changes = {}
    for app in dict.fromkeys(apps):
        directory = destination(app)
        if not uninstall:
            for parent in (directory, *directory.parents):
                if (parent.exists() or parent.is_symlink()) and not parent.is_dir():
                    raise ValueError(f"Expected a directory at {parent}. No links were created.")
        for path in exports:
            if not path.startswith(f"{app}/"):
                continue
            source = ROOT / path
            link = directory / source.name
            ours = link.is_symlink() and link.readlink() == source
            if uninstall:
                if ours:
                    changes[link] = source
            elif not source.is_file():
                raise ValueError(f"Missing theme: {source}")
            elif not ours:
                if link.exists() or link.is_symlink() or link in changes:
                    raise ValueError(f"Cannot install over {link}. No links were created.")
                changes[link] = source
    return changes


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("apps", nargs="+", choices=APPS, metavar="APP", help=", ".join(APPS))
    parser.add_argument("--uninstall", action="store_true", help="remove links to this clone")
    parser.add_argument("--dry-run", action="store_true", help="show changes without applying them")
    args = parser.parse_args(argv)
    try:
        changes = plan(args.apps, args.uninstall)
        if not changes:
            print("No links to change.")
            return
        action = "Unlink" if args.uninstall else "Link"
        if args.dry_run:
            print("Dry run. No files will change.")
        for link, source in changes.items():
            print(f"{action} {link} -> {source}")
            if args.dry_run:
                continue
            if args.uninstall:
                if link.is_symlink() and link.readlink() == source:
                    link.unlink()
            else:
                link.parent.mkdir(parents=True, exist_ok=True)
                link.symlink_to(source)
        if "bat" in args.apps and not args.dry_run:
            print("Refresh themes with 'bat cache --build' (or 'batcat cache --build').")
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"{parser.prog}: {exc}\n")


if __name__ == "__main__":
    main()
