# Hacking

This project uses `uv` to manage dependencies and run scripts. A `Makefile` is provided to simplify the development workflow.

## Installation

To install development dependencies, run:

```sh
make install
```

## Running the Linter

This project uses `flake8` for linting. To run it:

```sh
make lint
```

Note: This will also format the code before linting.

## Running the Formatter

This project uses `black` for formatting. To run it:

```sh
make format
```
