from dataclasses import dataclass
from typing import Protocol

from ecs.commands import Commands


@dataclass
class SystemContext:
    commands: Commands
    dt: float


class System(Protocol):
    def execute(self, context: SystemContext) -> None: ...
