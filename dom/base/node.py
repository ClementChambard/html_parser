from dataclasses import dataclass
from enum import Enum, Flag
from typing import List

from .event_target import EventTarget


class NodeKind(Enum):
    ELEMENT = 1
    ATTRIBUTE = 2
    TEXT = 3
    CDATA_SECTION = 4
    ENTITY_REFERENCE = 5
    ENTITY = 6
    PROCESSING_INSTRUCTION = 7
    COMMENT = 8
    DOCUMENT = 9
    DOCUMENT_TYPE = 10
    DOCUMENT_FRAGMENT = 11
    NOTATION = 12


class DocumentPosition(Flag):
    DISCONNECTED = 0x01
    PRECEDING = 0x02
    FOLLOWING = 0x04
    CONTAINS = 0x08
    CONTAINED_BY = 0x10
    IMPLEMENTATION_SPECIFIC = 0x20


@dataclass
class Node(EventTarget):
    _node_document: "Document"
    _parent: "Node | None"
    _children: List["Node"]

    def __init__(self, node_document: "Document | None" = None):
        EventTarget.__init__(self)
        self._parent = None
        self._children = []
        if node_document is not None:
            self._node_document = node_document
        # else ?

    @property
    def node_type(self) -> int:
        from . import (
            Document,
            Element,
            Attr,
            Text,
            CDATASection,
            ProcessingInstruction,
            Comment,
            DocumentType,
        )

        if isinstance(self, Element):
            return NodeKind.ELEMENT.value
        if isinstance(self, Attr):
            return NodeKind.ATTRIBUTE.value
        if isinstance(self, Text) and self.is_exclusive:
            return NodeKind.TEXT.value
        if isinstance(self, CDATASection):
            return NodeKind.CDATA_SECTION.value
        if isinstance(self, ProcessingInstruction):
            return NodeKind.PROCESSING_INSTRUCTION.value
        if isinstance(self, Comment):
            return NodeKind.COMMENT.value
        if isinstance(self, Document):
            return NodeKind.DOCUMENT.value
        if isinstance(self, DocumentType):
            return NodeKind.DOCUMENT_TYPE.value
        # if isinstance(self, DocumentFragment):
        #     return NodeKind.DOCUMENT_FRAGMENT.value
        return 0

    @property
    def node_name(self) -> str:
        from . import (
            Document,
            Element,
            Attr,
            Text,
            CDATASection,
            ProcessingInstruction,
            Comment,
            DocumentType,
        )

        if isinstance(self, Element):
            return self.tag_name
        if isinstance(self, Attr):
            return self.name
        if isinstance(self, Text) and self.is_exclusive:
            return "#text"
        if isinstance(self, CDATASection):
            return "#cdata-section"
        if isinstance(self, ProcessingInstruction):
            return self.target
        if isinstance(self, Comment):
            return "#comment"
        if isinstance(self, Document):
            return "#document"
        if isinstance(self, DocumentType):
            return self.name
        # if isinstance(self, DocumentFragment):
        #     return "#document-fragment"
        return ""

    @property
    def base_uri(self) -> str:
        return self._node_document.url  # todo: actual

    @property
    def is_connected(self) -> bool:
        return isinstance(self.get_root_node(True), Document)

    @property
    def owner_document(self) -> "Document | None":
        from .document import Document

        if isinstance(self, Document):
            return None
        return self._node_document

    @property
    def parent_node(self) -> "Node | None":
        return self._parent

    @property
    def parent_element(self) -> "Element | None":
        if isinstance(self.parent_node, Element):
            return self.parent_node
        return None

    @property
    def child_nodes(self) -> List["Node"]:
        return self._children

    @property
    def first_child(self) -> "Node | None":
        if len(self.child_nodes) == 0:
            return None
        return self.child_nodes[0]

    @property
    def last_child(self) -> "Node | None":
        if len(self.child_nodes) == 0:
            return None
        return self.child_nodes[-1]

    @property
    def previous_sibling(self) -> "Node | None":
        if self.parent_element is None:
            return None
        if self == self.parent_element.child_nodes[0]:
            return None
        for i, e in enumerate(self.parent_element.child_nodes):
            if e == self:
                return self.parent_element.child_nodes[i - 1]
        return None

    @property
    def next_sibling(self) -> "Node | None":
        if self.parent_element is None:
            return None
        if (
            self
            == self.parent_element.child_nodes[len(self.parent_element.child_nodes) - 1]
        ):
            return None
        for i, e in enumerate(self.parent_element.child_nodes):
            if e == self:
                return self.parent_element.child_nodes[i + 1]
        return None

    @property
    def node_value(self) -> str | None:
        return None

    @node_value.setter
    def node_value(self, value: str | None):
        _ = value
        pass

    @property
    def text_content(self) -> str | None:
        return None

    @text_content.setter
    def text_content(self, value: str | None):
        self.node_value = value

    def get_root_node(self, composed: bool = False) -> "Node":
        if composed:
            return self.get_root_node(False)  # TODO: shadow_including_root
        elif self.parent_node is None:
            return self
        else:
            return self.parent_node.get_root_node(False)

    def has_child_nodes(self) -> bool:
        return len(self.child_nodes) > 0

    def normalize(self):
        # If length is zero, then remove node and continue with the next exclusive Text node, if any.
        # Let data be the concatenation of the data of node’s contiguous exclusive Text nodes (excluding itself), in tree order.
        # Replace data with node node, offset length, count 0, and data data.
        # Let currentNode be node’s next sibling.
        # While currentNode is an exclusive Text node:
        #
        # For each live range whose start node is currentNode, add length to its start offset and set its start node to node.
        #
        # For each live range whose end node is currentNode, add length to its end offset and set its end node to node.
        #
        # For each live range whose start node is currentNode’s parent and start offset is currentNode’s index, set its start node to node and its start offset to length.
        #
        # For each live range whose end node is currentNode’s parent and end offset is currentNode’s index, set its end node to node and its end offset to length.
        #
        # Add currentNode’s length to length.
        #
        # Set currentNode to its next sibling.
        #
        # Remove node’s contiguous exclusive Text nodes (excluding itself), in tree order.
        assert False, "TODO"

    def clone_node(self, subtree: bool = False) -> "Node":
        assert False, "TODO"

    def is_equal_node(self, other_node: "Node | None") -> bool:
        if self.is_same_node(other_node):
            return True
        if self.__class__ != other_node.__class__:
            return False
        assert other_node is not None
        if len(self.child_nodes) != len(other_node.child_nodes):
            return False
        for a, b in zip(self.child_nodes, other_node.child_nodes):
            if not a.is_equal_node(b):
                return False
        return True

    def is_same_node(self, other_node: "Node | None") -> bool:
        return self is other_node

    def compare_document_position(self, other: "Node") -> int:
        if self is other:
            return 0
        node1, node2 = other, self
        attr1, attr2 = None, None
        if isinstance(node1, Attribute):
            attr1 = node1
            node1 = attr1.elt
        if isinstance(node2, Attribute):
            attr2 = node2
            node2 = attr2.elt
            if attr1 is not None and node1 is not None and node2 is node1:
                for a in node2.attr:
                    if a.is_equal_node(attr1):
                        return (
                            DocumentPosition.IMPLEMENTATION_SPECIFIC
                            | DocumentPosition.PRECEDING
                        ).value
                    if a.is_equal_node(attr2):
                        return (
                            DocumentPosition.IMPLEMENTATION_SPECIFIC
                            | DocumentPosition.FOLLOWING
                        ).value
        if (
            node1 is None
            or node2 is None
            or node1.get_root_node() is not node2.get_root_node()
        ):
            return (
                DocumentPosition.DISCONNECTED
                | DocumentPosition.IMPLEMENTATION_SPECIFIC
                | DocumentPosition.PRECEDING
            ).value  # ptr cmp
        if (node1.contains(node2) and attr1 is None) or (
            node1 is node2 and attr2 is not None
        ):
            return (DocumentPosition.CONTAINS | DocumentPosition.PRECEDING).value
        if (node1.contains(node2) and attr2 is None) or (
            node1 is node2 and attr1 is not None
        ):
            return (DocumentPosition.CONTAINED_BY | DocumentPosition.FOLLOWING).value
        p = node1.parent_node
        assert p is not None
        for c in p.child_nodes:
            if c is node1:
                return DocumentPosition.PRECEDING.value
            elif c is node2:
                return DocumentPosition.FOLLOWING.value
        return 0

    def contains(self, other: "Node | None") -> bool:
        if other is self:
            return True
        for c in self.child_nodes:
            if c.contains(other):
                return True
        return False

    def lookup_prefix(self, namespace: str | None) -> str | None:
        if namespace is None or namespace == "":
            return None
        if self.parent_element is not None:
            return self.parent_element.lookup_prefix(namespace)
        return None

    def lookup_namespace_uri(self, prefix: str | None) -> str | None:
        if prefix == "":
            prefix = None
        if self.parent_element is not None:
            return self.parent_element.lookup_namespace_uri(prefix)
        return None

    def is_default_namespace(self, namespace: str | None) -> bool:
        if namespace == "":
            namespace = None
        default_namespace = self.lookup_namespace_uri(namespace)
        return default_namespace == namespace

    def insert_before(self, node: "Node", child: "Node | None") -> "Node":
        # TODO: ensure pre-insert validity
        if child is None:
            self._children.append(node)
            return node
        for i, n in enumerate(self._children):
            if n is child:
                self._children.insert(i, node)
                return node
        self._children.append(node)
        return node

    def append_child(self, node: "Node") -> "Node":
        return self.insert_before(node, None)

    def replace_child(self, node: "Node", child: "Node") -> "Node":
        assert False, "TODO"

    def remove_child(self, child: "Node") -> "Node":
        assert False, "TODO"

    @property
    def _length(self) -> int:
        return len(self.child_nodes)
