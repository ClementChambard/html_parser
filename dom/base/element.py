from dataclasses import dataclass
from typing import List, Literal

from .attr import Attr
from .node import Node
from .other import ShadowRoot


@dataclass
class Element(Node):
    _namespace: str | None
    _namespace_prefix: str | None
    _local_name: str
    _custom_element_registry: "CustomElementRegistry | None"
    _custom_element_state: (
        Literal["undefined"]
        | Literal["failed"]
        | Literal["uncustomized"]
        | Literal["precustomized"]
        | Literal["custom"]
    )
    _custom_element_definition: "CustomElementDefinition | None"
    _is_value: str | None
    _shadow_root: ShadowRoot | None
    _attribute_list: List[Attr]

    def __init__(self, document: "Document", local_name: str):
        Node.__init__(self, document)
        self._namespace = None
        self._namespace_prefix = None
        self._local_name = local_name
        self._custom_element_registry = None
        self._custom_element_state = "undefined"
        self._custom_element_definition = None
        self._is_value = None
        self._shadow_root = None
        self._attribute_list = []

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
    def tag_name(self) -> str:
        qualified_name = self.qualified_name
        if self._namespace == "html" and self.owner_document._type == "html":
            qualified_name = qualified_name.upper()
        return qualified_name

    @property
    def qualified_name(self) -> str:
        return (
            f"{self._namespace_prefix}:{self._local_name}"
            if self._namespace_prefix is not None
            else self._local_name
        )

    @property
    def id(self) -> str:
        a = self.get_attribute("id")
        return "" if a is None else a

    @id.setter
    def id(self, value: str):
        self.set_attribute("id", value)

    @property
    def class_name(self) -> str:
        a = self.get_attribute("class")
        return "" if a is None else a

    @class_name.setter
    def class_name(self, value: str):
        self.set_attribute("class", value)

    @property
    def class_list(self) -> List[str]:
        return self.class_name.split()

    @property
    def slot(self) -> str:
        a = self.get_attribute("slot")
        return "" if a is None else a

    @slot.setter
    def slot(self, value: str):
        self.set_attribute("slot", value)

    def has_attributes(self) -> bool:
        return len(self.attributes) > 0

    @property
    def attributes(self) -> List[Attr]:
        return self._attribute_list

    def get_attribute_names(self) -> List[str]:
        return [a.name for a in self.attributes]

    def get_attribute(self, qualified_name: str) -> str | None:
        a = self.get_attribute_node(qualified_name)
        return a.value if a is not None else None

    def get_attribute_ns(self, namespace: str | None, local_name: str) -> str | None:
        a = self.get_attribute_node_ns(namespace, local_name)
        return a.value if a is not None else None

    def _append_attrib(self, a: Attr):
        self._attribute_list.append(a)
        a._element = self
        a._node_document = self._node_document
        self._handle_attrib_change(a, None, a.value)

    def _change_attrib(self, a: Attr, value: str):
        old_value = a.value
        a.value = value
        self._handle_attrib_change(a, old_value, value)

    def _replace_attrib(self, old_attr: Attr, new_attr: Attr):
        self._attribute_list.remove(old_attr)
        new_attr._element = self
        new_attr._node_document = self._node_document
        old_attr._element = None
        self._attribute_list.append(new_attr)
        self._handle_attrib_change(old_attr, old_attr.value, new_attr.value)

    def _remove_attrib(self, a: Attr):
        self._attribute_list.remove(a)
        a._element = None
        self._handle_attrib_change(a, a.value, None)

    def _handle_attrib_change(self, attr, old_value, new_value):
        pass

    def set_attribute(self, qualified_name: str, value: str):
        # If qualifiedName is not a valid attribute local name, then throw an "InvalidCharacterError" DOMException.
        a = self.get_attribute_node(qualified_name)
        if a is None:
            self._append_attrib(
                Attr(self.owner_document, qualified_name, None, None, value)
            )
        else:
            self._change_attrib(a, value)

    def set_attribute_ns(self, namespace: str | None, qualified_name: str, value: str):
        assert False, "TODO"

    def remove_attribute(self, qualified_name: str):
        a = self.get_attribute_node(qualified_name)
        if a is not None:
            self.remove_attribute_node(a)

    def remove_attribute_ns(self, namespace: str | None, local_name: str):
        a = self.get_attribute_node_ns(namespace, local_name)
        if a is not None:
            self.remove_attribute_node(a)

    def toggle_attribute(self, qualified_name: str, force: bool = False) -> bool:
        # If qualifiedName is not a valid attribute local name, then throw an "InvalidCharacterError" DOMException.
        attr = self.get_attribute_node(qualified_name)
        if attr is None:
            if force:  # or not given
                self._append_attrib(
                    Attr(self.owner_document, qualified_name, None, None, "")
                )
                return True
            return False
        if not force:
            self.remove_attribute(qualified_name)
            return False
        return True

    def has_attribute(self, qualified_name: str) -> bool:
        return self.get_attribute_node(qualified_name) is not None

    def has_attribute_ns(self, namespace: str | None, local_name: str) -> bool:
        return self.get_attribute_node_ns(namespace, local_name) is not None

    def get_attribute_node(self, qualified_name: str) -> Attr | None:
        # If element is in the HTML namespace and its node document is an HTML document, then set qualifiedName to qualifiedName in ASCII lowercase.
        for a in self._attribute_list:
            if a.name == qualified_name:
                return a
        return None

    def get_attribute_node_ns(
        self, namespace: str | None, local_name: str
    ) -> Attr | None:
        if namespace == "":
            namespace = None
        for a in self._attribute_list:
            if a.local_name == local_name and a.namespace_uri == namespace:
                return a
        return None

    def set_attribute_node(self, attr: Attr) -> Attr | None:
        if attr.owner_element is not None and attr.owner_element is not self:
            raise Exception("DOMException(InUseAttributeError)")
        old_attr = self.get_attribute_node_ns(attr.namespace_uri, attr.local_name)
        if old_attr is attr:
            return attr
        if old_attr is not None:
            self._replace_attrib(old_attr, attr)
        else:
            self._append_attrib(attr)
        return old_attr

    def set_attribute_node_ns(self, attr: Attr) -> Attr | None:
        return self.set_attribute_node(attr)

    def remove_attribute_node(self, attr: Attr) -> Attr:
        if attr not in self._attribute_list:
            raise Exception("DOMException(NotFoundError)")
        self._remove_attrib(attr)
        return attr

    def attach_shadow(self, init) -> ShadowRoot:
        assert False

    @property
    def shadow_root(self) -> "ShadowRoot | None":
        if self._shadow_root is None or self._shadow_root.mode == "closed":
            return None
        return self._shadow_root

    @property
    def custom_element_registry(self) -> "CustomElementRegistry | None":
        return self._custom_element_registry

    def closest(self, selectors: str) -> "Element | None":
        assert False

    def matches(self, selectors: str) -> bool:
        assert False

    def webkit_matches_selector(self, selectors: str) -> bool:
        return self.matches(selectors)

    def get_elements_by_tag_name(self, qualified_name: str) -> List["Element"]:
        assert False

    def get_elements_by_tag_name_ns(
        self, namespace: str | None, local_name: str
    ) -> List["Element"]:
        assert False

    def get_elements_by_class_name(self, class_name: str) -> List["Element"]:
        assert False

    def insert_adjacent_element(
        self, where: str, element: "Element"
    ) -> "Element | None":
        assert False

    def insert_adjacent_text(self, where: str, data: str):
        assert False

    def __str__(self) -> str:
        out = f"<{self.tag_name}"
        for a in self._attribute_list:
            out += f" {a}"
        return out + ">"
