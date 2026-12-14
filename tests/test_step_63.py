import json
from unittest.mock import Mock
from types import SimpleNamespace
from agent.functional_auditor import FunctionalAuditor


def test_audit_defect(tmp_path):
    (tmp_path / 'menu.html').write_text('<a href="/ending">Score</a>')
    llm = Mock()
    finding = dict(requirement='View score',status='defect',evidence=['menu.html'],action='Connect score navigation')
    llm.chat.return_value = SimpleNamespace(choices=[SimpleNamespace(finish_reason='stop',message=SimpleNamespace(content=json.dumps({'findings':[finding]})))])
    result = FunctionalAuditor(tmp_path,llm).audit('View score','Plan',['menu.html'])
    assert result['status']=='defects_found'
    assert result['browser_verified'] is False
    assert llm.chat.call_count == 1


def test_audit_failure(tmp_path):
    (tmp_path / 'main.py').write_text('print(1)')
    llm = Mock()
    llm.chat.side_effect = RuntimeError('budget exhausted')
    assert FunctionalAuditor(tmp_path,llm).audit('Task','Plan',['main.py'])['status']=='inconclusive'


def test_empty_source(tmp_path):
    llm = Mock()
    assert FunctionalAuditor(tmp_path,llm).audit('Task','Plan',[])['status']=='inconclusive'
    llm.chat.assert_not_called()


def test_invalid_evidence(tmp_path):
    (tmp_path / 'main.py').write_text('print(1)')
    llm = Mock()
    llm.chat.return_value = SimpleNamespace(choices=[SimpleNamespace(finish_reason='stop',message=SimpleNamespace(content=json.dumps({'findings':[dict(requirement='Task',status='supported',evidence=['missing.py'],action='Check')]})))])
    assert FunctionalAuditor(tmp_path,llm).audit('Task','Plan',['main.py'])['status']=='inconclusive'
