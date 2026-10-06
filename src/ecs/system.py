from typing import Protocol

from ecs.commands import Commands


class System[C](Protocol):
    def execute(self, dt: float, commands: Commands, context: C) -> None: ...
