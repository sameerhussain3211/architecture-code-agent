
import queue

import pytest

from unittest.mock import patch

from agent.agent import CodingAgent
from agent.pipeline import ProjectPipeline
from agent.verifier import ProjectVerifier
from agent.improvement_pipeline import ImprovementPipeline
from gui.app import CodingAgentApp


@pytest.mark.parametrize("permission", [False, True])
def test_agent_permission(tmp_path, permission):

    with patch("agent.agent.DeepSeekClient"):

        agent = CodingAgent(
            workspace=tmp_path,
            api_key="fake-test-key",
            allow_windows_execution=permission
        )

        assert (
            agent.commands.allow_windows_execution
            is permission
        )


@pytest.mark.parametrize("permission", [False, True])
def test_verifier_permission(tmp_path, permission):

    verifier = ProjectVerifier(
        workspace=tmp_path,
        allow_windows_execution=permission
    )

    assert (
        verifier.commands.allow_windows_execution
        is permission
    )


@pytest.mark.parametrize("permission", [False, True])
def test_pipeline_permission(tmp_path, permission):

    with patch("agent.agent.DeepSeekClient"), \
         patch("agent.pipeline.ArchitecturePlanner"):

        pipeline = ProjectPipeline(
            output_directory=tmp_path / "output",
            api_key="fake-test-key",
            allow_windows_execution=permission
        )

        assert (
            pipeline.commands.allow_windows_execution
            is permission
        )

        assert (
            pipeline.agent.commands.allow_windows_execution
            is permission
        )

        assert (
            pipeline.verifier.commands.allow_windows_execution
            is permission
        )


@pytest.mark.parametrize("permission", [False, True])
def test_improvement_permission(tmp_path, permission):

    source = tmp_path / "source"
    source.mkdir()

    (source / "main.py").write_text(
        "print('Hello')",
        encoding="utf-8"
    )

    with patch("agent.agent.DeepSeekClient"), \
         patch.object(
             ProjectVerifier,
             "verify",
             side_effect=RuntimeError(
                 "Intentional test stop"
             )
         ):

        pipeline = ImprovementPipeline(
            source_directory=source,
            output_directory=tmp_path / "output",
            api_key="fake-test-key",
            allow_windows_execution=permission
        )

        result = pipeline.run(
            "Test permission propagation"
        )

        assert not result["success"]

        assert "Intentional test stop" in result["error"]

        assert (
            pipeline.agent.commands.allow_windows_execution
            is permission
        )

        assert (
            pipeline.verifier.commands.allow_windows_execution
            is permission
        )


@pytest.mark.parametrize("permission", [False, True])
def test_gui_worker_permission(permission):

    app = CodingAgentApp.__new__(CodingAgentApp)

    app.event_queue = queue.Queue()

    settings = {
        "api_key": "fake-test-key",
        "output_directory": "unused-output",
        "budget": 1.0,
        "document_paths": [
            "Architecture_Documentation.md",
            "Architecture_View.md"
        ],
        "user_task": "Test permission",
        "allow_windows_execution": permission
    }

    with patch("gui.app.ProjectPipeline") as mock_pipeline:

        mock_pipeline.return_value.run.return_value = {
            "success": True
        }

        app.run_pipeline(settings)

        arguments = mock_pipeline.call_args.kwargs

        assert (
            arguments["allow_windows_execution"]
            is permission
        )

        mock_pipeline.return_value.run.assert_called_once()


def test_default_permission(tmp_path):

    with patch("agent.agent.DeepSeekClient"), \
         patch("agent.pipeline.ArchitecturePlanner"):

        pipeline = ProjectPipeline(
            output_directory=tmp_path / "output",
            api_key="fake-test-key"
        )

        assert pipeline.commands.allow_windows_execution is False

        assert (
            pipeline.agent.commands.allow_windows_execution
            is False
        )

        assert (
            pipeline.verifier.commands.allow_windows_execution
            is False
        )


def test_non_boolean_permission_rejected(tmp_path):

    verifier = ProjectVerifier(
        workspace=tmp_path,
        allow_windows_execution="True"
    )

    assert verifier.commands.allow_windows_execution is False
