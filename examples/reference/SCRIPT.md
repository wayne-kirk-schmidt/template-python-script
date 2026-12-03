# Application
Explanation:

    Reference application demonstrating the engineering contract.

Usage:
    $ python  reference [ options ]

Style:
    Google Python Style Guide:
    http://google.github.io/styleguide/pyguide.html

    @name           reference
    @version        1.0.0
    @author-name    Wayne Schmidt
    @author-email   wayne.kirk.schmidt@gmail.com
    @license-name   Apache
    @license-url    https://www.apache.org/licenses/LICENSE-2.0

## build_parser
`build_parser() -> 'argparse.ArgumentParser'`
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

## configure_logging
`configure_logging(output: 'Path', console: 'int', persistent: 'int') -> 'logging.Logger'`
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

## create_output
`create_output(root: 'Path | None') -> 'Path'`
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

## explain
`explain(target: 'str', output_format: 'str | None') -> 'int'`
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

## initialize_variables
`initialize_variables(args: 'argparse.Namespace') -> 'dict[str, Any]'`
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

## load_config
`load_config(path: 'Path | None') -> 'dict[str, Any]'`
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

## main
`main() -> 'int'`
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

## run_application
`run_application(settings: 'dict[str, Any]', output: 'Path', logger: 'logging.Logger') -> 'int'`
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

## validate_contract
`validate_contract(path: 'Path') -> 'int'`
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
