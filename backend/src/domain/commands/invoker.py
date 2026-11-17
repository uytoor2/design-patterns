from uuid import UUID
from domain.actuators.ports import ActuatorPort
from domain.commands.base import Command
from domain.commands.pump import StartPumpCommand, StopPumpCommand
from domain.commands.light import SetLightLevelCommand


COMMAND_REGISTRY: dict[str, type[Command]] = {
    StartPumpCommand.command_type: StartPumpCommand,
    StopPumpCommand.command_type: StopPumpCommand,
    SetLightLevelCommand.command_type: SetLightLevelCommand,
}


def command_for(command_type: str, device_id: UUID, payload: dict | None = None) -> Command:
    cmd_cls = COMMAND_REGISTRY.get(command_type)
    if not cmd_cls:
        valid = ", ".join(COMMAND_REGISTRY.keys())
        raise ValueError(f"Unknown command_type '{command_type}'. Valid types: {valid}")
    return cmd_cls(device_id=device_id, payload=payload)


class CommandInvoker:
    def run(self, command: Command, port: ActuatorPort) -> None:
        command.execute(port)