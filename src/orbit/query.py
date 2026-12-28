"""Query types for iterating over entities and their components."""

from collections.abc import Iterator

from orbit.entities import EntityId

type Query[*Ts] = Iterator[tuple[EntityId, *Ts]]
