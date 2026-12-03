# Python Engineering Template

A reusable, monolithic Python application starter: self-documenting, configurable, observable and self-validating. Build for Change.

## Getting started

From the repository root, with Python 3.11 or newer:

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python examples/reference/bin/reference.py --help
python examples/reference/bin/reference.py --explain all
python examples/reference/bin/reference.py --validate etc/pycontract.yml
```

On Windows PowerShell activate with `.venv\Scripts\Activate.ps1`. Runtime-only installations use `requirements.txt`. Tool pins are proposed bootstrap versions, not a verified lockfile.

## Included content

| Artifact | Purpose |
|---|---|
| [Engineering contract](pythoncontract.md) | C01–C09 requirements |
| [Script template](templates/pythontemplate.py) | Monolithic starter with substitution markers |
| [Function template](templates/pythonfunction.template) | Typed, documented functions |
| [README template](templates/README.template.md) | Application documentation |
| [QA contract](etc/pycontract.yml) | Command-driven acceptance tests |
| [Reference application](examples/reference/README.md) | Working example |
| [Validation evidence](validation/README.md) | Actual bootstrap results and gaps |

## Features

- [x] Help, explanation and version discovery
- [x] CFG and YAML configuration
- [x] Separate console and persistent diagnostics
- [x] Typed function documentation
- [x] YAML-driven command validation
- [ ] Full static-analysis and coverage acceptance (pending)
- [ ] vid2book migration (next phase)

## Create an application

* Copy the script template into `<application>/bin/<application>.py`
* Copy the configuration into `etc/config.cfg`, and the README template into the application root.
* Replace every `%%%TPL:Name%%%` marker.
* Adapt the reference-specific `--message`, settings and `run_application` implementation.
* Use the function template for additional functions before `main`.
* Copy and adapt the QA contract (including repository-relative test commands).
* Generate `SCRIPT.md` with `python bin/<application>.py --explain all > SCRIPT.md`.
* Review and execute only trusted QA contracts: they run commands with your account privileges.
* Run validation from the repository root.

The validator currently resolves the working directory as the parent of the contract directory.

## Publish to GitHub

Create an empty repository, then from this directory run:

```sh
git init -b main
git add .
git commit -m "Bootstrap Python engineering template"
git remote add origin <your-repository-url>
git push -u origin main
```

Enable GitHub's Template repository setting if desired. No remote repository has been created by this delivery.

## License

Copyright 2026 Wayne Kirk Schmidt. [Apache 2.0](LICENSE). [LinkedIn](https://www.linkedin.com/in/waynekirkschmidt).

## Support

Contact wayne.kirk.schmidt@gmail.com for best-effort support.
