from collections.abc import Iterator
from dataclasses import dataclass, field
from typing import Any
from uuid import uuid7

from ecs.components import ComponentStoreRegistry
from ecs.entities import EntityId


@dataclass
class World:
    _entities: list[EntityId] = field(default_factory=list)
    components: ComponentStoreRegistry = field(default_factory=ComponentStoreRegistry)

    def spawn[*Ts](self, *components: *Ts) -> EntityId:
        entity = uuid7()
        self._entities.append(entity)
        for component in components:
            self.add(entity, component)
        return entity

    def despawn(self, entity: EntityId) -> None:
        for store in self.components.stores():
            if store.contains(entity):
                store.remove(entity)
        self._entities.remove(entity)

    def exists(self, entity: EntityId) -> bool:
        return entity in self._entities

    def has(self, entity: EntityId, component: Any) -> bool:
        return self.components.get(type(component)).contains(entity)

    def add(self, entity: EntityId, component: Any) -> None:
        self.components.get(type(component)).add(entity, component)

    def remove(self, entity: EntityId, _type: type[Any]) -> None:
        self.components.get(_type).remove(entity)

    def query(
        self, *types: type[object]
    ) -> Iterator[tuple[EntityId, *tuple[Any, ...]]]:
        stores = [self.components.get(component_type) for component_type in types]

        primary_store = min(stores, key=lambda store: len(store._components))

        for entity in primary_store._components:
            components: list[Any] = []
            matches = True

            for store in stores:
                component: Any = store.get(entity)

                if component is None:
                    matches = False
                    break

                components.append(component)

            if matches:
                yield (entity, *components)
