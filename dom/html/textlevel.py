from dataclasses import dataclass
from .base import HTMLElement


@dataclass
class HTMLAnchorElement(HTMLElement):
    def __init__(self):
        HTMLElement.__init__(self)

    # TODO: lots of attribs


@dataclass
class HTMLDataElement(HTMLElement):
    def __init__(self):
        HTMLElement.__init__(self)

    @property
    def value(self) -> str:
        return self.get_attribute("value") or ""

    @value.setter
    def value(self, val: str):
        self.set_attribute("value", val)


@dataclass
class HTMLTimeElement(HTMLElement):
    def __init__(self):
        HTMLElement.__init__(self)

    @property
    def datetime(self) -> str:
        return self.get_attribute("datetime") or ""

    @datetime.setter
    def datetime(self, val: str):
        self.set_attribute("datetime", val)


@dataclass
class HTMLSpanElement(HTMLElement):
    def __init__(self):
        HTMLElement.__init__(self)


@dataclass
class HTMLBRElement(HTMLElement):
    def __init__(self):
        HTMLElement.__init__(self)
