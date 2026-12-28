"""Deferred world mutation commands."""

from dataclasses import dataclass, field
from functools import singledispatchmethod
from typing import Any

from orbit.entities import EntityId
from orbit.world import World


@dataclass(frozen=True, slots=True)
class Command:
    """Base class for deferred world commands."""


@dataclass(frozen=True, slots=True)
class SpawnCommand(Command):
    """Defer spawning an entity with components."""

    components: tuple[Any]


@dataclass(frozen=True, slots=True)
class DespawnCommand(Command):
    """Defer despawning an entity."""

    entity: EntityId


@dataclass(frozen=True, slots=True)
class AddCommand(Command):
    """Defer adding a component to an entity."""

    entity: EntityId
    component: Any


@dataclass(frozen=True, slots=True)
class RemoveCommand(Command):
    """Defer removing a component from an entity."""

    entity: EntityId
    _type: type[Any]


@dataclass
class Commands:
    """Queue of deferred commands applied to a world."""

    _commands: list[Command] = field(default_factory=list)

    def spawn(self, *components: Any) -> None:
        """Queue spawning an entity.

        Args:
            *components: Components to attach to the new entity.

        """
        self._commands.append(SpawnCommand(components))

    def despawn(self, entity: EntityId) -> None:
        """Queue despawning an entity.

        Args:
            entity: Entity to despawn.

        """
        self._commands.append(DespawnCommand(entity))

    def add(self, entity: EntityId, component: Any) -> None:
        """Queue adding a component to an entity.

        Args:
            entity: Entity to attach to.
            component: Component instance to store.

        """
        self._commands.append(AddCommand(entity, component))

    def remove(self, entity: EntityId, type_: type[Any]) -> None:
        """Queue removing a component from an entity.

        Args:
            entity: Entity to detach from.
            type_: Component type to remove.

        """
        self._commands.append(RemoveCommand(entity, type_))

    def apply(self, world: World) -> None:
        """Apply all queued commands to a world.

        Args:
            world: World to mutate.

        """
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
        world.components.get(type(command.component)).add(command.entity, command.component)

    @_apply_single.register
    def _(self, command: RemoveCommand, world: World) -> None:
        world.components.get(command._type).remove(command.entity)
