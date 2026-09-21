from collections.abc import Iterable
from dataclasses import dataclass, field
from typing import Any

from ecs.entities import EntityId


@dataclass(frozen=True, slots=True)
class ComponentStore[T]:
    _components: dict[EntityId, T] = field(default_factory=dict)

    def get(self, entity: EntityId) -> T:
        return self._components[entity]

    def add(self, entity: EntityId, component: T) -> None:
        self._components[entity] = component

    def remove(self, entity: EntityId) -> T:
        return self._components.pop(entity)

    def contains(self, entity: EntityId) -> bool:
        return entity in self._components

    def entities(self) -> Iterable[EntityId]:
        return self._components.keys()

    def values(self) -> Iterable[T]:
        return self._components.values()

    def items(self) -> Iterable[tuple[EntityId, T]]:
        return self._components.items()

    def __len__(self) -> int:
        return len(self._components)


@dataclass(frozen=True, slots=True)
class ComponentStoreRegistry:
    _stores: dict[type[Any], ComponentStore[Any]] = field(default_factory=dict)

    def get[T](self, _type: type[T]) -> ComponentStore[T]:
        return self._stores.setdefault(_type, ComponentStore[T]())

    def has[T](self, entity: EntityId, _type: type[T]) -> bool:
        return self.get(_type).contains(entity)

    def stores(self) -> Iterable[ComponentStore[Any]]:
        return self._stores.values()
