import json
from pathlib import Path
from unittest.mock import patch, Mock
from copy import deepcopy
from tools.dependency_manager import DependencyManager
from agent.pipeline import ProjectPipeline


def test_install_and_reuse(tmp_path):
    manifest = tmp_path / 'package.json'
    manifest.write_text(json.dumps({'dependencies': {'express': '^4.19.2'}}))
    manager = DependencyManager(tmp_path, True)
    def install(args, **kwargs):
        (tmp_path / 'node_modules').mkdir(exist_ok=True)
        assert '--ignore-scripts' in args
        assert kwargs['shell'] is False
        assert 'DEEPSEEK_API_KEY' not in kwargs['env']
        return Mock(returncode=0)
    with patch('tools.dependency_manager.RuntimeManager') as runtime, patch('tools.dependency_manager.subprocess.run', side_effect=install) as run:
        runtime.return_value.get_node_executable.return_value = Path('/runtime/node')
        runtime.return_value.get_npm_cli_script.return_value = Path('/runtime/npm-cli.js')
        assert manager.install()['status'] == 'installed'
        assert manager.install()['status'] == 'unchanged'
        assert run.call_count == 1
        manifest.write_text(json.dumps({'dependencies': {'express': '^4.20.0'}}))
        assert manager.install()['status'] == 'installed'
        assert run.call_count == 2


def test_install_failure(tmp_path):
    (tmp_path / 'package.json').write_text('{}')
    with patch('tools.dependency_manager.RuntimeManager') as runtime, patch('tools.dependency_manager.subprocess.run', return_value=Mock(returncode=1)):
        runtime.return_value.get_node_executable.return_value = Path('/runtime/node')
        runtime.return_value.get_npm_cli_script.return_value = Path('/runtime/npm-cli.js')
        result = DependencyManager(tmp_path, True).install()
        assert result['status'] == 'failed'
        assert result['return_code'] == 1


def report(success):
    return {'success': success, 'checks': {'automated_tests_passed': success}, 'syntax_result': {'success': True}, 'test_result': {'success': success, 'stdout': '', 'stderr': '' if success else 'ImportError: missing module'}, 'warnings': [], 'warning_count': 0, 'source_files': ['main.js'], 'test_files': ['main.test.js'], 'source_analysis': {'function_count': 0, 'class_count': 0}, 'test_analysis': {'test_function_count': 0}}


def exercise(tmp_path, first, final, repair_error=False):
    with patch('agent.pipeline.FunctionalAuditor') as auditor, patch('agent.pipeline.ArchitecturePlanner') as planner, patch('agent.pipeline.CodingAgent') as agent, patch('agent.pipeline.ArchitectureSchema'):
        auditor.return_value.audit.return_value = {'status': 'no_defects_identified', 'findings': []}
        pipeline = ProjectPipeline(tmp_path / 'output', budget=1.0, allow_dependency_installation=True)
        pipeline.loader = Mock()
        pipeline.loader.load_documents.return_value = []
        pipeline.preprocessor = Mock()
        pipeline.preprocessor.process_documents.return_value = {'summary': {}}
        pipeline.planner.prepare_architecture.return_value = '{}'
        pipeline.agent.tool_history = []
        pipeline.agent.context_history = []
        pipeline.agent.run.side_effect = ['Generation complete', RuntimeError('repair stopped') if repair_error else 'Repair complete']
        pipeline.dependencies.install = Mock(return_value={'status': 'installed'})
        pipeline.verifier.verify = Mock(side_effect=[report(first), report(final)])
        result = pipeline.run([], 'Implement example', max_agent_steps=50, existing_plan='Example plan')
        assert planner.call_args.kwargs['budget_manager'] is pipeline.budget
        assert agent.call_args.kwargs['budget_manager'] is pipeline.budget
        assert result['budget']['requests'] == 0
        assert result['budget']['remaining_budget_usd'] == 1.0
        return pipeline, result


def test_repair_success(tmp_path):
    pipeline, result = exercise(tmp_path, False, True)
    assert result['success'], result
    assert result['repair_attempted']
    assert result['status'] == 'checks_passed'
    calls = pipeline.agent.run.call_args_list
    assert len(calls) == 2
    assert calls[0].kwargs['max_steps'] == 34
    assert calls[1].kwargs['max_steps'] == 16
    assert 'ImportError: missing module' in calls[1].args[0]
    assert pipeline.dependencies.install.call_count == 2
    assert pipeline.verifier.verify.call_count == 2
    assert (pipeline.reports_directory / 'initial_verification.json').is_file()


def test_functional_review_when_passed(tmp_path):
    pipeline, result = exercise(tmp_path, True, True)

    assert result['success'], result
    assert result['repair_attempted']
    assert result['status'] == 'checks_passed'

    calls = pipeline.agent.run.call_args_list

    assert len(calls) == 2
    assert calls[0].kwargs['max_steps'] == 34
    assert calls[1].kwargs['max_steps'] == 16

    assert pipeline.dependencies.install.call_count == 2
    assert pipeline.verifier.verify.call_count == 2

    assert (
        pipeline.reports_directory
        / 'initial_verification.json'
    ).is_file()


def test_repair_still_failing(tmp_path):
    pipeline, result = exercise(tmp_path, False, False)
    assert result['repair_attempted']
    assert not result['success']
    assert result['status'] == 'verification_failed'


def test_repair_exception_reverifies(tmp_path):
    pipeline, result = exercise(tmp_path, False, True, repair_error=True)
    assert result['repair_attempted']
    assert not result['success']
    assert result['status'] == 'agent_incomplete'
    assert 'repair stopped' in result['repair_error']
    assert pipeline.verifier.verify.call_count == 2
