# Futoshiki Blitz: Fastest Inequality Grid Solver

![make.fun](https://img.shields.io/badge/make.fun-bounty-7c3aed)
![Python](https://img.shields.io/badge/python-3-stdlib_only-3776ab)
![License: MIT](https://img.shields.io/badge/license-MIT-green)

Entry for the make.fun bounty **Futoshiki Blitz: Fastest Inequality Grid Solver**:
https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989

Bitmask-domain Futoshiki solver. Queue-driven propagation removes singletons
from rows and columns and pushes inequality bounds through empty cells;
hidden singles are assigned in rows and columns that changed since their last
scan. Branching picks the first cell with the fewest values left and tries
values from the end its inequalities point to.

## Run

```sh
python3 -P -s main.py
# reads the batch from $MAKEFUN_INPUT_DIR (default /input),
# writes solved grids to $MAKEFUN_OUTPUT_DIR (default /output)
```
