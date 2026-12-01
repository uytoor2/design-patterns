import asyncio
from domain.events.bus import EventBus
from domain.events.events import ReadingCreated, AlertCreated, ActuatorStateChanged
from application.realtime.connection_manager import ConnectionManager


class WebSocketEventSubscriber:
    def __init__(self, manager: ConnectionManager, loop: asyncio.AbstractEventLoop | None = None) -> None:
        self._manager = manager
        self._loop = loop

    def _dispatch(self, envelope: dict) -> None:
        try:
            running_loop = asyncio.get_running_loop()
            running_loop.create_task(self._manager.broadcast(envelope))
        except RuntimeError:
            if self._loop and self._loop.is_running():
                asyncio.run_coroutine_threadsafe(self._manager.broadcast(envelope), self._loop)

    def on_reading_created(self, event: ReadingCreated) -> None:
        payload: dict = {
            "device_id": str(event.device_id) if event.device_id else None,
            "value": event.value,
            "unit": event.unit,
            "source": event.source,
            "recorded_at": event.recorded_at.isoformat(),
        }
        if event.zone_id is not None:
            payload["zone_id"] = str(event.zone_id)
        if event.location_id is not None:
            payload["location_id"] = str(event.location_id)

        self._dispatch({"type": "reading.created", "payload": payload})

    def on_alert_created(self, event: AlertCreated) -> None:
        payload: dict = {
            "id": str(event.alert_id),
            "severity": event.severity,
            "message": event.message,
            "event_type": event.event_type,
            "status": event.status,
            "created_at": event.created_at.isoformat(),
        }
        if event.zone_id is not None:
            payload["zone_id"] = str(event.zone_id)
        if event.location_id is not None:
            payload["location_id"] = str(event.location_id)
        if event.device_id is not None:
            payload["device_id"] = str(event.device_id)

        self._dispatch({"type": "alert.created", "payload": payload})

    def on_state_changed(self, event: ActuatorStateChanged) -> None:
        payload: dict = {
            "device_id": str(event.device_id) if event.device_id else None,
            "state": event.state,
        }
        if event.zone_id is not None:
            payload["zone_id"] = str(event.zone_id)

        self._dispatch({"type": "actuator.state_changed", "payload": payload})


def register_ws_subscribers(bus: EventBus, manager: ConnectionManager, loop: asyncio.AbstractEventLoop | None = None) -> None:
    sub = WebSocketEventSubscriber(manager=manager, loop=loop)
    bus.subscribe(ReadingCreated, sub.on_reading_created)
    bus.subscribe(AlertCreated, sub.on_alert_created)
    bus.subscribe(ActuatorStateChanged, sub.on_state_changed)