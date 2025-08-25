from dataclasses import dataclass
from .base import HTMLElement


@dataclass
class HTMLParagraphElement(HTMLElement):
    def __init__(self):
        HTMLElement.__init__(self)


@dataclass
class HTMLHRElement(HTMLElement):
    def __init__(self):
        HTMLElement.__init__(self)


@dataclass
class HTMLPreElement(HTMLElement):
    def __init__(self):
        HTMLElement.__init__(self)


@dataclass
class HTMLQuoteElement(HTMLElement):
    def __init__(self):
        HTMLElement.__init__(self)


@dataclass
class HTMLOListElement(HTMLElement):
    def __init__(self):
        HTMLElement.__init__(self)

    # reversed
    # start
    # type


@dataclass
class HTMLUListElement(HTMLElement):
    def __init__(self):
        HTMLElement.__init__(self)


@dataclass
class HTMLMenuElement(HTMLElement):
    def __init__(self):
        HTMLElement.__init__(self)


@dataclass
class HTMLLIElement(HTMLElement):
    def __init__(self):
        HTMLElement.__init__(self)

    # value


@dataclass
class HTMLDListElement(HTMLElement):
    def __init__(self):
        HTMLElement.__init__(self)


@dataclass
class HTMLDivElement(HTMLElement):
    def __init__(self):
        HTMLElement.__init__(self)
