from pathlib import Path

import pytest
from factory_cli.application.icm import broken_references, install_icm, reference_paths
from factory_cli.application.prompts import PromptError, PromptSpec, load_prompt, render
from factory_cli.doctor_cmd import FAIL, OK, run_doctor
from factory_cli.init_cmd import run_init


def build_spec() -> PromptSpec:
    return load_prompt("build")


def test_prompt_renders_every_placeholder() -> None:
    values = {"ticket": "T-001", "spec_slice": "S", "tests": "TT", "contract": "C"}
    text = render(build_spec(), values)
    assert "T-001" in text and "test-driven-development" in text and "{{" not in text


def test_missing_placeholder_value_fails_loudly() -> None:
    with pytest.raises(PromptError, match="missing"):
        render(build_spec(), {"ticket": "x"})


def test_unknown_placeholder_value_fails_loudly() -> None:
    values = {"ticket": "a", "spec_slice": "b", "tests": "c", "contract": "d", "extra": "e"}
    with pytest.raises(PromptError, match="unknown"):
        render(build_spec(), values)


def test_template_with_undeclared_name_is_rejected(tmp_path: Path) -> None:
    (tmp_path / "prompts").mkdir()
    (tmp_path / "prompts" / "x.yaml").write_text(
        "stage: x\nskill: ''\nplaceholders: [a]\ntemplate: '{{a}} {{b}}'\n"
    )
    with pytest.raises(PromptError, match="undeclared"):
        load_prompt("x", tmp_path)


@pytest.mark.parametrize("stage", ["plan", "tickets", "build"])
def test_shipped_prompts_load(stage: str) -> None:
    assert load_prompt(stage).stage == stage


def test_install_copies_contracts_and_is_idempotent(tmp_path: Path) -> None:
    factory_dir = tmp_path / ".factory"
    assert install_icm(factory_dir) is True
    assert install_icm(factory_dir) is False
    assert (factory_dir / "_stages" / "05_build" / "CONTEXT.md").exists()
    assert broken_references(factory_dir) == []


def test_link_check_fails_when_an_input_is_renamed(tmp_path: Path) -> None:
    factory_dir = tmp_path / ".factory"
    install_icm(factory_dir)
    (factory_dir / "_shared" / "rules.md").rename(factory_dir / "_shared" / "renamed.md")
    broken = broken_references(factory_dir)
    assert any("_shared/rules.md" in item for item in broken)


def test_reference_paths_ignores_working_inputs() -> None:
    text = "### Reference\n- `a.md`\n### Working\n- `<change>/b.md`\n"
    assert reference_paths(text) == ["a.md"]


def test_doctor_reports_contract_links(tmp_path: Path) -> None:
    run_init(tmp_path, "owner/repo")
    assert {r.name: r.status for r in run_doctor(tmp_path)}["stage contracts"] == OK
    (tmp_path / ".factory" / "_shared" / "rules.md").unlink()
    assert {r.name: r.status for r in run_doctor(tmp_path)}["stage contracts"] == FAIL


def test_init_ignores_worktree_directories(tmp_path: Path) -> None:
    (tmp_path / ".gitignore").write_text("dist/\n")
    run_init(tmp_path, "owner/repo")
    run_init(tmp_path, "owner/repo")
    lines = (tmp_path / ".gitignore").read_text().splitlines()
    assert lines == ["dist/", ".claude/worktrees/", ".factory/worktrees/"]
