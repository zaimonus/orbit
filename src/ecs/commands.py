from dataclasses import dataclass, field
from functools import singledispatchmethod
from typing import Any

from ecs.entities import EntityId
from ecs.world import World


@dataclass(frozen=True, slots=True)
class Command:
    pass


@dataclass(frozen=True, slots=True)
class SpawnCommand(Command):
    components: tuple[Any]


@dataclass(frozen=True, slots=True)
class DespawnCommand(Command):
    entity: EntityId


@dataclass(frozen=True, slots=True)
class AddCommand(Command):
    entity: EntityId
    component: Any


@dataclass(frozen=True, slots=True)
class RemoveCommand(Command):
    entity: EntityId
    _type: type[Any]


@dataclass
class Commands:
    _commands: list[Command] = field(default_factory=list)

    def spawn(self, *components: Any) -> None:
        self._commands.append(SpawnCommand(components))

    def despawn(self, entity: EntityId) -> None:
        self._commands.append(DespawnCommand(entity))

    def add(self, entity: EntityId, component: Any) -> None:
        self._commands.append(AddCommand(entity, component))

    def remove(self, entity: EntityId, type_: type[Any]) -> None:
        self._commands.append(RemoveCommand(entity, type_))

    def apply(self, world: World) -> None:
        for command in self._commands:
            self._apply_single(command, world)

    @singledispatchmethod
    def _apply_single(self, command: Command, world: World) -> None:
        raise NotImplementedError

    @_apply_single.register
    def _(self, command: SpawnCommand, world: World) -> None:
        world.spawn(*command.components)

    @_apply_single.register
    def _(self, command: DespawnCommand, world: World) -> None:
        world.despawn(command.entity)

    @_apply_single.register
    def _(self, command: AddCommand, world: World) -> None:
        world.components.get(type(command.component)).add(
            command.entity, command.component
        )

    @_apply_single.register
    def _(self, command: RemoveCommand, world: World) -> None:
        world.components.get(command._type).remove(command.entity)
