from dataclasses import dataclass
from .base import HTMLElement


@dataclass
class HTMLModElement(HTMLElement):
    def __init__(self):
        HTMLElement.__init__(self)

    # cite
    # datetime
