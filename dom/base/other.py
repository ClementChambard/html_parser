from dataclasses import dataclass
from typing import Literal
from dom.base.node import Node


@dataclass
class DocumentFragment(Node):
    _host: "Element | None"

@dataclass
class ShadowRoot(DocumentFragment):
    _mode: Literal["open"] | Literal["closed"]
    _delegates_focus: bool # false
    _available_to_element_internals: bool # false
    _declarative: bool # false
    _slot_assignment: Literal["manual"] | Literal["named"]
    _clonable: bool # false
    _serializable: bool # false
    _custom_element_registry: "CustomElementRegistry | None" # None
    _keep_custom_element_registry_null: bool # false


    @property
    def mode(self) -> Literal["open"] | Literal["closed"]:
        return self._mode

    @property
    def delegates_focus(self) -> bool:
        return self._delegates_focus

    @property
    def slot_assignment(self) -> Literal["manual"] | Literal["named"]:
        return self._slot_assignment

    @property
    def clonable(self) -> bool:
        return self._clonable

    @property
    def serializable(self) -> bool:
        return self._serializable

    @property
    def host(self) -> "Element":
        assert self._host is not None
        return self._host

    @property
    def on_slot_change(self) -> "EventHandler":
        assert False

    @on_slot_change.setter
    def on_slot_change(self, a: "EventHandler"):
        assert False

