"""Dictionary loading and shortest-path search."""

from collections import defaultdict, deque
from collections.abc import Iterable, Iterator
from pathlib import Path
from typing import Literal

Pattern = tuple[int, str, str]
DictionaryEncoding = Literal["utf-8", "latin-1"]


def load_dictionary(
    path: str | Path, *, encoding: DictionaryEncoding = "utf-8"
) -> set[str]:
    """Read nonempty, stripped dictionary lines, ignoring duplicates."""
    with Path(path).open(encoding="utf-8-sig" if encoding == "utf-8" else encoding) as stream:
        return {word for line in stream if (word := line.strip())}


def _patterns(word: str) -> Iterator[Pattern]:
    for index in range(len(word)):
        yield index, word[:index], word[index + 1 :]


def find_ladder(words: Iterable[str], start: str, end: str) -> list[str] | None:
    """Return one shortest ladder, or None if no ladder exists.

    Raise ValueError if either endpoint is missing from the dictionary.
    """
    dictionary = set(words)
    for endpoint in (start, end):
        if endpoint not in dictionary:
            raise ValueError(f"{endpoint!r} is not in the dictionary")

    if start == end:
        return [start]
    if len(start) != len(end):
        return None

    neighbors: dict[Pattern, list[str]] = defaultdict(list)
    for word in sorted(word for word in dictionary if len(word) == len(start)):
        for pattern in _patterns(word):
            neighbors[pattern].append(word)

    parents: dict[str, str | None] = {start: None}
    queue = deque([start])
    while queue:
        current = queue.popleft()
        if current == end:
            return _reconstruct(parents, end)
        for pattern in _patterns(current):
            # The first expansion of this bucket already discovers every unseen neighbor.
            for word in neighbors.pop(pattern, None) or ():
                if word not in parents:
                    parents[word] = current
                    queue.append(word)
    return None


def _reconstruct(parents: dict[str, str | None], end: str) -> list[str]:
    route = []
    current: str | None = end
    while current is not None:
        route.append(current)
        current = parents[current]
    return route[::-1]
