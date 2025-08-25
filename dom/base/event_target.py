from dataclasses import dataclass
from typing import Callable


class Event:
    pass


type EventListenerCallback = Callable[[Event], None]


@dataclass
class EventListener:
    ty: str
    callback: EventListenerCallback
    capture: bool
    passive: bool | None
    once: bool
    signal: None
    removed: bool

    def handle_event(self, event: Event):
        self.callback(event)


@dataclass
class EventTarget:
    event_listener_list: list

    def __init__(self):
        self.event_listener_list = []

    def add_event_listener(
        self,
        ty: str,
        callback: EventListenerCallback,
        passive: bool | None = None,
        once: bool = False,
        signal=None,
    ):
        assert False, "TODO"

    def remove_event_listener(
        self, ty: str, callback: EventListenerCallback, capture: bool = False
    ):
        assert False, "TODO"

    def dispatch_event(self, event: Event) -> bool:
        assert False, "TODO"
        return False
