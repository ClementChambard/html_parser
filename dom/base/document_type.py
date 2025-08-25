from dataclasses import dataclass
from .node import Node, NodeKind


@dataclass
class DocumentType(Node):
    _name: str
    _public_id: str
    _system_id: str

    def __init__(self, name, public_id, system_id, document = None):
        from .document import CURRENT_GLOBAL_OBJECT_DOCUMENT
        if document is None:
            document = CURRENT_GLOBAL_OBJECT_DOCUMENT
        Node.__init__(self, document)
        self._name = name
        self._public_id = public_id
        self._system_id = system_id

    @property
    def name(self) -> str:
        return self._name

    @property
    def public_id(self) -> str:
        return self._public_id

    @property
    def system_id(self) -> str:
        return self._system_id

    # OVERRIDES
    @property
    def node_type(self) -> int:
        return NodeKind.DOCUMENT_TYPE.value

    @property
    def node_name(self) -> str:
        return self.name
