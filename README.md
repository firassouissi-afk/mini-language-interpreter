# Mini Language Interpreter

A safe teaching interpreter for a small Python-like language with variables, arithmetic, conditionals, loops, and a REPL.

## Features

- Integer arithmetic and comparisons
- Variable assignment and `print(...)`
- `if`/`else` and bounded `while` loops
- No Python `eval` or arbitrary function execution

## Tech stack

Python 3.10+ standard library.

## Installation

```console
python -m pip install -r requirements.txt
```

## Usage

```console
python main.py
python main.py example.mini
```

Example:

```text
x = 2 + 3
while x < 8:
    x = x + 1
print(x)
```

The program prints `8`. Loops share a 10,000-statement execution budget to stop runaway scripts.

## How it works

The standard parser creates a syntax tree; a strict evaluator executes only supported node types. A statement budget prevents runaway loops.

## Project structure

```text
17-mini-language-interpreter/
├── main.py
└── tests/
    └── test_interpreter.py
```

## Running the tests

```console
python -m pytest
```

## Possible improvements

- Add functions and string values
- Add a separate tokenizer and diagnostic source locations

## License (MIT)

See [LICENSE](LICENSE).
