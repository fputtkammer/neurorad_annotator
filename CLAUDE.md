# CLAUDE.md

## Code style

- **Keep the code a simple as possble.** Do not introduce an styling only implement the required functionalities.
- **Use as few functions as possible.** If a function is only called once, inline its body
  where it is called. Keep a separate function only when it is called from several places
  or imported by another module.
- **Use pandas for CSV files.** Read them with `read_csv` and write them with `DataFrame.to_csv(..., index=False)`,
  not the `csv` module.

## Commits

- Conventional prefixes with a short lowercase summary: `feat: ...`, `fix: ...`, `refactor: ...`.
