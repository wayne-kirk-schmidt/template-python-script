#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Explanation:

    %%%TPL:Explanation%%%

Usage:
    $ python  %%%TPL:CommandName%%% [ options ]

Style:
    Google Python Style Guide:
    http://google.github.io/styleguide/pyguide.html

    @name           %%%TPL:CommandName%%%
    @version        %%%TPL:VersionName%%%
    @author-name    Wayne Schmidt
    @author-email   wayne.kirk.schmidt@gmail.com
    @license-name   Apache
    @license-url    https://www.apache.org/licenses/LICENSE-2.0
"""

from __future__ import annotations

import argparse
import configparser
import datetime
import inspect
import json
import logging
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from typing import Any

__version__ = '%%%TPL:VersionName%%%'
__author__ = "Wayne Schmidt (wayne.kirk.schmidt@gmail.com)"
EXIT_SUCCESS = 0
EXIT_FAILURE = 1
EXIT_USAGE_ERROR = 2
DELAY_TIME = 9
PURPOSE = 'publish'
SRCTAG = '%%%TPL:CommandName%%%'
CFGNAME = 'config.cfg'
DATE_FORMAT = '%Y%m%d'
TIME_FORMAT = '%H%M%S'
MAX_VERBOSITY = 9


def build_parser() -> argparse.ArgumentParser:
    """
    Explanation:
        Define command-line interface.

    Rationale:
        Centralize reserved arguments.

    Args:
        None

    Returns:
        Argument parser.

    Raises:
        None

    Dependencies:
        argparse

    Side Effects:
        None

    Example:
        build_parser()
    """
    parser = argparse.ArgumentParser(description='%%%TPL:Description%%%')
    parser.add_argument('-c', '--config', type=Path)
    parser.add_argument('-v', '--verbosity', type=int, choices=range(10))
    parser.add_argument('-o', '--output', type=Path)
    parser.add_argument('-f', '--format', choices=('text', 'markdown', 'json'))
    parser.add_argument('--explain', nargs='?', const='script')
    parser.add_argument('--version', action='version', version=__version__)
    parser.add_argument('--validate', type=Path)
    parser.add_argument('--message')
    return parser


def explain(target: str, output_format: str | None) -> int:
    """
    Explanation:
        Render source documentation.

    Rationale:
        Keep source as documentation authority.

    Args:
        target: Documentation target.
        output_format: Requested rendering format.

    Returns:
        Exit status.

    Raises:
        ValueError: Unknown target or format.

    Dependencies:
        inspect, sys

    Side Effects:
        Writes STDOUT.

    Example:
        explain("all", "markdown")
    """
    functions = {name: obj for name, obj in globals().items()
                 if inspect.isfunction(obj) and obj.__module__ == __name__}
    markdown = output_format == 'markdown' or (
        output_format is None and not sys.stdout.isatty())
    if output_format == 'json':
        raise ValueError('Explanation supports text or markdown')
    if target not in ('script', 'all') and target not in functions:
        raise ValueError(f'Unknown function: {target}')
    if target in ('script', 'all'):
        print('# Application' if markdown else 'Application')
        print(inspect.getdoc(sys.modules[__name__]))
    if target == 'all' or target in functions:
        names = sorted(functions) if target == 'all' else [target]
        for name in names:
            fn = functions[name]
            print(f'\n## {name}' if markdown else f'\n{name}')
            print(f'`{name}{inspect.signature(fn)}`' if markdown
                  else f'{name}{inspect.signature(fn)}')
            print(inspect.getdoc(fn))
    return EXIT_SUCCESS


def load_config(path: Path | None) -> dict[str, Any]:
    """
    Explanation:
        Load selected configuration.

    Rationale:
        Support CFG and YAML without merging files.

    Args:
        path: Selected file path.

    Returns:
        Configuration mapping.

    Raises:
        OSError, ValueError, configparser.Error: Invalid configuration.

    Dependencies:
        configparser, optional PyYAML

    Side Effects:
        Reads configuration file.

    Example:
        load_config(None)
    """
    default = Path(__file__).resolve().parent.parent / 'etc' / CFGNAME
    selected = path or default
    if not selected.exists() and path is None:
        return {}
    if selected.suffix.lower() in ('.yaml', '.yml'):
        import yaml
        data = yaml.safe_load(selected.read_text(encoding='utf-8'))
        if not isinstance(data, dict):
            raise ValueError('Configuration must be a mapping')
        return data
    config = configparser.RawConfigParser()
    config.optionxform = str
    with selected.open(encoding='utf-8') as stream:
        config.read_file(stream)
    return dict(config.items('Default'))


def initialize_variables(args: argparse.Namespace) -> dict[str, Any]:
    """
    Explanation:
        Resolve and validate effective settings.

    Rationale:
        Apply explicit CLI precedence.

    Args:
        args: Parsed command-line arguments.

    Returns:
        Effective settings.

    Raises:
        ValueError: Invalid settings.

    Dependencies:
        load_config

    Side Effects:
        Reads configuration.

    Example:
        initialize_variables(build_parser().parse_args([]))
    """
    config = load_config(args.config)
    allowed = {'message', 'verbosity', 'log_verbosity', 'output', 'format'}
    if set(config) - allowed:
        raise ValueError('Unknown configuration keys')
    effective = {'message': 'Hello from reference', 'verbosity': 0,
                 'log_verbosity': 5, 'output': None, 'format': 'text'}
    effective.update(config)
    for key in ('message', 'verbosity', 'output', 'format'):
        value = getattr(args, key)
        if value is not None:
            effective[key] = value
    for key in ('verbosity', 'log_verbosity'):
        value = effective[key]
        if isinstance(value, bool) or not isinstance(value, (int, str)):
            raise ValueError(f'Invalid {key}')
        effective[key] = int(value)
        if not 0 <= effective[key] <= MAX_VERBOSITY:
            raise ValueError(f'Invalid {key}')
    if not isinstance(effective['message'], str):
        raise ValueError('Message must be text')
    if effective['format'] not in ('text', 'json'):
        raise ValueError('Application format must be text or json')
    if effective['output'] is not None:
        effective['output'] = Path(effective['output'])
    return effective


def create_output(root: Path | None) -> Path:
    """
    Explanation:
        Allocate a unique run directory.

    Rationale:
        Preserve prior runs.

    Args:
        root: Optional output parent.

    Returns:
        Run directory.

    Raises:
        OSError: Cannot allocate directory.

    Dependencies:
        pathlib, datetime, tempfile

    Side Effects:
        Creates directories.

    Example:
        create_output(None)
    """
    current = datetime.datetime.now().astimezone()
    dstamp = current.strftime(DATE_FORMAT)
    tstamp = current.strftime(TIME_FORMAT)
    scriptdir = Path(__file__).resolve().parent.parent.name
    cached = Path(tempfile.gettempdir() if os.name == 'nt' else '/var/tmp')
    parent = root or cached / scriptdir / dstamp
    parent.mkdir(parents=True, exist_ok=True)
    base = f'{SRCTAG}.output.{dstamp}.{tstamp}'
    index = 0
    while True:
        target = parent / (base if index == 0 else f'{base}.{index}')
        try:
            target.mkdir()
            return target
        except FileExistsError:
            index += 1


def configure_logging(output: Path, console: int, persistent: int) -> logging.Logger:
    """
    Explanation:
        Configure console and persistent diagnostics.

    Rationale:
        Separate results from diagnostics.

    Args:
        output: Execution directory.
        console: Console verbosity.
        persistent: File verbosity.

    Returns:
        Configured logger.

    Raises:
        OSError: Cannot open log.

    Dependencies:
        logging

    Side Effects:
        Creates log file and handlers.

    Example:
        configure_logging(Path("."), 0, 5)
    """
    logger = logging.getLogger(SRCTAG)
    logger.setLevel(logging.DEBUG)
    logger.propagate = False
    for handler in list(logger.handlers):
        logger.removeHandler(handler)
        handler.close()
    formatter = logging.Formatter(
        '%(asctime)s %(levelname)s %(name)s %(funcName)s %(message)s')
    for handler, level in ((logging.StreamHandler(), console),
                           (logging.FileHandler(output / f'{SRCTAG}.log'), persistent)):
        handler.setFormatter(formatter)
        handler.addFilter(lambda record, limit=level: getattr(record, 'verbosity', 0) <= limit)
        logger.addHandler(handler)
    return logger


def validate_contract(path: Path) -> int:
    """
    Explanation:
        Execute trusted YAML test commands.

    Rationale:
        Keep acceptance tests data driven.

    Args:
        path: Selected file path.

    Returns:
        Aggregate exit status.

    Raises:
        ValueError: Invalid contract; OSError: unreadable file.

    Dependencies:
        PyYAML, subprocess

    Side Effects:
        Executes commands and writes STDOUT.

    Example:
        validate_contract(Path("etc/pycontract.yml"))
    """
    import yaml
    data = yaml.safe_load(path.read_text(encoding='utf-8'))
    if not isinstance(data, dict) or not isinstance(data.get('tests'), list):
        raise ValueError('Invalid test contract')
    tests = data['tests']
    if not tests:
        raise ValueError('Empty test contract')
    script = Path(__file__).resolve()
    values = {'python': sys.executable, 'script': str(script),
              'repo': str(path.resolve().parent.parent)}
    seen = set()
    results = []
    for test in tests:
        if not isinstance(test, dict) or not isinstance(test.get('id'), str):
            raise ValueError('Invalid test record')
        if test['id'] in seen:
            raise ValueError('Duplicate test ID')
        seen.add(test['id'])
        command = test.get('command')
        expected = test.get('expected')
        if not isinstance(command, list) or not command or not all(isinstance(x, str) for x in command):
            raise ValueError('Command must be a nonempty string array')
        if not isinstance(expected, dict) or 'exit_code' not in expected or set(expected) - {'exit_code', 'stdout_contains', 'stderr_contains', 'stdout_empty', 'stderr_empty'}:
            raise ValueError('Invalid assertions')
        if '--validate' in command or any(x.startswith('--validate=') for x in command):
            raise ValueError('Recursive validation prohibited')
        if not isinstance(test.get('timeout', 30), (int, float)) or test.get('timeout', 30) <= 0:
            raise ValueError('Invalid timeout')
    for test in tests:
        if not test.get('enabled', True):
            results.append({'id': test['id'], 'status': 'SKIP', 'required': test.get('required', True)})
            continue
        command = [values.get(x[1:-1], x) if x.startswith('{') and x.endswith('}') else x for x in test['command']]
        start = datetime.datetime.now().astimezone()
        try:
            proc = subprocess.run(command, capture_output=True, text=True,
                                  timeout=test.get('timeout', 30), check=False,
                                  cwd=values['repo'], shell=False)
            expected = test['expected']
            passed = proc.returncode == expected['exit_code']
            for channel in ('stdout', 'stderr'):
                actual = getattr(proc, channel)
                if channel + '_contains' in expected:
                    passed &= expected[channel + '_contains'] in actual
                if channel + '_empty' in expected:
                    passed &= (not actual) == expected[channel + '_empty']
            result = {'exit_code': proc.returncode, 'stdout': proc.stdout,
                      'stderr': proc.stderr, 'status': 'PASS' if passed else 'FAIL'}
        except (OSError, subprocess.TimeoutExpired) as exc:
            result = {'status': 'FAIL', 'error': str(exc)}
        result.update(id=test['id'], required=test.get('required', True),
                      elapsed=(datetime.datetime.now().astimezone()-start).total_seconds())
        results.append(result)
    print(json.dumps({'contract': data.get('contract'), 'results': results}, indent=2))
    return EXIT_FAILURE if any(x['required'] and x['status'] != 'PASS' for x in results) else EXIT_SUCCESS


def run_application(settings: dict[str, Any], output: Path, logger: logging.Logger) -> int:
    """
    Explanation:
        Write and display the reference message.

    Rationale:
        Demonstrate application workflow.

    Args:
        settings: Validated effective settings.
        output: Execution directory.
        logger: Configured diagnostic logger.

    Returns:
        Exit status.

    Raises:
        OSError: Cannot write result.

    Dependencies:
        pathlib, logging

    Side Effects:
        Writes result and logs.

    Example:
        run_application(settings, output, logger)
    """
    logger.info('Application started', extra={'verbosity': 2})
    message = settings['message']
    (output / 'result.txt').write_text(message + '\n', encoding='utf-8')
    print(json.dumps({'message': message}) if settings['format'] == 'json' else message)
    logger.info('Application completed', extra={'verbosity': 2})
    return EXIT_SUCCESS


def main() -> int:
    """
    Explanation:
        Orchestrate application execution.

    Rationale:
        Keep application boundary explicit.

    Args:
        None

    Returns:
        Process exit status.

    Raises:
        SystemExit: argparse informational or usage exit.

    Dependencies:
        Application functions

    Side Effects:
        Dispatches application or validation.

    Example:
        main()
    """
    args = build_parser().parse_args()
    try:
        if args.explain is not None:
            return explain(args.explain, args.format)
        if args.validate is not None:
            return validate_contract(args.validate)
        settings = initialize_variables(args)
        output = create_output(settings['output'])
        logger = configure_logging(output, settings['verbosity'], settings['log_verbosity'])
        return run_application(settings, output, logger)
    except (OSError, ValueError, ImportError, configparser.Error) as exc:
        print(f'Error: {exc}', file=sys.stderr)
        return EXIT_FAILURE


if __name__ == '__main__':
    sys.exit(main())
