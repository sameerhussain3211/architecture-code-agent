
import json

import pytest

from agent.improvement_pipeline import ImprovementPipeline
from agent.persistent_budget import PersistentBudgetManager


def create_existing_project(tmp_path):

    source = tmp_path / "original" / "project"

    source.mkdir(parents=True)

    (source / "main.py").write_text(
        "print('Original project')",
        encoding="utf-8"
    )

    ledger = (
        tmp_path
        / "original"
        / "reports"
        / "budget_ledger.json"
    )

    PersistentBudgetManager(
        ledger_path=ledger,
        budget=1.0,
        initial_cost=0.456179
    )

    return source, ledger


def test_restore_existing_budget(tmp_path):

    source, ledger = create_existing_project(tmp_path)

    pipeline = ImprovementPipeline(
        source_directory=source,
        output_directory=tmp_path / "repaired",
        budget=1.0,
        ledger_path=ledger
    )

    assert pipeline.budget.total_cost == pytest.approx(
        0.456179
    )

    assert pipeline.budget.remaining_budget() == pytest.approx(
        0.543821
    )

    assert pipeline.budget.ledger_path == ledger.resolve()


def test_existing_budget_cannot_be_increased(tmp_path):

    source, ledger = create_existing_project(tmp_path)

    pipeline = ImprovementPipeline(
        source_directory=source,
        output_directory=tmp_path / "repaired",
        budget=5.0,
        ledger_path=ledger
    )

    assert pipeline.budget.budget == 1.0


def test_missing_ledger_is_rejected(tmp_path):

    source, ledger = create_existing_project(tmp_path)

    ledger.unlink()

    with pytest.raises(FileNotFoundError):

        ImprovementPipeline(
            source_directory=source,
            output_directory=tmp_path / "repaired",
            budget=1.0,
            ledger_path=ledger
        )

    assert not ledger.exists()


def test_default_budget_behavior_preserved(tmp_path):

    source, ledger = create_existing_project(tmp_path)

    pipeline = ImprovementPipeline(
        source_directory=source,
        output_directory=tmp_path / "independent",
        budget=0.10
    )

    assert pipeline.budget.total_cost == 0.0

    assert pipeline.budget.budget == 0.10

    assert pipeline.budget.ledger_path != ledger.resolve()


def test_shared_ledger_records_additional_cost(tmp_path):

    source, ledger = create_existing_project(tmp_path)

    pipeline = ImprovementPipeline(
        source_directory=source,
        output_directory=tmp_path / "repaired",
        budget=1.0,
        ledger_path=ledger
    )

    class MockUsage:

        def model_dump(self):

            return {
                "prompt_tokens": 1000,
                "completion_tokens": 500,
                "prompt_cache_hit_tokens": 200
            }

    additional_cost = pipeline.budget.record_usage(
        MockUsage()
    )

    saved = json.loads(
        ledger.read_text(encoding="utf-8")
    )

    assert additional_cost > 0

    assert saved["total_cost_usd"] == pytest.approx(
        0.456179 + additional_cost
    )

    assert saved["request_count"] == 1

    restored = PersistentBudgetManager(
        ledger_path=ledger,
        budget=1.0
    )

    assert restored.total_cost == pytest.approx(
        0.456179 + additional_cost
    )


def test_original_source_preserved(tmp_path):

    source, ledger = create_existing_project(tmp_path)

    original_content = (
        source / "main.py"
    ).read_text(encoding="utf-8")

    pipeline = ImprovementPipeline(
        source_directory=source,
        output_directory=tmp_path / "repaired",
        budget=1.0,
        ledger_path=ledger
    )

    pipeline.copy_project()

    copied_file = (
        pipeline.project_directory / "main.py"
    )

    copied_file.write_text(
        "print('Repaired project')",
        encoding="utf-8"
    )

    assert (
        source / "main.py"
    ).read_text(
        encoding="utf-8"
    ) == original_content


def test_corrupted_ledger_rejected(tmp_path):

    source, ledger = create_existing_project(tmp_path)

    ledger.write_text(
        "invalid JSON",
        encoding="utf-8"
    )

    with pytest.raises(RuntimeError):

        ImprovementPipeline(
            source_directory=source,
            output_directory=tmp_path / "repaired",
            budget=1.0,
            ledger_path=ledger
        )


def test_ledger_inside_source_rejected(tmp_path):

    source, _ = create_existing_project(tmp_path)

    ledger = source / "budget_ledger.json"

    PersistentBudgetManager(
        ledger_path=ledger,
        budget=1.0
    )

    with pytest.raises(ValueError):

        ImprovementPipeline(
            source_directory=source,
            output_directory=tmp_path / "repaired",
            budget=1.0,
            ledger_path=ledger
        )
