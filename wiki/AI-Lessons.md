# AI Lessons Learned — Workday (Shortest Word Ladders)

This page captures what I learned while building, modernizing, and testing **Workday** with AI coding tools.

## Key Takeaways

- Pairing breadth-first search with AI-generated test cases verified shortest-path guarantees, disconnected words, and invalid inputs.
- Handling terminal encoding cleanly—escaping CLI output unsupported by `stdout`'s encoding—prevented crashes on non-UTF-8 consoles.
- Keeping the solver clean and well-tested made it easy to revisit and extend.

## Workflow Notes

- I keep verification automated (unit tests, linters, or offline checks) so AI-assisted changes are validated objectively rather than by eye.
- I review security-sensitive paths—credentials, proxy headers, serialization, and file I/O—explicitly before publishing a repository.
