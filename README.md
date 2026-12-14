# Workday: shortest word ladders

Workday finds a shortest route between two words by changing exactly one
character at a time. Every word on the route, including both endpoints, must
appear in the supplied dictionary.

## Run it

Workday needs Python 3.10 or newer and has no third-party runtime dependencies.
The `.python-version` file pins Python 3.15 for local version managers.
From a copy of this repository, use the sample dictionary to try it without
installing anything:

```console
$ python3 src/wordpaths.py resources/test.txt cat dog
cat -> cot -> cog -> dog
```

To install the command in a virtual environment:

```sh
python3 -m venv .venv
source .venv/bin/activate       # Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install .
workday --help
workday resources/test.txt cat dog
```

`python -m workday` is equivalent to the installed command. The argument
order is `DICTIONARY START END`. Relative dictionary paths are resolved from
your current directory. You can supply your own file, or use
`/usr/share/dict/words` if your system has it.

## Dictionary and output

Use a text file with one word per line. UTF-8 is the default (with or without a
BOM). For older Latin-1 dictionaries, pass `--encoding latin-1`. Blank lines,
surrounding whitespace and duplicate entries are ignored.
Matching is case-sensitive. A substitution changes one Unicode code point;
the solver does not fold case or normalize Unicode.

| Exit status | Meaning |
| --- | --- |
| `0` | Success: one shortest ladder is printed to stdout. Identical valid endpoints give a one-word ladder. `--help` also exits successfully. |
| `1` | Both endpoints exist, but no ladder is possible (including when their lengths differ). A no-path message is printed to stdout. |
| `2` | The arguments or dictionary are invalid, or an endpoint is missing. The diagnostic goes to stderr. |

If stdout cannot encode a character, Workday prints a backslash escape for it
(for example, `\xe9` for `é`). Use `--verbose` to log dictionary-loading
details to stderr without mixing them into the solver output.

## How it works

The solver groups words of the relevant length by what remains when a
character at a specific position is removed. Words in one group are neighbors.
Breadth-first search expands these groups in order of distance from the start,
records each word's predecessor on first visit, and reconstructs the route
from those records. If more than one shortest route exists, traversal order
selects a deterministic result. The dictionary is reread for each command;
there is no persisted graph or cache to load or update.

The package also exposes `load_dictionary(path, encoding="utf-8")` and
`find_ladder(words, start, end)`. The latter returns a list of words or
`None` if no route exists, and raises `ValueError` for missing endpoints.

## Development

From the repository root, in the activated environment:

```sh
python -m pip install '.[dev]'
python -m ruff check .
python -m unittest discover -v
```

GitHub Actions runs lint, the tests, and an installed-command smoke test on
Python 3.10 and 3.15.

## Documentation

- [Wiki seed pages](wiki/Home.md) in this repository (to be published to the GitHub wiki)
- [Contributing](CONTRIBUTING.md)
- [Security policy](SECURITY.md)
- [Code of conduct](CODE_OF_CONDUCT.md)

## Licence

MIT — see [LICENSE](LICENSE).
