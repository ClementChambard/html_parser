from dataclasses import dataclass
from typing import Dict, List, Literal, Set, Tuple

from dom.base import Document, Element, Node, Comment
from dom.base.attr import Attr
from dom.base.character_data import CDATASection, Text
from dom.base.document_type import DocumentType
from tokenizer import Token, Tok, Tokenizer
from tokenizer.token import TagAttr, TagData
from parse import Parser


def print_tree(n: Node, depth: int = 0):
    leading = " " * depth
    if isinstance(n, Document):
        for c in n.child_nodes:
            print_tree(c, depth)
    elif isinstance(n, DocumentType):
        print(f'{leading}<!DOCTYPE {n.name} PUBLIC "{n.public_id}" "{n.system_id}">')
    elif isinstance(n, Comment):
        print(f"{leading}<!--{n.data}-->")
    elif isinstance(n, CDATASection):
        print(f"{leading}<!CDATA[{n.data}]>")
    elif isinstance(n, Text):
        if not n.data.isspace():
            print(f"{n.data}")
    elif isinstance(n, Element):
        print(f"{leading}{n}", end="")
        if n.has_child_nodes():
            print()
        for c in n.child_nodes:
            print_tree(c, depth + 2)
        if n.has_child_nodes():
            print(leading, end="")
        print(f"</{n.tag_name}>")


def main():
    stream = ""
    with open("test.html", "r") as f:
        stream = f.read()
    t = Tokenizer(stream)

    doc = Document()

    parser = Parser(doc, t)

    while True:
        tok = t.tok()
        parser.tree_contruct(tok)
        # print(tok, end="")
        if tok.kind == Tok.EOF:
            break

    print_tree(doc)
    from pprint import pprint
    pprint(doc)


if __name__ == "__main__":
    main()
