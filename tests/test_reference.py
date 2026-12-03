"""Reference acceptance tests."""
import ast
import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / 'examples/reference/bin/reference.py'


def invoke(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True, check=False)


def test_help() -> None:
    result = invoke('--help')
    assert result.returncode == 0 and '--validate' in result.stdout


def test_documentation() -> None:
    result = invoke('--explain', 'all')
    assert result.returncode == 0 and '## main' in result.stdout
    assert result.stdout == invoke('--explain', 'all').stdout
    assert not result.stderr


def test_structure() -> None:
    source = SCRIPT.read_text()
    assert '%%%TPL:' not in source
    for node in ast.parse(source).body:
        if isinstance(node, ast.FunctionDef):
            assert node.returns and all(a.annotation for a in node.args.args)
            doc = ast.get_docstring(node) or ''
            for field in ('Explanation', 'Rationale', 'Args', 'Returns', 'Raises', 'Dependencies', 'Side Effects', 'Example'):
                assert field + ':' in doc


def test_run(tmp_path: Path) -> None:
    for _ in range(2):
        result = invoke('--output', str(tmp_path), '--message', 'test')
        assert result.returncode == 0 and result.stdout == 'test\n'
        assert not result.stderr
    assert len(list(tmp_path.glob('*/result.txt'))) == 2


def test_missing_config(tmp_path: Path) -> None:
    result = invoke('--config', str(tmp_path / 'missing.cfg'))
    assert result.returncode != 0 and not result.stdout


def test_bad_function() -> None:
    assert invoke('--explain', 'missing').returncode != 0


def test_precedence(tmp_path: Path) -> None:
    config = tmp_path / 'config.yml'
    config.write_text('message: configured\nverbosity: 0\n')
    result = invoke('--config', str(config), '--message', 'override', '--output', str(tmp_path))
    assert result.stdout == 'override\n'
