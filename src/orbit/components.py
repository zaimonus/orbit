"""Component storage for entities."""

from collections.abc import Iterable
from dataclasses import dataclass, field
from typing import Any

from orbit.entities import EntityId


@dataclass(frozen=True, slots=True)
class ComponentStore[T]:
    """Typed store mapping entities to components of type `T`."""

    _components: dict[EntityId, T] = field(default_factory=dict)

    def get(self, entity: EntityId) -> T:
        """Get the component for an entity.

        Args:
            entity: Entity to look up.

        Returns:
            Component attached to the entity.

        """
        return self._components[entity]

    def add(self, entity: EntityId, component: T) -> None:
        """Add a component to an entity.

        Args:
            entity: Entity to attach to.
            component: Component instance to store.

        """
        self._components[entity] = component

    def remove(self, entity: EntityId) -> T:
        """Remove the component from an entity.

        Args:
            entity: Entity to detach from.

        Returns:
            Component that was attached to the entity.

        """
        return self._components.pop(entity)

    def contains(self, entity: EntityId) -> bool:
        """Check whether an entity has a component.

        Args:
            entity: Entity to check.

        Returns:
            True when the entity has a component in this store.

        """
        return entity in self._components

    def entities(self) -> Iterable[EntityId]:
        """Iterate over entities with a component.

        Returns:
            Iterable of entity ids in this store.

        """
        return self._components.keys()

    def values(self) -> Iterable[T]:
        """Iterate over stored components.

        Returns:
            Iterable of components in this store.

        """
        return self._components.values()

    def items(self) -> Iterable[tuple[EntityId, T]]:
        """Iterate over entity-component pairs.

        Returns:
            Iterable of entity id and component pairs.

        """
        return self._components.items()

    def __len__(self) -> int:
        """Return the number of stored components.

        Returns:
            Number of entity-component pairs in this store.

        """
        return len(self._components)


@dataclass(frozen=True, slots=True)
class ComponentStoreRegistry:
    """Registry of component stores keyed by component type."""

    _stores: dict[type[Any], ComponentStore[Any]] = field(default_factory=dict)

    def get[T](self, _type: type[T]) -> ComponentStore[T]:
        """Get the store for a component type, creating it if needed.

        Args:
            _type: Component type to look up.

        Returns:
            Store for the given component type.

        """
        return self._stores.setdefault(_type, ComponentStore[T]())

    def has[T](self, entity: EntityId, _type: type[T]) -> bool:
        """Check whether an entity has a component of a type.

        Args:
            entity: Entity to check.
            _type: Component type to look up.

        Returns:
            True when the entity has a component of the given type.

        """
        return self.get(_type).contains(entity)

    def stores(self) -> Iterable[ComponentStore[Any]]:
        """Iterate over all component stores.

        Returns:
            Iterable of registered component stores.

        """
        return self._stores.values()
