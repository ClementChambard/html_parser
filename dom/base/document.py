from dataclasses import dataclass
from typing import List, Literal
from typing_extensions import Dict

from dom.base.event_target import Event
from .document_type import DocumentType
from .node import Node, NodeKind


DOC_ASSOC = []


@dataclass
class DOMImplementation:
    def create_document_type(
        self, name: str, public_id: str, system_id: str
    ) -> DocumentType:
        if name not in ["html", "xml"]:
            raise Exception("DOMException(InvalidCharacterError)")
        document = None
        for i, d in DOC_ASSOC:
            if i is self:
                document = d
                break
        return DocumentType(name, public_id, system_id, document)

    def create_document(
        self, namespace: str | None, qualified_name: str, doctype: DocumentType | None
    ) -> "XMLDocument":
        assert False

    def create_html_document(self, title: str = "") -> "Document":
        assert False

    def has_feature(self) -> bool:
        return True


@dataclass
class Document(Node):
    _encoding: str
    _content_type: str
    _url: str
    _origin: str
    _type: Literal["xml"] | Literal["html"]
    _mode: Literal["no-quirks"] | Literal["quirks"] | Literal["limited-quirks"]
    _allow_declarative_shadow_roots: bool
    _custom_element_registry: "CustomElementRegistry | None"

    def __init__(self):
        Node.__init__(self, self)
        impl = DOMImplementation()
        DOC_ASSOC.append((impl, self))
        self._encoding = "utf-8"
        self._content_type = "application/xml"
        self._url = "about:blank"
        self._origin = ""  # Set to origin of current global obj's associated document
        self._type = "xml"
        self._mode = "no-quirks"
        self._allow_declarative_shadow_roots = False
        self._custom_element_registry = None

    @property
    def implementation(self) -> DOMImplementation:
        for i, d in DOC_ASSOC:
            if d is self:
                return i
        assert False, "Not found"

    @property
    def url(self) -> str:
        return self._url

    @property
    def document_uri(self) -> str:
        return self._url

    @property
    def compat_mode(self) -> str:
        return "BackCompat" if self._mode == "quirks" else "CSS1Compat"

    @property
    def character_set(self) -> str:
        return self._encoding

    @property
    def charset(self) -> str:
        return self.character_set

    @property
    def input_encoding(self) -> str:
        return self.character_set

    @property
    def content_type(self) -> str:
        return self._content_type

    @property
    def doctype(self) -> DocumentType | None:
        for c in self.child_nodes:
            if isinstance(c, DocumentType):
                return c
        return None

    @property
    def document_element(self) -> "Element | None":
        # return element whose parent is self
        assert False

    def get_elements_by_tag_name(self, qualified_name: str) -> "List[Element]":
        assert False

    def get_elements_by_tag_name_ns(
        self, namespace: str | None, local_name: str
    ) -> "List[Element]":
        assert False

    def get_elements_by_class_name(self, class_names: str) -> "List[Element]":
        assert False

    def create_element(self, local_name: str, options) -> "Element":
        assert False

    # dictionary ElementCreationOptions {
    #  CustomElementRegistry customElementRegistry;
    #  DOMString is;
    # };

    def create_element_ns(
        self, namespace: str | None, qualified_name: str, options
    ) -> "Element":
        assert False

    def create_document_fragment(self) -> "DocumentFragment":
        assert False

    def create_text_node(self, data: str) -> "Text":
        assert False

    def create_cdata_section(self, data: str) -> "CDATASection":
        assert False

    def create_comment(self, data: str) -> "Comment":
        assert False

    def create_processing_instruction(
        self, target: str, data: str
    ) -> "ProcessingInstruction":
        assert False

    def import_node(self, node: Node, options) -> Node:
        assert False

    # dictionary ImportNodeOptions {
    #  CustomElementRegistry customElementRegistry;
    #  boolean selfOnly = false;
    # };

    def adopt_node(self, node: Node) -> Node:
        assert False

    def create_attribute(self, local_name: str) -> "Attr":
        assert False

    def create_attribute_ns(self, namespace: str | None, qualified_name: str) -> "Attr":
        assert False

    def create_event(self, interface: str) -> Event:
        assert False

    def create_range(self) -> "Range":
        assert False

    def create_node_iterator(
        self, root: Node, what_to_show: int = 0xFFFFFFFF, filter=None
    ) -> "NodeIterator":
        assert False

    def create_tree_walker(
        self, root: Node, what_to_show: int = 0xFFFFFFFF, filter=None
    ) -> "TreeWalker":
        assert False

@dataclass
class XMLDocument(Document):
    pass

CURRENT_GLOBAL_OBJECT_DOCUMENT: "Document" = Document()
