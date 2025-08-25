from dataclasses import dataclass

from .node import Node


@dataclass
class Attr(Node):
    _namespace: str | None
    _namespace_prefix: str | None
    _local_name: str
    _value: str
    _element: "Element | None"

    def __init__(
        self,
        document,
        name: str,
        namespace: str | None = None,
        prefix: str | None = None,
        start_value: str = "",
    ):
        Node.__init__(self, document)
        self._namespace = namespace
        self._namespace_prefix = prefix
        self._local_name = name
        self._value = start_value
        self._element = None

    @property
    def namespace_uri(self) -> str | None:
        return self._namespace

    @property
    def prefix(self) -> str | None:
        return self._namespace_prefix

    @property
    def local_name(self) -> str:
        return self._local_name

    @property
    def name(self) -> str:
        return (
            f"{self.prefix}:{self.local_name}"
            if self.prefix is not None
            else self.local_name
        )

    @property
    def value(self) -> str:
        return self._value

    @value.setter
    def value(self, v: str):
        self._value = v

    @property
    def owner_element(self) -> "Element | None":
        return self._element

    @property
    def specified(self) -> bool:
        return True

    def __str__(self) -> str:
        return f'{self.name}="{self.value.replace('"', "&quot;")}"'
