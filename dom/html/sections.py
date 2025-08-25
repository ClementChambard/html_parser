from .base import HTMLElement
from dataclasses import dataclass

@dataclass
class HTMLBodyElement(HTMLElement):
    def __init__(self):
        HTMLElement.__init__(self)

@dataclass
class HTMLHeadingElement(HTMLElement):
    def __init__(self):
        HTMLElement.__init__(self)
