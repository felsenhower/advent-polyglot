import os
from importlib.resources import files
from pathlib import Path

SCRIPTS = ["polyglot.sh", "activate.sh"]
CONFIG = "polyglot.toml"
GITIGNORE_ENTRIES = (".polyglot/", ".venv/", "__pycache__/")


def init_repo(target: Path, force: bool) -> int:
    image = os.environ.get("POLYGLOT_IMAGE")
    if not image:
        print("polyglot: POLYGLOT_IMAGE is not set; run this from the official image.")
        return 1

    for parent in target.parents:
        if (parent / CONFIG).exists():
            print(f"polyglot: already inside a polyglot repository ({parent}).")
            return 1

    existing = [name for name in SCRIPTS if (target / name).exists()]
    if existing and not force:
        print(f"polyglot: {', '.join(existing)} already exist; use --force to overwrite.")
        return 1

    templates = files("polyglot") / "templates"
    for name in SCRIPTS:
        text = (templates / name).read_text().replace("@IMAGE@", image)
        path = target / name
        path.write_text(text)
        if name == "polyglot.sh":
            path.chmod(0o755)
        print(f"wrote {name}")

    # The config holds user edits, so --force never replaces it.
    config_path = target / CONFIG
    if config_path.exists():
        print(f"kept existing {CONFIG}")
    else:
        config_path.write_text((templates / CONFIG).read_text())
        print(f"wrote {CONFIG}")

    gitignore = target / ".gitignore"
    text = gitignore.read_text() if gitignore.exists() else ""
    missing = [entry for entry in GITIGNORE_ENTRIES if entry not in text.splitlines()]
    if missing:
        separator = "" if not text or text.endswith("\n") else "\n"
        gitignore.write_text(text + separator + "".join(f"{entry}\n" for entry in missing))
        print("updated .gitignore")

    print("Next: source activate.sh")
    return 0
