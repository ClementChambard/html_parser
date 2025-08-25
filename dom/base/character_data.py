from dataclasses import dataclass
from typing import List

from .node import Node


@dataclass
class CharacterData(Node):
    _data: str

    def __init__(self, document):
        Node.__init__(self, document)
        self._data = ""

    @property
    def data(self) -> str:
        return self._data

    @data.setter
    def data(self, value: str):
        self.replace_data(0, self.length, value)

    @property
    def length(self) -> int:
        return len(self._data)

    def substring_data(self, offset: int, count: int) -> str:
        if offset > self.length:
            raise Exception("DOMException(IndexSizeError)")
        if offset + count > self.length:
            return self._data[offset:]
        return self._data[offset : offset + count]

    def append_data(self, data: str):
        self.replace_data(self.length, 0, data)

    def insert_data(self, offset: int, data: str):
        self.replace_data(offset, 0, data)

    def delete_data(self, offset: int, count: int):
        self.replace_data(offset, count, "")

    def replace_data(self, offset: int, count: int, data: str):
        if offset > self.length:
            raise Exception("DOMException(IndexSizeError)")
        if offset + count > self.length:
            count = self.length - offset
        # Queue a mutation record of "characterData" for node with null, null, node’s data, « », « », null, and null.
        self._data = self._data[:offset] + data + self._data[offset + count :]
        # For each live range whose start node is node and start offset is greater than offset but less than or equal to offset plus count, set its start offset to offset.
        # For each live range whose end node is node and end offset is greater than offset but less than or equal to offset plus count, set its end offset to offset.
        # For each live range whose start node is node and start offset is greater than offset plus count, increase its start offset by data’s length and decrease it by count.
        # For each live range whose end node is node and end offset is greater than offset plus count, increase its end offset by data’s length and decrease it by count.
        # If node’s parent is non-null, then run the children changed steps for node’s parent.


@dataclass
class Text(CharacterData):
    def __init__(self, data: str = "", doc: "Document | None" = None):
        from .document import CURRENT_GLOBAL_OBJECT_DOCUMENT

        if doc is None:
            doc = CURRENT_GLOBAL_OBJECT_DOCUMENT
        CharacterData.__init__(self, doc)
        self._data = data

    def get_contiguous_exclusive(self) -> List["Text"]:
        fst = self
        while (
            isinstance(fst.previous_sibling, Text) and fst.previous_sibling.is_exclusive
        ):
            fst = fst.previous_sibling
        lst = self
        while isinstance(lst.next_sibling, Text) and lst.next_sibling.is_exclusive:
            lst = lst.next_sibling
        out = []
        while fst != lst:
            out.append(fst)
            fst = fst.next_sibling
        out.append(lst)
        return out

    def get_contiguous(self) -> List["Text"]:
        fst = self
        while isinstance(fst.previous_sibling, Text):
            fst = fst.previous_sibling
        lst = self
        while isinstance(lst.next_sibling, Text):
            lst = lst.next_sibling
        out = []
        while fst != lst:
            out.append(fst)
            fst = fst.next_sibling
        out.append(lst)
        return out

    @property
    def is_exclusive(self) -> bool:
        return not isinstance(self, CDATASection)

    def split_text(self, offset: int) -> "Text":
        if offset > self.length:
            raise Exception("DOMException(IndexSizeError)")
        count = self.length - offset
        new_data = self.substring_data(offset, count)
        new_node = Text(new_data, self.owner_document)
        parent = self.parent_node
        if parent is not None:
            parent.insert_before(new_node, self.next_sibling)
            # For each live range whose start node is node and start offset is greater than offset, set its start node to new node and decrease its start offset by offset.
            # For each live range whose end node is node and end offset is greater than offset, set its end node to new node and decrease its end offset by offset.
            # For each live range whose start node is parent and start offset is equal to the index of node plus 1, increase its start offset by 1.
            # For each live range whose end node is parent and end offset is equal to the index of node plus 1, increase its end offset by 1.
        self.replace_data(offset, count, "")
        return new_node

    @property
    def whole_text(self) -> str:
        return "".join([t.data for t in self.get_contiguous()])


@dataclass
class CDATASection(Text):
    pass


@dataclass
class ProcessingInstruction(CharacterData):
    _target: str

    @property
    def target(self) -> str:
        return self._target


@dataclass
class Comment(CharacterData):
    def __init__(self, data: str = "", doc: "Document | None" = None):
        from .document import CURRENT_GLOBAL_OBJECT_DOCUMENT

        if doc is None:
            doc = CURRENT_GLOBAL_OBJECT_DOCUMENT
        CharacterData.__init__(self, doc)
        self._data = data
