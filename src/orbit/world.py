"""World container for entities and components."""

from dataclasses import dataclass, field
from typing import Any
from uuid import uuid7

from orbit.components import ComponentStoreRegistry
from orbit.entities import EntityId
from orbit.query import Query, View


@dataclass
class World:
    """Container for entities and their components."""

    _entities: list[EntityId] = field(default_factory=list)
    components: ComponentStoreRegistry = field(default_factory=ComponentStoreRegistry)

    def spawn[*Ts](self, *components: *Ts) -> EntityId:
        """Spawn a new entity with components.

        Args:
            *components: Components to attach to the new entity.

        Returns:
            Id of the newly spawned entity.

        """
        entity = uuid7()
        self._entities.append(entity)
        for component in components:
            self.add(entity, component)
        return entity

    def despawn(self, entity: EntityId) -> None:
        """Despawn an entity and remove its components.

        Args:
            entity: Entity to despawn.

        """
        for store in self.components.stores():
            if store.contains(entity):
                store.remove(entity)
        self._entities.remove(entity)

    def exists(self, entity: EntityId) -> bool:
        """Check whether an entity exists.

        Args:
            entity: Entity to check.

        Returns:
            True when the entity is in the world.

        """
        return entity in self._entities

    def has(self, entity: EntityId, component: Any) -> bool:
        """Check whether an entity has a component type.

        Args:
            entity: Entity to check.
            component: Component instance whose type is checked.

        Returns:
            True when the entity has a component of the given type.

        """
        return self.components.get(type(component)).contains(entity)

    def add(self, entity: EntityId, component: Any) -> None:
        """Add a component to an entity.

        Args:
            entity: Entity to attach to.
            component: Component instance to store.

        """
        self.components.get(type(component)).add(entity, component)

    def remove(self, entity: EntityId, _type: type[Any]) -> None:
        """Remove a component type from an entity.

        Args:
            entity: Entity to detach from.
            _type: Component type to remove.

        """
        self.components.get(_type).remove(entity)

    def query[V: View](self, view_type: type[V]) -> Query[V]:
        """Create a query for entities matching a view.

        Args:
            view_type: Dataclass view declaring the required component fields.

        Returns:
            Query yielding views of matching entities.

        """
        return Query(self, view_type)
