from pathlib import Path


class DirectorySkillCatalog:
    def __init__(self, project_root: Path, home: Path) -> None:
        self.roots = [
            project_root / ".claude" / "skills",
            home / ".claude" / "skills",
        ]
        self.plugin_cache = home / ".claude" / "plugins" / "cache"

    def installed(self) -> frozenset[str]:
        names = {path.parent.name for root in self.roots for path in root.glob("*/SKILL.md")}
        cached = self.plugin_cache.glob("*/*/*/skills/*/SKILL.md")
        return frozenset(names | {path.parent.name for path in cached})
