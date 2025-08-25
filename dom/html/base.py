from dataclasses import dataclass
from dom.base import Element
from dom.base.document import CURRENT_GLOBAL_OBJECT_DOCUMENT


@dataclass
class HTMLElement(Element):
    def __init__(self):
        Element.__init__(self, CURRENT_GLOBAL_OBJECT_DOCUMENT, "")

    @property
    def title(self) -> str:
        assert False

    @title.setter
    def title(self, value: str):
        assert False

    @property
    def lang(self) -> str:
        assert False

    @lang.setter
    def lang(self, value: str):
        assert False

    @property
    def translate(self) -> bool:
        assert False

    @translate.setter
    def translate(self, value: bool):
        assert False

    @property
    def dir(self) -> str:
        assert False

    @dir.setter
    def dir(self, value: str):
        assert False

    @property
    def hidden(self) -> bool | float | str:
        assert False

    @hidden.setter
    def hidden(self, value: bool | float | str):
        assert False

    @property
    def inert(self) -> bool:
        assert False

    @inert.setter
    def inert(self, value: bool):
        assert False

    def click(self):
        assert False

    @property
    def access_key(self) -> str:
        assert False

    @access_key.setter
    def access_key(self, value: str):
        assert False

    @property
    def access_key_label(self) -> str:
        assert False

    @property
    def draggable(self) -> bool:
        assert False

    @draggable.setter
    def draggable(self, value: bool):
        assert False

    @property
    def spellcheck(self) -> bool:
        assert False

    @spellcheck.setter
    def spellcheck(self, value: bool):
        assert False

    @property
    def writing_suggestions(self) -> str:
        assert False

    @writing_suggestions.setter
    def writing_suggestions(self, value: str):
        assert False

    @property
    def autocapitalize(self) -> str:
        assert False

    @autocapitalize.setter
    def autocapitalize(self, value: str):
        assert False

    @property
    def autocorrect(self) -> bool:
        assert False

    @autocorrect.setter
    def autocorrect(self, value: bool):
        assert False

    @property
    def inner_text(self) -> str:
        assert False

    @inner_text.setter
    def inner_text(self, value: str):
        assert False

    @property
    def outer_text(self) -> str:
        assert False

    @outer_text.setter
    def outer_text(self, value: str):
        assert False

    def attach_internals(self) -> "ElementInternals":
        assert False

    def show_popover(self, source: "HTMLElement | None" = None):
        assert False

    def hide_popover(self):
        assert False

    def toggle_popover(self, force: bool = False) -> bool:
        assert False

    @property
    def popover(self) -> str | None:
        assert False

    @popover.setter
    def popover(self, value: str | None):
        assert False

    # HTMLOrSVGElement
    # [SameObject] readonly attribute DOMStringMap dataset;
    # attribute DOMString nonce; // intentionally no [CEReactions]
    # [CEReactions, Reflect] attribute boolean autofocus;
    # [CEReactions, ReflectSetter] attribute long tabIndex;
    # undefined focus(optional FocusOptions options = {});
    # undefined blur();

    # HTMLElement includes GlobalEventHandlers;
    # HTMLElement includes ElementContentEditable;


@dataclass
class HTMLUnknownElement(HTMLElement):
    def __init__(self):
        HTMLElement.__init__(self)


@dataclass
class HTMLPreElement(HTMLElement):
    def __init__(self):
        HTMLElement.__init__(self)


@dataclass
class HTMLHtmlElement(HTMLElement):
    def __init__(self):
        HTMLElement.__init__(self)
