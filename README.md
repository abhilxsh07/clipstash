# clipstash

A small command-line tool for saving commands and code snippets. Add a title and
tags, then search for them when you need them again.

[![CI](https://github.com/abhilxsh07/clipstash/actions/workflows/ci.yml/badge.svg)](https://github.com/abhilxsh07/clipstash/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## Install

Requires Python 3.10 or later. From the project directory:

```bash
pip install -e .
```

Snippets are saved to `clipstash_snippets.json` in the directory where you run
the command. Run commands from the same directory to use the same collection.

## Usage

```bash
clipstash add "git reset --soft HEAD~1" -t "undo last commit" -g git
clipstash list
clipstash list --tag git
clipstash search "git reset"
clipstash show 1
```

Search matches titles, content, and tags, ignoring case. Repeat `-g` to add
more than one tag.

Copy a saved snippet or save what's on your clipboard:

```bash
clipstash copy 1
clipstash paste -t "from clipboard" -g python
```

Clipboard commands need a working system clipboard. If copying fails,
clipstash prints the snippet so you can copy it manually.

Delete a snippet or move snippets between collections:

```bash
clipstash delete 1
clipstash export my_snippets.json
clipstash import shared_snippets.json
```

Imports add snippets to the current collection with new IDs. Use
`clipstash --help` or `clipstash <command> --help` for the full options.

## Development

```bash
git clone https://github.com/abhilxsh07/clipstash.git
cd clipstash
pip install -e ".[dev]"
pytest -v
ruff check src/ tests/
```

## License

[MIT](LICENSE)
