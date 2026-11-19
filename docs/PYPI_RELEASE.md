# Building and publishing Python distributions

This project currently uses version `0.1.0` in `pyproject.toml`. The GitHub release
`v0.1.0` is a source-code release; the PyPI distribution is published separately.

## Current publication status

- [Production PyPI: esim-intellimanager 0.1.0](https://pypi.org/project/esim-intellimanager/0.1.0/) — the wheel and source distribution upload completed successfully through Twine.
- [TestPyPI: esim-intellimanager 0.1.0](https://test.pypi.org/project/esim-intellimanager/0.1.0/) — both distributions were uploaded and the wheel was installed in a clean virtual environment.
- Production PyPI installation should be verified independently in a clean virtual environment. A successful upload confirms that PyPI accepted the distributions; it is not a substitute for an install smoke test.

## Build locally

From the repository root, using Python 3.10 or later:

```bash
python -m pip install --upgrade build twine
rm -rf build dist
python -m build
python -m twine check dist/*
```

The expected outputs are one `.whl` and one `.tar.gz` file under `dist/`. Check that both files carry the intended version before uploading.

## Upload to TestPyPI

TestPyPI is separate from production PyPI and requires its own account and API token.
Create an account at https://test.pypi.org/account/register/ and create a TestPyPI
API token. Keep the token private; do not put it in source control, issue comments,
CI logs, or chat.

Upload the distributions:

```bash
python -m twine upload --repository testpypi dist/*
```

At the prompt, use username `__token__` and paste the TestPyPI API token as the password.
The password prompt is hidden.

## Install and smoke-test from TestPyPI

Use a clean virtual environment. Because this project has no runtime dependencies, use
`--no-deps` for the isolated TestPyPI installation. Do not combine TestPyPI with PyPI
using `--extra-index-url`.

macOS / Linux:

```bash
python3 -m venv .venv-testpypi
source .venv-testpypi/bin/activate
python -m pip install --upgrade pip
python -m pip install --index-url https://test.pypi.org/simple/ --no-deps --only-binary=:all: esim-intellimanager==0.1.0
esim-manager --version
esim-manager profiles
esim-manager compat --profile bundled:esim-prototype
```

Windows PowerShell:

```powershell
py -m venv .venv-testpypi
.venv-testpypi\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install --index-url https://test.pypi.org/simple/ --no-deps --only-binary=:all: esim-intellimanager==0.1.0
esim-manager --version
esim-manager profiles
esim-manager compat --profile bundled:esim-prototype
```

The compatibility command checks actual local EDA tools and may return non-zero when
they are absent. That is expected on a machine without all four tools. The package
smoke test itself is the installation plus the `--version` and `profiles` commands.

## Production PyPI publication

The `0.1.0` release is already published. For a future version, first increment the
version in `pyproject.toml`, commit and test that version, build fresh distributions,
and validate both files:

```bash
python -m build
python -m twine check dist/*
```

Create a production PyPI account and API token at https://pypi.org/manage/account/#api-tokens.
For a first upload to a project that does not yet exist under the account, an account-wide
token may be required. Keep the token private.

Upload the new version:

```bash
python -m twine upload --repository pypi dist/*
```

At the prompt, use username `__token__` if Twine asks for a username, and paste the
production PyPI token as the password. Never put the token directly in a command,
repository, issue, CI log, or chat.

PyPI does not allow replacing an existing file for the same project version. Do not
attempt to re-upload an existing version; publish a new version instead. After upload,
install that exact version from production PyPI in a clean virtual environment and
verify the CLI entry point and bundled profiles.
