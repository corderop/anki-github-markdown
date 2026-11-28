# 👥 Contributing

We are fully open to having new contributors. If you have found a bug, please consider opening an issue. Also, please open a pull request if you want to submit any changes. We will be happy to review it.

---

1. [Development setup](#development-setup)
2. [Environment setup](#environment-setup)
3. [Commit naming](#commit-naming)

---

## Development setup

We have created a bash file to set up your development environment to make the process easier. After running it, you will find the addon installed in Anki. Please consider the following requirements before running the script:

- Disable/Uninstall any other version of the addon you have installed in Anki.
- Modify `ANKI_ADDONS_FOLDER` in the script to point to your Anki addons folder if it is not the default one.

The script has four main behaviors:

- **Install the addon in Anki**. It will vendor the dependencies (see [Dependencies](#dependencies)) and create a symlink from the src folder to the Anki addons folder. Any change in your code will be reflected automatically in the addon in Anki.

  ```bash
  ./development.sh
  ```

- If you run with the following flag, it will delete the development folder in Anki.

  ```bash
  ./development.sh --delete
  ```

- **Vendor the dependencies** without touching Anki.

  ```bash
  ./development.sh --vendor
  ```

- **Package the addon**. It vendors the dependencies and builds `anki-github-markdown.ankiaddon`, the file to install in Anki or upload to AnkiWeb.

  ```bash
  ./development.sh --package
  ```

### Dependencies

Anki can't install Python packages, so the addon ships its runtime dependencies (the `vendor` group in `pyproject.toml`) inside `src/markdown/converter/markdown_it_py/lib`. [`scripts/vendor.py`](scripts/vendor.py) installs there the exact versions pinned in `uv.lock` and rewrites their imports to be relative, so the addon always runs its own copy and never one installed by Anki or another addon. The folder is ignored by git and created automatically by `uv run pytest` and `./development.sh`. It's rebuilt only when `uv.lock` or the script change.

Runtime dependencies must be pure Python and support Python 3.9, the version bundled with older Anki releases. They aren't installed in the virtual environment, so always import them from `lib` (e.g. `from .lib.markdown_it import MarkdownIt`). To add or update one, use `uv add --group vendor <package>`.

## Environment setup

1. Install python dependencies. We use [uv](https://docs.astral.sh/uv/) to manage Python and dependencies, so make sure you have it [installed](https://docs.astral.sh/uv/getting-started/installation/). The following command creates a virtual environment in `.venv` with Python 3.10 and installs the dependencies from `uv.lock`. Addon runtime dependencies are handled differently, see [Dependencies](#dependencies).

   ```bash
   uv sync
   ```

   To add or update a development dependency, use `uv add --dev <package>`, which updates both `pyproject.toml` and `uv.lock`.

   > [!WARNING]
   > Developing on Windows is currently not supported. On Windows, `aqt` depends on `winrt`, which has no wheels for Python 3.10, so the dependencies cannot be installed there. Please use Linux or macOS (or WSL on Windows) for development.

2. Install pre-commit. It will create a git hook to run the linter before each commit. So we won't merge any PR with failing linting.

   ```bash
   uv run pre-commit install
   ```

3. Run the tests. For this, we use `pytest`. Please, make sure tests pass before submitting a PR.

   ```bash
   uv run pytest
   ```

## Commit naming

For the commit messages, we follow the [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/) specification.
