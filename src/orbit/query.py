"""Query types for iterating over entities and their components."""

from collections.abc import Iterator
from dataclasses import dataclass, fields, is_dataclass, replace
from typing import TYPE_CHECKING, Self, get_type_hints

from orbit.entities import EntityId

if TYPE_CHECKING:
    from orbit.world import World


@dataclass(slots=True)
class View:
    """Base class for query views."""

    entity: EntityId

    def copy(self) -> Self:
        """Create an independent copy of the view.

        Returns:
            New view with the same entity and component references.

        """
        return replace(self)


class Query[V: View]:
    """Iterate over entities matching a view's component types."""

    def __init__(self, world: World, view_type: type[V]) -> None:
        """Create a query for a view type.

        Args:
            world: World to query.
            view_type: Dataclass view declaring the required component fields.

        """
        if not (isinstance(view_type, type) and issubclass(view_type, View)):
            raise TypeError("view_type must be a subclass of View.")  # noqa: TRY003

        if not is_dataclass(view_type):
            raise TypeError("view_type must be a dataclass.")  # noqa: TRY003

        hints = get_type_hints(view_type)
        component_fields = tuple(field for field in fields(view_type) if field.name != "entity")

        if not component_fields:
            raise TypeError(  # noqa: TRY003
                f"{view_type.__name__} must declare at least one component."
            )

        self._world = world
        self._view_type = view_type
        self._field_names = tuple(field.name for field in component_fields)
        self._component_types = tuple(hints[name] for name in self._field_names)

    def __iter__(self) -> Iterator[V]:
        """Iterate over matching entities, reusing one view instance.

        Yields:
            Reused view with the current entity's components.

        """
        stores = [
            self._world.components.get(component_type) for component_type in self._component_types
        ]
        primary = min(stores, key=len)
        others = tuple(store for store in stores if store is not primary)
        view = self._view_type.__new__(self._view_type)

        for entity in primary.entities():
            if not all(store.contains(entity) for store in others):
                continue

            view.entity = entity
            for name, store in zip(self._field_names, stores, strict=True):
                setattr(view, name, store.get(entity))

            yield view

    def to_list(self) -> list[V]:
        """Materialize matching entities into independent view copies.

        Returns:
            List of view copies, one per matching entity.

        """
        return [view.copy() for view in self]
