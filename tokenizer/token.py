from enum import Enum, auto
from dataclasses import dataclass
from typing import List


class Tok(Enum):
    DOCTYPE = auto()
    START_TAG = auto()
    END_TAG = auto()
    COMMENT = auto()
    CHARACTER = auto()
    EOF = auto()


@dataclass
class DoctypeData:
    name: str | None
    public_ident: str | None
    system_ident: str | None
    force_quirks: bool


@dataclass
class TagAttr:
    name: str
    value: str


@dataclass
class TagData:
    name: str
    self_closing: bool
    attributes: List[TagAttr]

    def acknowledge_self_closing(self):
        pass


type TokenData = DoctypeData | TagData | str | None


@dataclass
class Token:
    kind: Tok
    data: TokenData

    def __str__(self) -> str:
        match self.kind:
            case Tok.DOCTYPE:
                assert self.data is not None and isinstance(self.data, DoctypeData)
                if self.data.force_quirks:
                    return "<!DOCTYPE ... bogus ...>"
                s = "<!DOCTYPE"
                if self.data.name is not None:
                    s += " " + self.data.name
                if self.data.public_ident is not None:
                    s += ' PUBLIC "' + self.data.public_ident + '"'
                    if self.data.system_ident is not None:
                        s += ' "' + self.data.system_ident + '"'
                elif self.data.system_ident is not None:
                    s += ' SYSTEM "' + self.data.system_ident + '"'
                return s + ">"
            case Tok.START_TAG:
                assert self.data is not None and isinstance(self.data, TagData)
                s = "<" + self.data.name
                for a in self.data.attributes:
                    s += " " + a.name + '="' + a.value.replace('"', "&quot;") + '"'
                if self.data.self_closing:
                    s += " /"
                return s + ">"
            case Tok.END_TAG:
                assert self.data is not None and isinstance(self.data, TagData)
                return f"</{self.data.name}>"
            case Tok.COMMENT:
                assert isinstance(self.data, str)
                return f"<!--{self.data}-->"
            case Tok.CHARACTER:
                assert isinstance(self.data, str)
                return self.data
            case Tok.EOF:
                return ""
