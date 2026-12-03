# Reference application

Writes a configurable message to a unique execution directory and STDOUT. See [SCRIPT.md](SCRIPT.md) for generated documentation and [repository README](../../README.md) for dependencies and setup.

From repository root:

```sh
python examples/reference/bin/reference.py --message hello --verbosity 2
python examples/reference/bin/reference.py --validate etc/pycontract.yml
```

Default configuration: `etc/config.cfg` relative to this application. Explicit `--config` replaces it; CLI overrides selected settings. `--output` selects a parent directory; each run creates a unique child. Results are in `result.txt`; persistent diagnostics in `reference.log`. Apache 2.0; support: wayne.kirk.schmidt@gmail.com.
