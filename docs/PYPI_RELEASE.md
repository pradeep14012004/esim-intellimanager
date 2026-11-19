# Building and testing Python distributions

This project currently uses version `0.1.0` in `pyproject.toml`. The GitHub release
`v0.1.0` is a source-code release; it is not the same as a package upload to PyPI.

## Build locally

From the repository root, using Python 3.10 or later:

```bash
python -m pip install --upgrade build twine
python -m build
python -m twine check dist/*
```

The expected outputs are one `.whl` and one `.tar.gz` file under `dist/`.

## Upload to TestPyPI

TestPyPI is separate from production PyPI and requires its own account and API token.
Create an account at https://test.pypi.org/account/register/ and create a TestPyPI
API token. Keep the token private; do not put it in source control, issue comments,
or chat.

Upload the distributions:

```bash
python -m twine upload --repository testpypi dist/*
```

When prompted, use username `__token__` and paste the TestPyPI token as the password.
The password prompt is hidden.

## Install and smoke-test from TestPyPI

Use a clean virtual environment. Because TestPyPI is a separate index, use
`--no-deps` for this project (it has no runtime dependencies), and do not combine
TestPyPI with PyPI using `--extra-index-url`.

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

The compatibility command checks the actual local EDA tools and may return a non-zero
status when they are absent. That is expected on a machine without the four tools;
the package smoke test is the import, `--version`, and `profiles` commands.

## Production PyPI

Only after the TestPyPI install passes, confirm the distribution name is available on
production PyPI and publish the same, already-validated artifacts:

```bash
python -m twine upload dist/*
```

PyPI does not allow replacing an existing file for the same project version. If
`0.1.0` has already been uploaded, create a new version (for example `0.1.1`),
run the full CI/build checks again, and publish that new version instead.
