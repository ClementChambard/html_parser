from dataclasses import dataclass
from .base import HTMLElement


@dataclass
class HTMLPictureElement(HTMLElement):
    def __init__(self):
        HTMLElement.__init__(self)


@dataclass
class HTMLSourceElement(HTMLElement):
    def __init__(self):
        HTMLElement.__init__(self)

    # src
    # type
    # srcset
    # sizes
    # media
    # width
    # height


@dataclass
class HTMLImageElement(HTMLElement):
    def __init__(self):
        HTMLElement.__init__(self)

    # TODO:


@dataclass
class HTMLIFrameElement(HTMLElement):
    def __init__(self):
        HTMLElement.__init__(self)

    # TODO:


@dataclass
class HTMLEmbedElement(HTMLElement):
    def __init__(self):
        HTMLElement.__init__(self)

    # TODO:


@dataclass
class HTMLObjectElement(HTMLElement):
    def __init__(self):
        HTMLElement.__init__(self)

    # TODO:


@dataclass
class HTMLVideoElement(HTMLElement):
    def __init__(self):
        HTMLElement.__init__(self)

    # TODO:


@dataclass
class HTMLAudioElement(HTMLElement):
    def __init__(self):
        HTMLElement.__init__(self)


@dataclass
class HTMLTrackElement(HTMLElement):
    def __init__(self):
        HTMLElement.__init__(self)

    # TODO:


@dataclass
class HTMLMapElement(HTMLElement):
    def __init__(self):
        HTMLElement.__init__(self)

    # TODO:


@dataclass
class HTMLAreaElement(HTMLElement):
    def __init__(self):
        HTMLElement.__init__(self)

    # TODO:
