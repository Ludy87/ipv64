# Contributing to IPv64 Integration

Thank you for taking the time to contribute!

## Development setup

- Use **Python 3.14.10** or **Python 3.15**. Install the compatibility dependencies from [pyproject.toml](pyproject.toml):
  ```bash
  python -m pip install --only-binary=:all: --no-binary=pyric homeassistant==2026.12.3
  ```
- Install `pre-commit` and its hooks:
  ```bash
  pip install pre-commit
  pre-commit install
  ```
- Run all checks before committing:
  ```bash
  pre-commit run --all-files
  ```

## Pull requests

1. Fork the repository and create a new branch for your work.
2. Commit your changes with clear messages.
3. Push the branch and open a pull request against the `main` branch.
4. Ensure the pre-commit checks pass before requesting a review.

## Questions

- Open an [issue](https://github.com/Ludy87/ipv64/issues) to report bugs or propose features.
- Start a [discussion](https://github.com/Ludy87/ipv64/discussions) if you have questions or need help.
