import ast
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).parent
PLUGINS_DIR = ROOT / "plugins"
INDEX_FILE = ROOT / "extera-plugins.json"

META_KEYS = {
    "__id__": "id",
    "__name__": "name",
    "__description__": "description",
    "__author__": "author",
    "__version__": "version",
    "__icon__": "icon",
    "__app_version__": "app_version",
    "__sdk_version__": "sdk_version",
    "__category__": "category",
}

def parse_meta(file_path: Path) -> dict:
    tree = ast.parse(file_path.read_text(encoding="utf-8"))
    meta = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1:
            target = node.targets[0]
            if isinstance(target, ast.Name) and target.id in META_KEYS:
                try:
                    meta[META_KEYS[target.id]] = ast.literal_eval(node.value)
                except Exception:
                    pass
    return meta

def main():
    old_plugins = {}
    if INDEX_FILE.exists():
        try:
            old_data = json.loads(INDEX_FILE.read_text(encoding="utf-8"))
            old_plugins = {p["id"]: p for p in old_data.get("plugins", [])}
        except Exception:
            pass

    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    plugins_list = []

    for plugin_file in sorted(PLUGINS_DIR.glob("*.plugin")):
        meta = parse_meta(plugin_file)
        if not all(k in meta for k in ("id", "name", "version")):
            continue

        raw_bytes = plugin_file.read_bytes()
        sha256 = hashlib.sha256(raw_bytes).hexdigest()
        rel_path = f"plugins/{plugin_file.name}"

        prev = old_plugins.get(meta["id"])
        updated_at = prev["updated_at"] if (prev and prev.get("sha256") == sha256) else now_iso

        entry = {
            **meta,
            "file": rel_path,
            "sha256": sha256,
            "size": len(raw_bytes),
            "updated_at": updated_at,
        }
        plugins_list.append(entry)

    repo_icon = "https://raw.githubusercontent." + "com/andrei79432-boop/extera-plugins/main/repo.jpg"

    index_data = {
        "schema": 1,
        "name": "itsmert1k Plugins",
        "author": "@itsmert1k",
        "icon": repo_icon,
        "updated_at": now_iso,
        "plugins": plugins_list,
    }
    INDEX_FILE.write_text(json.dumps(index_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

if __name__ == "__main__":
    main()
