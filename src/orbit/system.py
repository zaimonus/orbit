"""System protocol for executable ECS logic."""

from typing import Protocol

from orbit.commands import Commands


class System[C](Protocol):
    """Protocol for systems that operate on the world each tick."""

    def execute(self, dt: float, commands: Commands, context: C) -> None:
        """Execute the system logic.

        Args:
            dt: Delta time since the last execution.
            commands: Queue for deferring world mutations.
            context: External context shared with the system.

        """
        ...
