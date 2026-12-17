from dataclasses import dataclass
from pathlib import Path

import yaml

from factory_cli.application.prompts import PromptSpec, load_prompt, render
from factory_cli.paths import plugin_root

SUBJECT_PROMPTS = {
    "tickets": ("evals/subject_tickets", "plan"),
    "review": ("evals/subject_review", "diff"),
    "build": ("evals/subject_build", "ticket"),
}


@dataclass(frozen=True)
class Rubric:
    name: str
    version: int
    threshold: float
    criteria: str

    def for_defect(self, defect: str) -> str:
        return self.criteria.replace("{{defect}}", defect)


def load_rubric(name: str, root: Path | None = None) -> Rubric:
    path = (root or plugin_root()) / "prompts" / "evals" / f"rubric_{name}.yaml"
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    return Rubric(
        str(data["name"]),
        int(data["version"]),
        float(data["threshold"]),
        str(data["criteria"]).strip(),
    )


def subject_prompt(stage: str, text: str, root: Path | None = None) -> str:
    key, placeholder = SUBJECT_PROMPTS[stage]
    spec: PromptSpec = load_prompt(key, root)
    return render(spec, {placeholder: text})


GEVAL_CALLS_PER_METRIC = 2


def expected_judge_calls(cases: tuple[object, ...], trials: int) -> int:
    per_case = [judge_metric_count(case) for case in cases]
    return sum(per_case) * GEVAL_CALLS_PER_METRIC * trials


def judge_metric_count(case: object) -> int:
    judged: tuple[str, ...] = getattr(case, "judged", ())
    defects: tuple[str, ...] = getattr(case, "seeded_defects", ())
    return sum(len(defects) if name == "review_recall" else 1 for name in judged)
