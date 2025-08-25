from .base import HTMLElement
from dataclasses import dataclass


@dataclass
class HTMLHeadElement(HTMLElement):
    def __init__(self):
        HTMLElement.__init__(self)


@dataclass
class HTMLTitleElement(HTMLElement):
    def __init__(self):
        HTMLElement.__init__(self)

    # TODO: actual...
    @property
    def text(self) -> str:
        assert False

    @text.setter
    def text(self, value: str):
        assert False


@dataclass
class HTMLBaseElement(HTMLElement):
    def __init__(self):
        HTMLElement.__init__(self)

    # TODO: actual...
    @property
    def href(self) -> str:
        return self.get_attribute("href") or ""

    @href.setter
    def href(self, val: str):
        self.set_attribute("href", val)

    @property
    def target(self) -> str:
        return self.get_attribute("target") or ""

    @target.setter
    def target(self, val: str):
        self.set_attribute("target", val)


@dataclass
class HTMLLinkElement(HTMLElement):
    def __init__(self):
        HTMLElement.__init__(self)

    # TODO: actual...
    @property
    def href(self) -> str:
        return self.get_attribute("href") or ""

    @href.setter
    def href(self, val: str):
        self.set_attribute("href", val)

    # TODO: all attributes


@dataclass
class HTMLMetaElement(HTMLElement):
    def __init__(self):
        HTMLElement.__init__(self)

    # TODO: actual...
    @property
    def name(self) -> str:
        return self.get_attribute("name") or ""

    @name.setter
    def name(self, val: str):
        self.set_attribute("name", val)

    @property
    def http_equiv(self) -> str:
        return self.get_attribute("http-equiv") or ""

    @http_equiv.setter
    def http_equiv(self, val: str):
        self.set_attribute("http-equiv", val)

    @property
    def content(self) -> str:
        return self.get_attribute("content") or ""

    @content.setter
    def content(self, val: str):
        self.set_attribute("content", val)

    @property
    def media(self) -> str:
        return self.get_attribute("media") or ""

    @media.setter
    def media(self, val: str):
        self.set_attribute("media", val)

@dataclass
class HTMLStyleElement(HTMLElement):
    def __init__(self):
        HTMLElement.__init__(self)

    # TODO: actual...
    @property
    def media(self) -> str:
        return self.get_attribute("media") or ""

    @media.setter
    def media(self, val: str):
        self.set_attribute("media", val)

    @property
    def disabled(self) -> bool:
        assert False

    @disabled.setter
    def disabled(self, value: bool):
        assert False

    # blocking
