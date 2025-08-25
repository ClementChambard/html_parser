from enum import Enum, auto
from dataclasses import dataclass
from typing import Dict, List, Literal, Self, Set, Tuple
from dom.base.attr import Attr
from dom.base.character_data import Comment, Text
from dom.base.document_type import DocumentType
from tokenizer import TMode, Tok, Token, TagData, DoctypeData, Tokenizer
from dom.base import Element
from dom.base.document import Document
from dom.base.node import Node
from dom.html import HTMLHtmlElement, get_interface as get_html_interface
import dom


class PState(Enum):
    INITIAL = auto()
    BEFORE_HTML = auto()
    BEFORE_HEAD = auto()
    IN_HEAD = auto()
    IN_HEAD_NOSCRIPT = auto()
    AFTER_HEAD = auto()
    IN_BODY = auto()
    TEXT = auto()
    IN_TABLE = auto()
    IN_TABLE_TEXT = auto()
    IN_CAPTION = auto()
    IN_COLUMN_GROUP = auto()
    IN_TABLE_BODY = auto()
    IN_ROW = auto()
    IN_CELL = auto()
    IN_TEMPLATE = auto()
    AFTER_BODY = auto()
    IN_FRAMESET = auto()
    AFTER_FRAMESET = auto()
    AFTER_AFTER_BODY = auto()
    AFTER_AFTER_FRAMESET = auto()


@dataclass
class CustomElementDefinition:
    name: str
    local_name: str
    constructor: None  # A Web IDL CustomElementConstructor callback function type value wrapping the custom element constructor
    observed_attrib: List[str]
    lifcycle_callbacks: Dict[
        str, None
    ]  # A map, whose keys are the strings "connectedCallback", "disconnectedCallback", "adoptedCallback", "connectedMoveCallback", "attributeChangedCallback", "formAssociatedCallback", "formDisabledCallback", "formResetCallback", and "formStateRestoreCallback". The corresponding values are either a Web IDL Function callback function type value, or null. By default the value of each entry is null.
    construction_stack: List[
        None
    ]  # A list, initially empty, that is manipulated by the upgrade an element algorithm and the HTML element constructors. Each entry in the list will be either an element or an already constructed marker.
    form_associated: bool  # If this is true, user agent treats elements associated to this custom element definition as form-associated custom elements.
    disable_internals: bool  # Controls attachInternals().
    disable_shadow: bool  # Controls attachShadow().


def is_space_token(t: Token):
    if t.kind != Tok.CHARACTER:
        return False
    assert isinstance(t.data, str)
    return t.data in "\n\r\t\f "


@dataclass
class CustomElementRegistry:
    is_scoped: bool
    scoped_document_set: Set[None]
    custom_element_definition_set: Set[CustomElementDefinition]
    element_definition_is_running: bool
    when_defined_promise_map: Dict[str, None]

    @classmethod
    def get_of_node(cls, parent: Node) -> Self | None:
        if isinstance(parent, Element):
            return parent.custom_element_registry
        # if isinstance(parent, ShadowRoot):
        #    return parent.custom_element_registry
        if isinstance(parent, Document):
            return parent._custom_element_registry
        return None

    @classmethod
    def lookup_definition(
        cls,
        registry: Self | None,
        namespace: str | None,
        local_name: str,
        _is: str | None,
    ) -> CustomElementDefinition | None:
        if registry is None:
            return None
        if namespace != "html":
            return None
        for e in registry.custom_element_definition_set:
            if e.name == local_name and e.local_name == local_name:
                return e
        for e in registry.custom_element_definition_set:
            if e.name == _is and e.local_name == local_name:
                return e
        return None


def create_element_internal(
    document: Document,
    interface,
    local_name: str,
    namespace: str | None,
    prefix: str | None,
    state: str,
    _is: str | None,
    registry: CustomElementRegistry | None,
) -> Element:
    element = interface()
    element._namespace = namespace
    element._namespace_prefix = prefix
    element._local_name = local_name
    element._custom_element_registry = registry
    element._custom_element_state = state
    element._custom_element_definition = None
    element._is_value = _is
    element._node_document = document
    return element


def create_element(
    document: Document,
    local_name: str,
    namespace: str | None,
    prefix: str | None = None,
    _is: str | None = None,
    synchronous_custom_elements: bool = False,
    registry: Literal["default"] | CustomElementRegistry | None = "default",
) -> Element | None:
    result = None
    registry = (
        CustomElementRegistry.get_of_node(document)
        if registry == "default"
        else registry
    )
    definition = CustomElementRegistry.lookup_definition(
        registry, namespace, local_name, _is
    )
    if definition is not None and definition.name != definition.local_name:
        interface = get_html_interface(local_name)
        result = create_element_internal(
            document, interface, local_name, "html", prefix, "undefined", _is, registry
        )
        assert False, "TODO"
        # if synchronous_custom_elements:
        #     try:
        #         result = upgrade_result(result, definition)
        #     except Exception:
        #         print("ERROR")
        #         result.custom_element_state = "failed"
        # else:
        #     enqueue_custom_element_upgrade_reaction(result, definition)
    elif definition is not None:
        assert False, "TODO"
        # if synchronous_custom_elements:
        #     C = definition.constructor
        #     Set the surrounding agent’s active custom element constructor map[C] to registry.
        #     Run these steps while catching any exceptions:
        #     Set result to the result of constructing C, with no arguments.
        #     Assert: result’s custom element state and custom element definition are initialized.
        #     Assert: result’s namespace is the HTML namespace.
        #     IDL enforces that result is an HTMLElement object, which all use the HTML namespace.
        #     If result’s attribute list is not empty, then throw a "NotSupportedError" DOMException.
        #     If result has children, then throw a "NotSupportedError" DOMException.
        #     If result’s parent is not null, then throw a "NotSupportedError" DOMException.
        #     If result’s node document is not document, then throw a "NotSupportedError" DOMException.
        #     If result’s local name is not equal to localName, then throw a "NotSupportedError" DOMException.
        #     Set result’s namespace prefix to prefix.
        #     Set result’s is value to null.
        #     Set result’s custom element registry to registry.
        #     If any of these steps threw an exception exception:
        #     Report exception for definition’s constructor’s corresponding JavaScript object’s associated realm’s global object.
        #     Set result to the result of creating an element internal given document, HTMLUnknownElement, localName, the HTML namespace, prefix, "failed", null, and registry.
        # else:
        #     result = create_element_internal(document, Element, local_name, "html", prefix, "undefined", None, registry)
        #     enqueue_custom_element_upgrade_reaction(result, definition)
    else:
        interface = dom.get_interface(local_name, namespace)
        result = create_element_internal(
            document,
            interface,
            local_name,
            namespace,
            prefix,
            "uncustomized",
            _is,
            registry,
        )
        # if namespace == "html" and (valid_custom_elt_name(local_name) or _is is not None):
        #     result.custom_element_state = "undefined"
    return result


@dataclass
class Parser:
    insertion_mode: PState
    original_insertion_mode: PState
    template_insertion_mode_stack: List[PState]
    open_element_stack: List[Element]
    head_element: Element | None
    override_target: None
    foster_parenting: bool
    is_fragment_parsing: bool
    document: Document
    scripting_flag: bool
    frameset_ok: bool
    tokenizer: Tokenizer
    active_formatting_elements: List[Tuple[Element, Token]]

    def __init__(self, doc, tokenizer):
        self.insertion_mode = PState.INITIAL
        self.original_insertion_mode = PState.INITIAL
        self.template_insertion_mode_stack = []
        self.open_element_stack = []
        self.head_element = None
        self.override_target = None
        self.foster_parenting = False
        self.is_fragment_parsing = False
        self.document = doc
        self.scripting_flag = False
        self.frameset_ok = True
        self.tokenizer = tokenizer
        self.active_formatting_elements = []

    def push_formatting_element(self, elt: Element, tok: Token):
        # TODO:
        # If there are already three elements in the list of active formatting elements after the last marker,
        # if any, or anywhere in the list if there are no markers, that have the same tag name, namespace,
        # and attributes as element, then remove the earliest such element from the list of active formatting elements.
        # For these purposes, the attributes must be compared as they were when the elements were created by the parser;
        # two elements have the same attributes if all their parsed attributes can be paired such that the two attributes
        # in each pair have identical names, namespaces, and values (the order of the attributes does not matter).
        self.active_formatting_elements.append((elt, tok))

    def reconstruct_active_formatting_elements(self):
        if len(self.active_formatting_elements) == 0:
            return
        # TODO:
        # If the last (most recently added) entry in the list of active formatting elements is a marker, or if it is an element that is in the stack of open elements, then there is nothing to reconstruct; stop this algorithm.
        # Let entry be the last (most recently added) element in the list of active formatting elements.
        # Rewind: If there are no entries before entry in the list of active formatting elements, then jump to the step labeled create.
        # Let entry be the entry one earlier than entry in the list of active formatting elements.
        # If entry is neither a marker nor an element that is also in the stack of open elements, go to the step labeled rewind.
        # Advance: Let entry be the element one later than entry in the list of active formatting elements.
        # Create: Insert an HTML element for the token for which the element entry was created, to obtain new element.
        # Replace the entry for entry in the list with an entry for new element.
        # If the entry for new element in the list of active formatting elements is not the last entry in the list, return to the step labeled advance.

    def reset_insertion_mode(self):
        last = False
        n = len(self.open_element_stack) - 1
        while True:
            node = self.open_element_stack[n]
            if n == 0:
                last = True
                if self.is_fragment_parsing:
                    # node = context_elt_passed_to_alg
                    pass
            if node.local_name in ["td", "th"] and not last:
                self.insertion_mode = PState.IN_CELL
            elif node.local_name == "tr":
                self.insertion_mode = PState.IN_ROW
            elif node.local_name in ["tbody", "thead", "tfoot"]:
                self.insertion_mode = PState.IN_TABLE_BODY
            elif node.local_name == "caption":
                self.insertion_mode = PState.IN_CAPTION
            elif node.local_name == "colgroup":
                self.insertion_mode = PState.IN_COLUMN_GROUP
            elif node.local_name == "table":
                self.insertion_mode = PState.IN_TABLE
            elif node.local_name == "template":
                self.insertion_mode = self.template_insertion_mode_stack[-1]
            elif node.local_name == "head":
                self.insertion_mode = PState.IN_HEAD
            elif node.local_name == "body":
                self.insertion_mode = PState.IN_BODY
            elif node.local_name == "frameset":
                self.insertion_mode = PState.IN_FRAMESET
            elif node.local_name == "html":
                if self.head_element is None:
                    self.insertion_mode = PState.BEFORE_HEAD
                else:
                    self.insertion_mode = PState.AFTER_HEAD
            elif last:
                self.insertion_mode = PState.IN_BODY
            else:
                n -= 1
                continue
            return

    def get_insert_loc(self) -> Tuple[int, Node]:
        target = self.override_target
        if target is None:
            target = self.open_element_stack[-1]
        adjusted_insert_node = target
        adjusted_insert_loc = len(adjusted_insert_node.child_nodes)
        if self.foster_parenting and target.local_name in [
            "table",
            "tbody",
            "tfoot",
            "thead",
            "tr",
        ]:
            assert False, "TODO"
        if adjusted_insert_node.local_name == "template":
            assert False, "TODO"
        return adjusted_insert_loc, adjusted_insert_node

    def create_element_for_tok(
        self, t: Token, namespace: str, intended_parent: Node
    ) -> Element:
        assert t.kind == Tok.START_TAG
        assert isinstance(t.data, TagData)
        # If the active speculative HTML parser is not null, then return the result of creating a speculative mock element given namespace, token's tag name, and token's attributes.
        # Otherwise, optionally create a speculative mock element given namespace, token's tag name, and token's attributes.

        document = intended_parent._node_document
        local_name = t.data.name
        _is = [a.value for a in t.data.attributes if a.name == "is"]
        _is = _is[0] if len(_is) > 0 else None
        registry = CustomElementRegistry.get_of_node(intended_parent)
        definition = CustomElementRegistry.lookup_definition(
            registry, namespace, local_name, _is
        )
        will_execute_script = definition is not None and not self.is_fragment_parsing
        if will_execute_script:
            # Increment document's throw-on-dynamic-markup-insertion counter.
            # If the JavaScript execution context stack is empty, then perform a microtask checkpoint.
            # Push a new element queue onto document's relevant agent's custom element reactions stack.
            pass
        element = create_element(
            document, local_name, namespace, None, _is, will_execute_script, registry
        )
        assert element is not None
        [
            element._append_attrib(Attr(document, a.name, None, None, a.value))
            for a in t.data.attributes
        ]
        # This can enqueue a custom element callback reaction for the attributeChangedCallback, which might run immediately (in the next step).
        # Even though the is attribute governs the creation of a customized built-in element, it is not present during the execution of the relevant custom element constructor; it is appended in this step, along with all other attributes.
        if will_execute_script:
            # Let queue be the result of popping from document's relevant agent's custom element reactions stack. (This will be the same element queue as was pushed above.)
            # Invoke custom element reactions in queue.
            # Decrement document's throw-on-dynamic-markup-insertion counter.
            pass
        # If element has an xmlns attribute in the XMLNS namespace whose value is not exactly the same as the element's namespace, that is a parse error. Similarly, if element has an xmlns:xlink attribute in the XMLNS namespace whose value is not the XLink Namespace, that is a parse error.
        # If element is a resettable element and not a form-associated custom element, then invoke its reset algorithm. (This initializes the element's value and checkedness based on the element's attributes.)
        # If element is a form-associated element and not a form-associated custom element, the form element pointer is not null, there is no template element on the stack of open elements, element is either not listed or doesn't have a form attribute, and the intendedParent is in the same tree as the element pointed to by the form element pointer, then associate element with the form element pointed to by the form element pointer and set element's parser inserted flag.
        return element

    def insert_element(self, n: Element):
        insert_loc, insert_node = self.get_insert_loc()
        # If it is not possible to insert element at the adjusted insertion location, abort these steps.
        # If the parser was not created as part of the HTML fragment parsing algorithm, then push a new element queue onto element's relevant agent's custom element reactions stack.
        insert_node.child_nodes.insert(insert_loc, n)
        # If the parser was not created as part of the HTML fragment parsing algorithm, then pop the element queue from element's relevant agent's custom element reactions stack, and invoke custom element reactions in that queue.

    def insert_foreign(
        self, t: Token, namespace: str, only_add_to_element_stack: bool
    ) -> Element:
        _, insert_node = self.get_insert_loc()
        element = self.create_element_for_tok(t, namespace, insert_node)
        if not only_add_to_element_stack:
            self.insert_element(element)
        self.open_element_stack.append(element)
        return element

    def insert_html(self, t: Token) -> Element:
        return self.insert_foreign(t, "html", False)

    def insert_comment(self, t: Token, position=None):
        data = t.data
        assert isinstance(data, str)
        if position is None:
            position = self.get_insert_loc()
        insert_loc, insert_node = position
        insert_node.child_nodes.insert(
            insert_loc, Comment(data, insert_node.owner_document)
        )

    def insert_character(self, t: Token, chars=None):
        assert isinstance(t.data, str)
        data = t.data if chars is None else chars
        insert_loc, insert_node = self.get_insert_loc()
        if isinstance(insert_node, Document):
            return
        prev_node = (
            insert_node.child_nodes[insert_loc - 1]
            if insert_node.has_child_nodes()
            else None
        )
        if isinstance(prev_node, Text):
            prev_node.append_data(data)
        else:
            insert_node.child_nodes.insert(
                insert_loc, Text(data, insert_node.owner_document)
            )

    def tree_contruct(self, token: Token):
        match self.insertion_mode:
            case PState.INITIAL:
                self.insertion_mode_initial(token)
            case PState.BEFORE_HTML:
                self.insertion_mode_before_html(token)
            case PState.BEFORE_HEAD:
                self.insertion_mode_before_head(token)
            case PState.IN_HEAD:
                self.insertion_mode_in_head(token)
            case PState.IN_HEAD_NOSCRIPT:
                self.insertion_mode_in_head_noscript(token)
            case PState.AFTER_HEAD:
                self.insertion_mode_after_head(token)
            case PState.IN_BODY:
                self.insertion_mode_in_body(token)
            case PState.TEXT:
                self.insertion_mode_text(token)
            case PState.IN_TABLE:
                self.insertion_mode_in_table(token)
            case PState.IN_TABLE_TEXT:
                self.insertion_mode_in_table_text(token)
            case PState.IN_CAPTION:
                self.insertion_mode_in_caption(token)
            case PState.IN_COLUMN_GROUP:
                self.insertion_mode_in_column_group(token)
            case PState.IN_TABLE_BODY:
                self.insertion_mode_in_table_body(token)
            case PState.IN_ROW:
                self.insertion_mode_in_row(token)
            case PState.IN_CELL:
                self.insertion_mode_in_cell(token)
            case PState.IN_TEMPLATE:
                self.insertion_mode_in_template(token)
            case PState.AFTER_BODY:
                self.insertion_mode_after_body(token)
            case PState.IN_FRAMESET:
                self.insertion_mode_in_frameset(token)
            case PState.AFTER_FRAMESET:
                self.insertion_mode_after_frameset(token)
            case PState.AFTER_AFTER_BODY:
                self.insertion_mode_after_after_body(token)
            case PState.AFTER_AFTER_FRAMESET:
                self.insertion_mode_after_after_frameset(token)

    def insertion_mode_initial(self, t: Token):
        if t.kind == Tok.CHARACTER:
            assert isinstance(t.data, str)
            if t.data in "\n\r\t\f ":
                return
        elif t.kind == Tok.COMMENT:
            self.insert_comment(t)  # as last child of document object
            return
        elif t.kind == Tok.DOCTYPE:
            assert isinstance(t.data, DoctypeData)
            # if t.data.name != "html" or t.data.public_ident is not None or (t.data.system_ident is not None and t.data.system_ident != "about:legacy-compat"): parseerror
            self.document.append_child(
                DocumentType(
                    t.data.name or "",
                    t.data.public_ident or "",
                    t.data.system_ident or "",
                )
            )
            # Then, if the document is not an iframe srcdoc document, and the parser cannot change the mode flag is false,
            # and the DOCTYPE token matches one of the conditions in the following list, then set the Document to quirks mode:
            # The force-quirks flag is set to on.
            # The name is not "html".
            # The public identifier is set to: "-//W3O//DTD W3 HTML Strict 3.0//EN//"
            # The public identifier is set to: "-/W3C/DTD HTML 4.0 Transitional/EN"
            # The public identifier is set to: "HTML"
            # The system identifier is set to: "http://www.ibm.com/data/dtd/v11/ibmxhtml1-transitional.dtd"
            # The public identifier starts with: "+//Silmaril//dtd html Pro v0r11 19970101//"
            # The public identifier starts with: "-//AS//DTD HTML 3.0 asWedit + extensions//"
            # The public identifier starts with: "-//AdvaSoft Ltd//DTD HTML 3.0 asWedit + extensions//"
            # The public identifier starts with: "-//IETF//DTD HTML 2.0 Level 1//"
            # The public identifier starts with: "-//IETF//DTD HTML 2.0 Level 2//"
            # The public identifier starts with: "-//IETF//DTD HTML 2.0 Strict Level 1//"
            # The public identifier starts with: "-//IETF//DTD HTML 2.0 Strict Level 2//"
            # The public identifier starts with: "-//IETF//DTD HTML 2.0 Strict//"
            # The public identifier starts with: "-//IETF//DTD HTML 2.0//"
            # The public identifier starts with: "-//IETF//DTD HTML 2.1E//"
            # The public identifier starts with: "-//IETF//DTD HTML 3.0//"
            # The public identifier starts with: "-//IETF//DTD HTML 3.2 Final//"
            # The public identifier starts with: "-//IETF//DTD HTML 3.2//"
            # The public identifier starts with: "-//IETF//DTD HTML 3//"
            # The public identifier starts with: "-//IETF//DTD HTML Level 0//"
            # The public identifier starts with: "-//IETF//DTD HTML Level 1//"
            # The public identifier starts with: "-//IETF//DTD HTML Level 2//"
            # The public identifier starts with: "-//IETF//DTD HTML Level 3//"
            # The public identifier starts with: "-//IETF//DTD HTML Strict Level 0//"
            # The public identifier starts with: "-//IETF//DTD HTML Strict Level 1//"
            # The public identifier starts with: "-//IETF//DTD HTML Strict Level 2//"
            # The public identifier starts with: "-//IETF//DTD HTML Strict Level 3//"
            # The public identifier starts with: "-//IETF//DTD HTML Strict//"
            # The public identifier starts with: "-//IETF//DTD HTML//"
            # The public identifier starts with: "-//Metrius//DTD Metrius Presentational//"
            # The public identifier starts with: "-//Microsoft//DTD Internet Explorer 2.0 HTML Strict//"
            # The public identifier starts with: "-//Microsoft//DTD Internet Explorer 2.0 HTML//"
            # The public identifier starts with: "-//Microsoft//DTD Internet Explorer 2.0 Tables//"
            # The public identifier starts with: "-//Microsoft//DTD Internet Explorer 3.0 HTML Strict//"
            # The public identifier starts with: "-//Microsoft//DTD Internet Explorer 3.0 HTML//"
            # The public identifier starts with: "-//Microsoft//DTD Internet Explorer 3.0 Tables//"
            # The public identifier starts with: "-//Netscape Comm. Corp.//DTD HTML//"
            # The public identifier starts with: "-//Netscape Comm. Corp.//DTD Strict HTML//"
            # The public identifier starts with: "-//O'Reilly and Associates//DTD HTML 2.0//"
            # The public identifier starts with: "-//O'Reilly and Associates//DTD HTML Extended 1.0//"
            # The public identifier starts with: "-//O'Reilly and Associates//DTD HTML Extended Relaxed 1.0//"
            # The public identifier starts with: "-//SQ//DTD HTML 2.0 HoTMetaL + extensions//"
            # The public identifier starts with: "-//SoftQuad Software//DTD HoTMetaL PRO 6.0::19990601::extensions to HTML 4.0//"
            # The public identifier starts with: "-//SoftQuad//DTD HoTMetaL PRO 4.0::19971010::extensions to HTML 4.0//"
            # The public identifier starts with: "-//Spyglass//DTD HTML 2.0 Extended//"
            # The public identifier starts with: "-//Sun Microsystems Corp.//DTD HotJava HTML//"
            # The public identifier starts with: "-//Sun Microsystems Corp.//DTD HotJava Strict HTML//"
            # The public identifier starts with: "-//W3C//DTD HTML 3 1995-03-24//"
            # The public identifier starts with: "-//W3C//DTD HTML 3.2 Draft//"
            # The public identifier starts with: "-//W3C//DTD HTML 3.2 Final//"
            # The public identifier starts with: "-//W3C//DTD HTML 3.2//"
            # The public identifier starts with: "-//W3C//DTD HTML 3.2S Draft//"
            # The public identifier starts with: "-//W3C//DTD HTML 4.0 Frameset//"
            # The public identifier starts with: "-//W3C//DTD HTML 4.0 Transitional//"
            # The public identifier starts with: "-//W3C//DTD HTML Experimental 19960712//"
            # The public identifier starts with: "-//W3C//DTD HTML Experimental 970421//"
            # The public identifier starts with: "-//W3C//DTD W3 HTML//"
            # The public identifier starts with: "-//W3O//DTD W3 HTML 3.0//"
            # The public identifier starts with: "-//WebTechs//DTD Mozilla HTML 2.0//"
            # The public identifier starts with: "-//WebTechs//DTD Mozilla HTML//"
            # The system identifier is missing and the public identifier starts with: "-//W3C//DTD HTML 4.01 Frameset//"
            # The system identifier is missing and the public identifier starts with: "-//W3C//DTD HTML 4.01 Transitional//"
            # Otherwise, if the document is not an iframe srcdoc document, and the parser cannot change the mode flag is false, and the DOCTYPE token matches one of the conditions in the following list, then set the Document to limited-quirks mode:
            # The public identifier starts with: "-//W3C//DTD XHTML 1.0 Frameset//"
            # The public identifier starts with: "-//W3C//DTD XHTML 1.0 Transitional//"
            # The system identifier is not missing and the public identifier starts with: "-//W3C//DTD HTML 4.01 Frameset//"
            # The system identifier is not missing and the public identifier starts with: "-//W3C//DTD HTML 4.01 Transitional//"
            # The system identifier and public identifier strings must be compared to the values given in the lists above in an ASCII case-insensitive manner. A system identifier whose value is the empty string is not considered missing for the purposes of the conditions above.
            self.insertion_mode = PState.BEFORE_HTML
            return
        # If the document is not an iframe srcdoc document, then this is a parse error; if the parser cannot change the mode flag is false, set the Document to quirks mode.
        self.insertion_mode = PState.BEFORE_HTML
        self.tree_contruct(t)

    def insertion_mode_before_html(self, t: Token):
        if t.kind == Tok.DOCTYPE:
            # parse error, ignore
            return
        if t.kind == Tok.COMMENT:
            assert isinstance(t.data, str)
            self.document.append_child(Comment(t.data, self.document))
            return
        if t.kind == Tok.CHARACTER:
            assert isinstance(t.data, str)
            if t.data in "\n\r\t\f ":
                return
        if t.kind == Tok.START_TAG:
            assert isinstance(t.data, TagData)
            if t.data.name == "html":
                element = self.create_element_for_tok(t, "html", self.document)
                self.document.append_child(element)
                self.open_element_stack.append(element)
                self.insertion_mode = PState.BEFORE_HEAD
                return
        if t.kind == Tok.END_TAG:
            assert isinstance(t.data, TagData)
            if t.data.name not in ["head", "body", "html", "br"]:
                # parse error, ignore
                return
        element = HTMLHtmlElement()
        element._node_document = self.document
        self.document.append_child(element)
        self.open_element_stack.append(element)
        self.insertion_mode = PState.BEFORE_HEAD
        self.tree_contruct(t)

    def insertion_mode_before_head(self, t: Token):
        if t.kind == Tok.CHARACTER:
            assert isinstance(t.data, str)
            if t.data in "\n\r\t\f ":
                return
        if t.kind == Tok.COMMENT:
            self.insert_comment(t)
            return
        if t.kind == Tok.DOCTYPE:
            # parse error, ignore
            return
        if t.kind == Tok.START_TAG:
            assert isinstance(t.data, TagData)
            if t.data.name == "html":
                self.insertion_mode_in_body(t)
                return
            elif t.data.name == "head":
                self.head_element = self.insert_html(t)
                self.insertion_mode = PState.IN_HEAD
                return
        if t.kind == Tok.END_TAG:
            assert isinstance(t.data, TagData)
            if t.data.name not in ["head", "body", "html", "br"]:
                # parse error, ignore
                return
        self.head_element = self.insert_html(
            Token(Tok.START_TAG, TagData("head", False, []))
        )
        self.insertion_mode = PState.IN_HEAD
        self.tree_contruct(t)

    def text_element_parsing(self, t: Token, kind: TMode):
        self.insert_html(t)
        self.tokenizer.mode = kind
        self.original_insertion_mode = self.insertion_mode
        self.insertion_mode = PState.TEXT

    def insertion_mode_in_head(self, t: Token):
        if is_space_token(t):
            self.insert_character(t)
            return
        if t.kind == Tok.COMMENT:
            self.insert_comment(t)
            return
        if t.kind == Tok.DOCTYPE:
            # parse error, ignore
            return
        if t.kind == Tok.START_TAG:
            assert isinstance(t.data, TagData)
            if t.data.name == "html":
                self.insertion_mode_in_body(t)
                return
            if t.data.name in ["base", "basefont", "bgsound", "link"]:
                self.insert_html(t)
                self.open_element_stack.pop()
                t.data.acknowledge_self_closing()
                return
            if t.data.name == "meta":
                self.insert_html(t)
                self.open_element_stack.pop()
                t.data.acknowledge_self_closing()
                # If the active speculative HTML parser is null, then:
                #   If the element has a charset attribute, and getting an encoding from its value results in an encoding,
                #     and the confidence is currently tentative, then change the encoding to the resulting encoding.
                #   Otherwise, if the element has an http-equiv attribute whose value is an ASCII case-insensitive
                #     match for the string "Content-Type", and the element has a content attribute, and applying the
                #     algorithm for extracting a character encoding from a meta element to that attribute's value returns
                #     an encoding, and the confidence is currently tentative, then change the encoding to the extracted encoding.
                return
            if t.data.name == "title":
                return self.text_element_parsing(t, TMode.RCDATA)
            if (t.data.name == "noscript" and self.scripting_flag) or t.data.name in [
                "noframes",
                "style",
            ]:
                return self.text_element_parsing(t, TMode.RAWTEXT)
            if t.data.name == "noscript" and not self.scripting_flag:
                self.insert_html(t)
                self.insertion_mode = PState.IN_HEAD_NOSCRIPT
                return
            if t.data.name == "script":
                # Run these steps:
                loc = self.get_insert_loc()
                elt = self.create_element_for_tok(t, "html", loc[1])
                # elt.parser_document = document
                # elt.force_async = False
                # if is_fragment_parsing: elt.already_started = True
                self.insert_element(elt)
                self.open_element_stack.append(elt)
                self.tokenizer.mode = TMode.SCRIPTDATA
                self.original_insertion_mode = self.insertion_mode
                self.insertion_mode = PState.TEXT
                return
            if t.data.name == "template":
                # Run these steps:
                # Let templateStartTag be the start tag.
                # Insert a marker at the end of the list of active formatting elements.
                # Set the frameset-ok flag to "not ok".
                # Switch the insertion mode to "in template".
                # Push "in template" onto the stack of template insertion modes so that it is the new current template insertion mode.
                # Let the adjustedInsertionLocation be the appropriate place for inserting a node.
                # Let intendedParent be the element in which the adjustedInsertionLocation finds itself.
                # Let document be intendedParent's node document.
                # If any of the following are false:
                # templateStartTag's shadowrootmode is not in the None state;
                # document's allow declarative shadow roots is true; or
                # the adjusted current node is not the topmost element in the stack of open elements,
                # then insert an HTML element for the token.
                # Otherwise:
                # Let declarativeShadowHostElement be adjusted current node.
                # Let template be the result of insert a foreign element for templateStartTag, with HTML namespace and true.
                # Let mode be templateStartTag's shadowrootmode attribute's value.
                # Let clonable be true if templateStartTag has a shadowrootclonable attribute; otherwise false.
                # Let serializable be true if templateStartTag has a shadowrootserializable attribute; otherwise false.
                # Let delegatesFocus be true if templateStartTag has a shadowrootdelegatesfocus attribute; otherwise false.
                # If declarativeShadowHostElement is a shadow host, then insert an element at the adjusted insertion location with template.
                # Otherwise:
                # Let registry be declarativeShadowHostElement's custom element registry.
                # If templateStartTag has a shadowrootcustomelementregistry attribute, then set registry to null.
                # Attach a shadow root with declarativeShadowHostElement, mode, clonable, serializable, delegatesFocus, "named", and registry.
                # If an exception is thrown, then catch it and:
                # Insert an element at the adjusted insertion location with template.
                # The user agent may report an error to the developer console.
                # Return.
                # Let shadow be declarativeShadowHostElement's shadow root.
                # Set shadow's declarative to true.
                # Set template's template contents property to shadow.
                # Set shadow's available to element internals to true.
                # If templateStartTag has a shadowrootcustomelementregistry attribute, then set shadow's keep custom element registry null to true.
                return
            if t.data.name == "head":
                # parse error, ignore
                return
        if t.kind == Tok.END_TAG:
            assert isinstance(t.data, TagData)
            if t.data.name == "head":
                self.open_element_stack.pop()
                self.insertion_mode = PState.AFTER_HEAD
                return
            if t.data.name == "template":
                # If there is no template element on the stack of open elements, then this is a parse error; ignore the token.
                # Otherwise, run these steps:
                # Generate all implied end tags thoroughly.
                # If the current node is not a template element, then this is a parse error.
                # Pop elements from the stack of open elements until a template element has been popped from the stack.
                # Clear the list of active formatting elements up to the last marker.
                # Pop the current template insertion mode off the stack of template insertion modes.
                # Reset the insertion mode appropriately.
                return
            if t.data.name not in ["body", "html", "br"]:
                return  # parse error, ignore
        self.open_element_stack.pop()
        self.insertion_mode = PState.AFTER_HEAD
        self.tree_contruct(t)

    def insertion_mode_in_head_noscript(self, t: Token):
        if t.kind == Tok.DOCTYPE:
            # parse error. ignore
            return
        if t.kind == Tok.START_TAG:
            assert isinstance(t.data, TagData)
            if t.data.name == "html":
                return self.insertion_mode_in_body(t)
            if t.data.name in [
                "basefont",
                "bgsound",
                "link",
                "meta",
                "noframes",
                "style",
            ]:
                return self.insertion_mode_in_head(t)
            if t.data.name in ["head", "noscript"]:
                return  # parse error, ignore

        if t.kind == Tok.END_TAG:
            assert isinstance(t.data, TagData)
            if t.data.name == "noscript":
                self.open_element_stack.pop()
                self.insertion_mode = PState.IN_HEAD
                return
            if t.data.name != "br":
                return  # parse error, ignore
        if is_space_token(t) or t.kind == Tok.COMMENT:
            return self.insertion_mode_in_head(t)
        # parse error
        self.open_element_stack.pop()
        self.insertion_mode = PState.IN_HEAD
        return self.insertion_mode_in_head(t)

    def insertion_mode_after_head(self, t: Token):
        if is_space_token(t):
            return self.insert_character(t)
        if t.kind == Tok.COMMENT:
            return self.insert_comment(t)
        if t.kind == Tok.DOCTYPE:
            return  # parse error. ignore
        if t.kind == Tok.START_TAG:
            assert isinstance(t.data, TagData)
            if t.data.name == "html":
                return self.insertion_mode_in_body(t)
            if t.data.name == "body":
                self.insert_html(t)
                self.frameset_ok = False
                self.insertion_mode = PState.IN_BODY
                return
            if t.data.name == "frameset":
                self.insert_html(t)
                self.insertion_mode = PState.IN_FRAMESET
                return
            if t.data.name in [
                "base",
                "basefont",
                "bgsound",
                "link",
                "meta",
                "noframes",
                "script",
                "style",
                "template",
                "title",
            ]:
                # parse error
                assert self.head_element is not None
                self.open_element_stack.append(self.head_element)
                self.insertion_mode_in_head(t)
                self.open_element_stack.pop()
                return
            if t.data.name == "head":
                return  # parse error, ignore
        if t.kind == Tok.END_TAG:
            assert isinstance(t.data, TagData)
            if t.data.name == "template":
                return self.insertion_mode_in_head(t)
            if t.data.name not in ["body", "html", "br"]:
                return  # parse error, ignore
        self.insert_html(Token(Tok.START_TAG, TagData("body", False, [])))
        self.insertion_mode = PState.IN_BODY
        return self.insertion_mode_in_body(t)

    def has_element_in_specific_scope(self, kind: str, scope: List[str]) -> bool:
        i = len(self.open_element_stack) - 1
        while True:
            node = self.open_element_stack[i]
            if node.local_name == kind:
                return True
            if node.local_name in scope:
                return False
            i -= 1

    def has_element_in_scope(self, kind: str, add: List[str] = []) -> bool:
        scope = add + [
            "applet",
            "caption",
            "html",
            "table",
            "td",
            "th",
            "marquee",
            "object",
            "select",
            "template",
            # MathML mi mo mn ms mtext annotation-xml
            # SVG foreignObject desc title
        ]
        return self.has_element_in_specific_scope(kind, scope)

    def has_element_in_list_item_scope(self, kind: str) -> bool:
        return self.has_element_in_scope(kind, ["ol", "ul"])

    def has_element_in_button_scope(self, kind: str) -> bool:
        return self.has_element_in_scope(kind, ["button"])

    def has_element_in_table_scope(self, kind: str) -> bool:
        return self.has_element_in_specific_scope(kind, ["html", "table", "template"])

    def generate_implied_end_tags(
        self, thourough: bool = False, exclude: List[str] = []
    ):
        toclose = ["dd", "dt", "li", "optgroup", "option", "p", "rb", "rp", "rt", "rtc"]
        if thourough:
            toclose += [
                "caption",
                "colgroup",
                "tbody",
                "td",
                "tfoot",
                "th",
                "thead",
                "tr",
            ]
        [toclose.remove(e) for e in exclude]
        while self.open_element_stack[-1].local_name in toclose:
            self.open_element_stack.pop()

    def close_p_element(self):
        self.generate_implied_end_tags(exclude=["p"])
        if self.open_element_stack[-1].local_name != "p":
            pass  # parse error
        while self.open_element_stack[-1].local_name != "p":
            self.open_element_stack.pop()
        self.open_element_stack.pop()

    def adoption_agency(self, t: Token):
        pass

    def insertion_mode_in_body(self, t: Token):
        if t.kind == Tok.CHARACTER:
            assert isinstance(t.data, str)
            if t.data == "\0":
                return  # parse error, ignore
            self.reconstruct_active_formatting_elements()
            self.insert_character(t)
            if t.data not in "\n\r\t\f ":
                self.frameset_ok = False
            return
        if t.kind == Tok.COMMENT:
            return self.insert_comment(t)
        if t.kind == Tok.DOCTYPE:
            return  # parse error, ignore
        if t.kind == Tok.EOF:
            #  If the stack of template insertion modes is not empty, then process the token using the rules for the "in template" insertion mode.
            #  Otherwise, follow these steps:
            #  If there is a node in the stack of open elements that is not either a dd element, a dt element, an li element, an optgroup element, an option element, a p element, an rb element, an rp element, an rt element, an rtc element, a tbody element, a td element, a tfoot element, a th element, a thead element, a tr element, the body element, or the html element, then this is a parse error.
            return  # Stop parsing.
        if t.kind == Tok.START_TAG:
            assert isinstance(t.data, TagData)
            if t.data.name == "html":  # parse error
                # If there is a template element on the stack of open elements, then ignore the token.
                top_html = self.open_element_stack[0]
                for a in t.data.attributes:
                    if not top_html.has_attribute(a.name):
                        top_html.set_attribute(a.name, a.value)
                return
            if t.data.name in [
                "base",
                "basefont",
                "bgsound",
                "link",
                "meta",
                "noframes",
                "script",
                "style",
                "template",
                "title",
            ]:
                return self.insertion_mode_in_head(t)
            if t.data.name == "body":  # parse error
                if (
                    len(self.open_element_stack) < 2
                    or self.open_element_stack[1].local_name != "body"
                ):
                    return
                self.frameset_ok = False
                body = self.open_element_stack[1]
                for a in t.data.attributes:
                    if not body.has_attribute(a.name):
                        body.set_attribute(a.name, a.value)
                return
            if t.data.name == "frameset":  # parse error
                if (
                    len(self.open_element_stack) < 2
                    or self.open_element_stack[1].local_name != "body"
                ):
                    return
                if not self.frameset_ok:
                    return
                if self.open_element_stack[1].parent_element is not None:
                    self.open_element_stack[1].parent_element.remove_child(
                        self.open_element_stack[1]
                    )
                while len(self.open_element_stack) > 1:
                    self.open_element_stack.pop()
                self.insert_html(t)
                self.insertion_mode = PState.IN_FRAMESET
                return
            if t.data.name in [
                "address",
                "article",
                "aside",
                "blockquote",
                "center",
                "details",
                "dialog",
                "dir",
                "div",
                "dl",
                "fieldset",
                "figcaption",
                "figure",
                "footer",
                "header",
                "hgroup",
                "main",
                "menu",
                "nav",
                "ol",
                "p",
                "search",
                "section",
                "summary",
                "ul",
            ]:
                if self.has_element_in_button_scope("p"):
                    self.close_p_element()
                self.insert_html(t)
                return
            if t.data.name in ["h1", "h2", "h3", "h4", "h5", "h6"]:
                if self.has_element_in_button_scope("p"):
                    self.close_p_element()
                if self.open_element_stack[-1].local_name in [
                    "h1",
                    "h2",
                    "h3",
                    "h4",
                    "h5",
                    "h6",
                ]:
                    # parse error
                    self.open_element_stack.pop()
                self.insert_html(t)
                return
            if t.data.name in ["pre", "listing"]:
                if self.has_element_in_button_scope("p"):
                    self.close_p_element()
                self.insert_html(t)
                #  If the next token is a U+000A LINE FEED (LF) character token, then ignore that
                #  token and move on to the next one. (Newlines at the start of pre blocks are ignored as an authoring convenience.)
                self.frameset_ok = False
                return
            if t.data.name == "form":
                #  If the form element pointer is not null, and there is no template element on the stack of open elements,
                #  then this is a parse error; ignore the token.
                #  Otherwise:
                if self.has_element_in_button_scope("p"):
                    self.close_p_element()
                self.insert_html(t)
                #  if there is no template element on the stack of open elements, set the form element pointer to point to the element created.
                return
            if t.data.name == "li":
                self.frameset_ok = False
                i = len(self.open_element_stack) - 1
                while False:  # TODO: true
                    node = self.open_element_stack[i]
                    # If node is an li element, then run these substeps:
                    #   Generate implied end tags, except for li elements.
                    #   If the current node is not an li element, then this is a parse error.
                    #   Pop elements from the stack of open elements until an li element has been popped from the stack.
                    #   Jump to the step labeled done below.
                    # If node is in the special category, but is not an address, div, or p element, then jump to the step labeled done below.
                    i -= 1
                # If the stack of open elements has a p element in button scope, then close a p element.
                self.insert_html(t)
                return
            if t.data.name in ["dd", "dt"]:
                self.frameset_ok = False
                #  Initialize node to be the current node (the bottommost node of the stack).
                #  Loop: If node is a dd element, then run these substeps:
                #  Generate implied end tags, except for dd elements.
                #  If the current node is not a dd element, then this is a parse error.
                #  Pop elements from the stack of open elements until a dd element has been popped from the stack.
                #  Jump to the step labeled done below.
                #  If node is a dt element, then run these substeps:
                #  Generate implied end tags, except for dt elements.
                #  If the current node is not a dt element, then this is a parse error.
                #  Pop elements from the stack of open elements until a dt element has been popped from the stack.
                #  Jump to the step labeled done below.
                #  If node is in the special category, but is not an address, div, or p element, then jump to the step labeled done below.
                #  Otherwise, set node to the previous entry in the stack of open elements and return to the step labeled loop.
                #  Done: If the stack of open elements has a p element in button scope, then close a p element.
                #  Finally, insert an HTML element for the token.
                return
            if t.data.name == "plaintext":
                if self.has_element_in_button_scope("p"):
                    self.close_p_element()
                self.insert_html(t)
                self.tokenizer.mode = TMode.PLAINTEXT
                return
            if t.data.name == "button":
                if self.has_element_in_scope("button"):
                    # parse error
                    self.generate_implied_end_tags()
                    while self.open_element_stack[-1].local_name != "button":
                        self.open_element_stack.pop()
                    self.open_element_stack.pop()
                self.reconstruct_active_formatting_elements()
                self.insert_html(t)
                self.frameset_ok = False
                return
            if t.data.name == "a":
                #  If the list of active formatting elements contains an a element between the end of the list and the last marker
                #  on the list (or the start of the list if there is no marker on the list), then this is a parse error; run the adoption agency algorithm for the token, then remove that element from the list of active formatting elements and the stack of open elements if the adoption agency algorithm didn't already remove it (it might not have if the element is not in table scope).
                self.reconstruct_active_formatting_elements()
                elt = self.insert_html(t)
                self.push_formatting_element(elt, t)
                return
            if t.data.name in [
                "b",
                "big",
                "code",
                "em",
                "font",
                "i",
                "s",
                "small",
                "strike",
                "strong",
                "tt",
                "u",
            ]:
                self.reconstruct_active_formatting_elements()
                elt = self.insert_html(t)
                self.push_formatting_element(elt, t)
                return
            if t.data.name == "nobr":
                self.reconstruct_active_formatting_elements()
                #  If the stack of open elements has a nobr element in scope, then this is a parse error; run the adoption agency algorithm for the token, then once again reconstruct the active formatting elements, if any.
                elt = self.insert_html(t)
                self.push_formatting_element(elt, t)
                return
            if t.data.name in ["applet", "marquee", "object"]:
                self.reconstruct_active_formatting_elements()
                self.insert_html(t)
                #  Insert a marker at the end of the list of active formatting elements.
                self.frameset_ok = False
                return
            if t.data.name == "table":
                if self.document._mode == "quirks" and self.has_element_in_button_scope(
                    "p"
                ):
                    self.close_p_element()
                self.insert_html(t)
                self.frameset_ok = False
                self.insertion_mode = PState.IN_TABLE
                return
            if t.data.name in ["area", "br", "embed", "img", "keygen", "wbr"]:
                self.reconstruct_active_formatting_elements()
                self.insert_html(t)
                self.open_element_stack.pop()
                t.data.acknowledge_self_closing()
                self.frameset_ok = False
                return
            if t.data.name == "input":
                if self.is_fragment_parsing:  # and the context element passed to that algorithm is a select element:
                    return  # parse error, ignore
                if self.has_element_in_scope("select"):
                    # parse error
                    while self.open_element_stack[-1].local_name != "select":
                        self.open_element_stack.pop()
                    self.open_element_stack.pop()
                self.reconstruct_active_formatting_elements()
                self.insert_html(t)
                self.open_element_stack.pop()
                t.data.acknowledge_self_closing()
                #  If the token does not have an attribute with the name "type", or if it does, but that attribute's value is not an ASCII case-insensitive match for the string "hidden", then: set the frameset-ok flag to "not ok".
                return
            if t.data.name in ["param", "source", "track"]:
                self.insert_html(t)
                self.open_element_stack.pop()
                t.data.acknowledge_self_closing()
                return
            if t.data.name == "hr":
                if self.has_element_in_button_scope("p"):
                    self.close_p_element()
                if self.has_element_in_scope("select"):
                    self.generate_implied_end_tags()
                    if self.has_element_in_scope("option") or self.has_element_in_scope(
                        "optgroup"
                    ):
                        pass  # parse error
                self.insert_html(t)
                self.open_element_stack.pop()
                t.data.acknowledge_self_closing()
                self.frameset_ok = False
                return
            if t.data.name == "image":
                #  Parse error.
                t.data.name = "img"
                self.insertion_mode_in_body(t)
                return
            if t.data.name == "textarea":
                self.insert_html(t)
                #  If the next token is a U+000A LINE FEED (LF) character token, then ignore that token and move on to the next one. (Newlines at the start of textarea elements are ignored as an authoring convenience.)
                self.original_insertion_mode = self.insertion_mode
                self.insertion_mode = PState.TEXT
                self.frameset_ok = False
                self.tokenizer.mode = TMode.RCDATA
                return
            if t.data.name == "xmp":
                if self.has_element_in_button_scope("p"):
                    self.close_p_element()
                self.reconstruct_active_formatting_elements()
                self.frameset_ok = False
                self.text_element_parsing(t, TMode.RAWTEXT)
                return
            if t.data.name == "iframe":
                self.frameset_ok = False
                self.text_element_parsing(t, TMode.RAWTEXT)
                return
            if (
                t.data.name == "noembed"
                or t.data.name == "noscript"
                and self.scripting_flag
            ):
                self.text_element_parsing(t, TMode.RAWTEXT)
                return
            if t.data.name == "select":
                #  If the parser was created as part of the HTML fragment parsing algorithm (fragment case) and the context element passed to that algorithm is a select element:
                #  Parse error.
                #  Ignore the token.
                #  Otherwise, if the stack of open elements has a select element in scope:
                #  Parse error.
                #  Ignore the token.
                #  Pop elements from the stack of open elements until a select element has been popped from the stack.
                #  Otherwise:
                #  Reconstruct the active formatting elements, if any.
                #  Insert an HTML element for the token.
                #  Set the frameset-ok flag to "not ok".
                return
            if t.data.name == "option":
                #  If the stack of open elements has a select element in scope:
                #  Generate implied end tags except for optgroup elements.
                #  If the stack of open elements has an option element in scope, then this is a parse error.
                #  Otherwise:
                #  If the current node is an option element, then pop the current node off the stack of open elements.
                #  Reconstruct the active formatting elements, if any.
                #  Insert an HTML element for the token.
                return
            if t.data.name == "optgroup":
                #  If the stack of open elements has a select element in scope:
                #  Generate implied end tags.
                #  If the stack of open elements has an option element in scope or has an optgroup element in scope, then this is a parse error.
                #  Otherwise, if the current node is an option element, then pop the current node from the stack of open elements.
                #  Reconstruct the active formatting elements, if any.
                #  Insert an HTML element for the token.
                return
            if t.data.name in ["rb", "rtc"]:
                #  If the stack of open elements has a ruby element in scope, then generate implied end tags. If the current node is not now a ruby element, this is a parse error.
                #  Insert an HTML element for the token.
                return
            if t.data.name in ["rp", "rt"]:
                #  If the stack of open elements has a ruby element in scope, then generate implied end tags, except for rtc elements. If the current node is not now a rtc element or a ruby element, this is a parse error.
                #  Insert an HTML element for the token.
                return
            if t.data.name == "math":
                self.reconstruct_active_formatting_elements()
                #  Adjust MathML attributes for the token. (This fixes the case of MathML attributes that are not all lowercase.)
                #  Adjust foreign attributes for the token. (This fixes the use of namespaced attributes, in particular XLink.)
                self.insert_foreign(t, "MathML", False)
                if t.data.self_closing:
                    self.open_element_stack.pop()
                    t.data.acknowledge_self_closing()
                return
            if t.data.name == "svg":
                self.reconstruct_active_formatting_elements()
                #  Adjust SVG attributes for the token. (This fixes the case of SVG attributes that are not all lowercase.)
                #  Adjust foreign attributes for the token. (This fixes the use of namespaced attributes, in particular XLink in SVG.)
                self.insert_foreign(t, "SVG", False)
                if t.data.self_closing:
                    self.open_element_stack.pop()
                    t.data.acknowledge_self_closing()
                return
            if t.data.name in [
                "caption",
                "col",
                "colgroup",
                "frame",
                "head",
                "tbody",
                "td",
                "tfoot",
                "th",
                "thead",
                "tr",
            ]:
                return  # parse error, ignore
            self.reconstruct_active_formatting_elements()
            self.insert_html(t)
        if t.kind == Tok.END_TAG:
            assert isinstance(t.data, TagData)
            if t.data.name == "template":
                return self.insertion_mode_in_head(t)
            if t.data.name == "body":
                if self.has_element_in_scope("body"):
                    return  # parse error, ignore
                #  Otherwise, if there is a node in the stack of open elements that is not either a dd element, a dt element, an li element, an optgroup element, an option element, a p element, an rb element, an rp element, an rt element, an rtc element, a tbody element, a td element, a tfoot element, a th element, a thead element, a tr element, the body element, or the html element, then this is a parse error.
                self.insertion_mode = PState.AFTER_BODY
                return
            if t.data.name == "html":
                if self.has_element_in_scope("body"):
                    return  # parse error, ignore
                #  Otherwise, if there is a node in the stack of open elements that is not either a dd element, a dt element, an li element, an optgroup element, an option element, a p element, an rb element, an rp element, an rt element, an rtc element, a tbody element, a td element, a tfoot element, a th element, a thead element, a tr element, the body element, or the html element, then this is a parse error.
                self.insertion_mode = PState.AFTER_BODY
                self.insertion_mode_after_body(t)
                return
            if t.data.name in [
                "address",
                "article",
                "aside",
                "blockquote",
                "button",
                "center",
                "details",
                "dialog",
                "dir",
                "div",
                "dl",
                "fieldset",
                "figcaption",
                "figure",
                "footer",
                "header",
                "hgroup",
                "listing",
                "main",
                "menu",
                "nav",
                "ol",
                "pre",
                "search",
                "section",
                "select",
                "summary",
                "ul",
            ]:
                if not self.has_element_in_scope(t.data.name):
                    return  # parse error, ignore
                self.generate_implied_end_tags()
                if self.open_element_stack[-1].local_name != t.data.name:
                    pass  # parse error
                while self.open_element_stack[-1].local_name != t.data.name:
                    self.open_element_stack.pop()
                self.open_element_stack.pop()
                return
            if t.data.name == "form":
                #  If there is no template element on the stack of open elements, then run these substeps:
                #  Let node be the element that the form element pointer is set to, or null if it is not set to an element.
                #  Set the form element pointer to null.
                #  If node is null or if the stack of open elements does not have node in scope, then this is a parse error; return and ignore the token.
                #  Generate implied end tags.
                #  If the current node is not node, then this is a parse error.
                #  Remove node from the stack of open elements.
                #  If there is a template element on the stack of open elements, then run these substeps instead:
                #  If the stack of open elements does not have a form element in scope, then this is a parse error; return and ignore the token.
                #  Generate implied end tags.
                #  If the current node is not a form element, then this is a parse error.
                #  Pop elements from the stack of open elements until a form element has been popped from the stack.
                return
            if t.data.name == "p":
                if self.has_element_in_button_scope("p"):
                    # parse error
                    self.insert_html(Token(Tok.START_TAG, TagData("p", False, [])))
                self.close_p_element()
                return
            if t.data.name == "li":
                if not self.has_element_in_list_item_scope("li"):
                    return  # parse error, ignore
                self.generate_implied_end_tags(exclude=["li"])
                if self.open_element_stack[-1].local_name != "li":
                    pass  # parse error
                while self.open_element_stack[-1].local_name != "li":
                    self.open_element_stack.pop()
                self.open_element_stack.pop()
                return
            if t.data.name in ["dd", "dt"]:
                if not self.has_element_in_scope(t.data.name):
                    return  # parse error, ignore
                self.generate_implied_end_tags(exclude=[t.data.name])
                if self.open_element_stack[-1].local_name != t.data.name:
                    pass  # parse error
                while self.open_element_stack[-1].local_name != t.data.name:
                    self.open_element_stack.pop()
                self.open_element_stack.pop()
                return
            if t.data.name in ["h1", "h2", "h3", "h4", "h5", "h6"]:
                if not self.has_element_in_scope(t.data.name):
                    return  # parse error, ignore
                self.generate_implied_end_tags()
                if self.open_element_stack[-1].local_name != t.data.name:
                    pass  # parse error
                while self.open_element_stack[-1].local_name not in [
                    "h1",
                    "h2",
                    "h3",
                    "h4",
                    "h5",
                    "h6",
                ]:
                    self.open_element_stack.pop()
                self.open_element_stack.pop()
                return
            if t.data.name in [
                "a",
                "b",
                "big",
                "code",
                "em",
                "font",
                "i",
                "nobr",
                "s",
                "small",
                "strike",
                "strong",
                "tt",
                "u",
            ]:
                self.adoption_agency(t)
                return
            if t.data.name in ["applet", "marquee", "object"]:
                if not self.has_element_in_scope(t.data.name):
                    return  # parse error, ignore
                self.generate_implied_end_tags()
                if self.open_element_stack[-1].local_name != t.data.name:
                    pass  # parse error
                while self.open_element_stack[-1].local_name != t.data.name:
                    self.open_element_stack.pop()
                self.open_element_stack.pop()
                #  Clear the list of active formatting elements up to the last marker.
                return
            if t.data.name == "br":  # Parse error
                t.data.attributes = []
                t.kind = Tok.START_TAG
                return self.insertion_mode_in_body(t)
            if t.data.name == "option":
                #  Let option be the first option element in the stack of open elements.
                #  Run the steps for "any other end tag."
                #  If option is no longer in the stack of open elements, then run maybe clone an option into selectedcontent given option.
                return
            i = len(self.open_element_stack) - 1
            while True:
                node = self.open_element_stack[i]
                if node.tag_name == t.data.name:
                    self.generate_implied_end_tags(exclude=[t.data.name])
                    if node != self.open_element_stack[-1]:
                        pass  # parse error
                    self.open_element_stack = self.open_element_stack[:i]
                    return
                #  if node is in the special category, then this is a parse error; ignore the token, and return.
                i -= 1

    def insertion_mode_text(self, t: Token):
        if t.kind == Tok.CHARACTER:
            return self.insert_character(t)
        if t.kind == Tok.EOF:  # parse error
            if self.open_element_stack[-1].tag_name == "script":
                # self.open_element_stack[-1].already_started = True
                pass
            self.open_element_stack.pop()
            self.insertion_mode = self.original_insertion_mode
            return self.tree_contruct(t)
        if t.kind == Tok.START_TAG:
            assert isinstance(t.data, TagData)
            if t.data.name == "script":
                # If the active speculative HTML parser is null and the JavaScript execution context stack is empty, then perform a microtask checkpoint.
                # Let script be the current node (which will be a script element).
                # Pop the current node off the stack of open elements.
                # Switch the insertion mode to the original insertion mode.
                # Let the old insertion point have the same value as the current insertion point. Let the insertion point be just before the next input character.
                # Increment the parser's script nesting level by one.
                # If the active speculative HTML parser is null, then prepare the script element script. This might cause some script to execute, which might cause new characters to be inserted into the tokenizer, and might cause the tokenizer to output more tokens, resulting in a reentrant invocation of the parser.
                # Decrement the parser's script nesting level by one. If the parser's script nesting level is zero, then set the parser pause flag to false.
                # Let the insertion point have the value of the old insertion point. (In other words, restore the insertion point to its previous value. This value might be the "undefined" value.)
                # At this stage, if the pending parsing-blocking script is not null, then:
                # If the script nesting level is not zero:
                # Set the parser pause flag to true, and abort the processing of any nested invocations of the tokenizer, yielding control back to the caller. (Tokenization will resume when the caller returns to the "outer" tree construction stage.)
                # The tree construction stage of this particular parser is being called reentrantly, say from a call to document.write().
                # Otherwise:
                # While the pending parsing-blocking script is not null:
                # Let the script be the pending parsing-blocking script.
                # Set the pending parsing-blocking script to null.
                # Block the tokenizer for this instance of the HTML parser, such that the event loop will not run tasks that invoke the tokenizer.
                # If the parser's Document has a style sheet that is blocking scripts or the script's ready to be parser-executed is false: spin the event loop until the parser's Document has no style sheet that is blocking scripts and the script's ready to be parser-executed becomes true.
                # If this parser has been aborted in the meantime, return.
                # This could happen if, e.g., while the spin the event loop algorithm is running, the Document gets destroyed, or the document.open() method gets invoked on the Document.
                # Stop the speculative HTML parser for this instance of the HTML parser.
                # Unblock the tokenizer for this instance of the HTML parser, such that tasks that invoke the tokenizer can again be run.
                # Let the insertion point be just before the next input character.
                # Increment the parser's script nesting level by one (it should be zero before this step, so this sets it to one).
                # Execute the script element the script.
                # Decrement the parser's script nesting level by one. If the parser's script nesting level is zero (which it always should be at this point), then set the parser pause flag to false.
                # Let the insertion point be undefined again.
                return
        if t.kind == Tok.END_TAG:
            self.open_element_stack.pop()
            self.insertion_mode = self.original_insertion_mode
            return

    def insertion_mode_in_table(self, t: Token):
        if t.kind == Tok.CHARACTER:
            if self.open_element_stack[-1].local_name in [
                "table",
                "tbody",
                "template",
                "tfoot",
                "thead",
                "tr",
            ]:
                # Let the pending table character tokens be an empty list of tokens.
                self.original_insertion_mode = self.insertion_mode
                self.insertion_mode = PState.IN_TABLE_TEXT
                return self.insertion_mode_in_table_text(t)
        if t.kind == Tok.COMMENT:
            return self.insert_comment(t)
        if t.kind == Tok.DOCTYPE:
            return  # parse error, ignore
        if t.kind == Tok.START_TAG:
            assert isinstance(t.data, TagData)
            if t.data.name == "caption":
                self.clear_stack_to_table_body_ctx()
                # Insert a marker at the end of the list of active formatting elements.
                self.insert_html(t)
                self.insertion_mode = PState.IN_CAPTION
                return
            if t.data.name == "colgroup":
                self.clear_stack_to_table_body_ctx()
                self.insert_html(t)
                self.insertion_mode = PState.IN_COLUMN_GROUP
                return
            if t.data.name == "col":
                self.clear_stack_to_table_body_ctx()
                self.insert_html(Token(Tok.START_TAG, TagData("colgroup", False, [])))
                self.insertion_mode = PState.IN_COLUMN_GROUP
                return self.insertion_mode_in_column_group(t)
            if t.data.name in ["tbody", "tfoot", "thead"]:
                self.clear_stack_to_table_body_ctx()
                self.insert_html(t)
                self.insertion_mode = PState.IN_TABLE_BODY
                return
            if t.data.name in ["td", "th", "tr"]:
                self.clear_stack_to_table_body_ctx()
                self.insert_html(Token(Tok.START_TAG, TagData("tbody", False, [])))
                self.insertion_mode = PState.IN_TABLE_BODY
                return self.insertion_mode_in_table_body(t)
            if t.data.name == "table":  # Parse error.
                if not self.has_element_in_table_scope("table"):
                    return  # ignore
                while self.open_element_stack[-1].local_name == "table":
                    self.open_element_stack.pop()
                self.open_element_stack.pop()
                self.reset_insertion_mode()
                return self.tree_contruct(t)
            if t.data.name in ["style", "script", "template"]:
                return self.insertion_mode_in_head(t)
            if t.data.name == "input":
                # If the token does not have an attribute with the name "type", or if it does, but that attribute's value is not an ASCII case-insensitive match for the string "hidden", then: act as described in the "anything else" entry below.
                # Otherwise:
                # Parse error.
                # Insert an HTML element for the token.
                # Pop that input element off the stack of open elements.
                # Acknowledge the token's self-closing flag, if it is set.
                return
            if t.data.name == "form":
                # Parse error.
                # If there is a template element on the stack of open elements, or if the form element pointer is not null, ignore the token.
                # Otherwise:
                # Insert an HTML element for the token, and set the form element pointer to point to the element created.
                # Pop that form element off the stack of open elements.
                # An end-of-file token
                # Process the token using the rules for the "in body" insertion mode.
                return
        if t.kind == Tok.END_TAG:
            assert isinstance(t.data, TagData)
            if t.data.name == "table":
                if not self.has_element_in_table_scope("table"):
                    return  # parse error, ignore
                while self.open_element_stack[-1].local_name == "table":
                    self.open_element_stack.pop()
                self.open_element_stack.pop()
                self.reset_insertion_mode()
                return
            if t.data.name in [
                "body",
                "caption",
                "col",
                "colgroup",
                "html",
                "tbody",
                "td",
                "tfoot",
                "th",
                "thead",
                "tr",
            ]:
                return  # parse error, ignore
            if t.data.name == "template":
                return self.insertion_mode_in_head(t)
        # parse error
        self.foster_parenting = True
        self.insertion_mode_in_body(t)
        self.foster_parenting = False

    def insertion_mode_in_table_text(self, t: Token):
        if t.kind == Tok.CHARACTER:
            assert isinstance(t.data, str)
            if t.data == "\0":
                return  # parse error, ignore
            # Append the character token to the pending table character tokens list.
            return
        # If any of the tokens in the pending table character tokens list are character tokens that are not ASCII whitespace, then this is a parse error: reprocess the character tokens in the pending table character tokens list using the rules given in the "anything else" entry in the "in table" insertion mode.
        # Otherwise, insert the characters given by the pending table character tokens list.
        self.insertion_mode = self.original_insertion_mode
        self.tree_contruct(t)

    def insertion_mode_in_caption(self, t: Token):
        if t.kind == Tok.START_TAG:
            assert isinstance(t.data, TagData)
            if t.data.name in [
                "caption",
                "col",
                "colgroup",
                "tbody",
                "td",
                "tfoot",
                "th",
                "thead",
                "tr",
            ]:
                #  If the stack of open elements does not have a caption element in table scope, this is a parse error; ignore the token. (fragment case)
                #  Otherwise:
                #  Generate implied end tags.
                #  Now, if the current node is not a caption element, then this is a parse error.
                #  Pop elements from this stack until a caption element has been popped from the stack.
                #  Clear the list of active formatting elements up to the last marker.
                #  Switch the insertion mode to "in table".
                #  Reprocess the token.
                return
        if t.kind == Tok.END_TAG:
            assert isinstance(t.data, TagData)
            if t.data.name == "caption":
                #  If the stack of open elements does not have a caption element in table scope, this is a parse error; ignore the token. (fragment case)
                #  Otherwise:
                #  Generate implied end tags.
                #  Now, if the current node is not a caption element, then this is a parse error.
                #  Pop elements from this stack until a caption element has been popped from the stack.
                #  Clear the list of active formatting elements up to the last marker.
                #  Switch the insertion mode to "in table".
                return
            if t.data.name == "table":
                #  If the stack of open elements does not have a caption element in table scope, this is a parse error; ignore the token. (fragment case)
                #  Otherwise:
                #  Generate implied end tags.
                #  Now, if the current node is not a caption element, then this is a parse error.
                #  Pop elements from this stack until a caption element has been popped from the stack.
                #  Clear the list of active formatting elements up to the last marker.
                #  Switch the insertion mode to "in table".
                #  Reprocess the token.
                return
            if t.data.name in [
                "body",
                "col",
                "colgroup",
                "html",
                "tbody",
                "td",
                "tfoot",
                "th",
                "thead",
                "tr",
            ]:
                return  # parse error, ignore
        self.insertion_mode_in_body(t)

    def insertion_mode_in_column_group(self, t: Token):
        if is_space_token(t):
            return self.insert_character(t)
        if t.kind == Tok.COMMENT:
            return self.insert_comment(t)
        if t.kind == Tok.DOCTYPE:
            return  # parse error, ignore
        if t.kind == Tok.START_TAG:
            assert isinstance(t.data, TagData)
            if t.data.name == "html":
                return self.insertion_mode_in_body(t)
            if t.data.name == "col":
                self.insert_html(t)
                self.open_element_stack.pop()
                # Acknowledge the token's self-closing flag, if it is set.
                return
            if t.data.name == "template":
                return self.insertion_mode_in_head(t)
        if t.kind == Tok.END_TAG:
            assert isinstance(t.data, TagData)
            if t.data.name == "colgroup":
                if self.open_element_stack[-1].local_name != "colgroup":
                    return  # parse error, ignore
                self.open_element_stack.pop()
                self.insertion_mode = PState.IN_TABLE
            if t.data.name == "col":
                return  # parse error, ignore
            if t.data.name == "template":
                return self.insertion_mode_in_head(t)
        if t.kind == Tok.EOF:
            return self.insertion_mode_in_body(t)
        if self.open_element_stack[-1].local_name != "colgroup":
            return  # parse error, ignore
        self.open_element_stack.pop()
        self.insertion_mode = PState.IN_TABLE
        self.insertion_mode_in_table(t)

    def insertion_mode_in_table_body(self, t: Token):
        if t.kind == Tok.START_TAG:
            assert isinstance(t.data, TagData)
            if t.data.name == "tr":
                self.clear_stack_to_table_body_ctx()
                self.insert_html(t)
                self.insertion_mode = PState.IN_ROW
                return
            if t.data.name in ["th", "td"]:  #  Parse error.
                self.clear_stack_to_table_body_ctx()
                self.insert_html(Token(Tok.START_TAG, TagData("tr", False, [])))
                self.insertion_mode = PState.IN_ROW
                return self.insertion_mode_in_row(t)
            if t.data.name in ["caption", "col", "colgroup", "tbody", "tfoot", "thead"]:
                #  If the stack of open elements does not have a tbody, thead, or tfoot element in table scope, this is a parse error; ignore the token.
                self.clear_stack_to_table_body_ctx()
                self.open_element_stack.pop()
                self.insertion_mode = PState.IN_TABLE
                return self.insertion_mode_in_table(t)
        if t.kind == Tok.END_TAG:
            assert isinstance(t.data, TagData)
            if t.data.name in ["tbody", "tfoot", "thead"]:
                #  If the stack of open elements does not have an element in table scope that is an HTML element with the same tag name as the token, this is a parse error; ignore the token.
                self.clear_stack_to_table_body_ctx()
                self.open_element_stack.pop()
                self.insertion_mode = PState.IN_TABLE
                return
            if t.data.name == "table":
                #  If the stack of open elements does not have a tbody, thead, or tfoot element in table scope, this is a parse error; ignore the token.
                self.clear_stack_to_table_body_ctx()
                self.open_element_stack.pop()
                self.insertion_mode = PState.IN_TABLE
                return self.insertion_mode_in_table(t)
            if t.data.name in [
                "body",
                "caption",
                "col",
                "colgroup",
                "html",
                "td",
                "th",
                "tr",
            ]:
                return  # parse error, ignore
        self.insertion_mode_in_table(t)

    def clear_stack_to_table_body_ctx(self):
        while self.open_element_stack[-1].local_name not in [
            "tbody",
            "tfoot",
            "thead",
            "template",
            "html",
        ]:
            self.open_element_stack.pop()

    def clear_stack_to_table_row_ctx(self):
        while self.open_element_stack[-1].local_name not in ["tr", "template", "html"]:
            self.open_element_stack.pop()

    def table_close_cell(self):
        pass
        #  Where the steps above say to close the cell, they mean to run the following algorithm:
        #  Generate implied end tags.
        #  If the current node is not now a td element or a th element, then this is a parse error.
        #  Pop elements from the stack of open elements until a td element or a th element has been popped from the stack.
        #  Clear the list of active formatting elements up to the last marker.
        #  Switch the insertion mode to "in row".
        #  The stack of open elements cannot have both a td and a th element in table scope at the same time, nor can it have neither when the close the cell algorithm is invoked.

    def insertion_mode_in_row(self, t: Token):
        if t.kind == Tok.START_TAG:
            assert isinstance(t.data, TagData)
            if t.data.name in ["th", "td"]:
                self.clear_stack_to_table_row_ctx()
                self.insert_html(t)
                self.insertion_mode = PState.IN_CELL
                # Insert a marker at the end of the list of active formatting elements.
                return
            if t.data.name in [
                "caption",
                "col",
                "colgroup",
                "tbody",
                "tfoot",
                "thead",
                "tr",
            ]:
                # If the stack of open elements does not have a tr element in table scope, this is a parse error; ignore the token.
                self.clear_stack_to_table_row_ctx()
                self.open_element_stack.pop()
                self.insertion_mode = PState.IN_TABLE_BODY
                return self.insertion_mode_in_table_body(t)
        if t.kind == Tok.END_TAG:
            assert isinstance(t.data, TagData)
            if t.data.name == "table":
                # If the stack of open elements does not have a tr element in table scope, this is a parse error; ignore the token.
                self.clear_stack_to_table_row_ctx()
                self.open_element_stack.pop()
                self.insertion_mode = PState.IN_TABLE_BODY
                return self.insertion_mode_in_table_body(t)
            if t.data.name == "tr":
                # If the stack of open elements does not have a tr element in table scope, this is a parse error; ignore the token.
                self.clear_stack_to_table_row_ctx()
                self.open_element_stack.pop()
                self.insertion_mode = PState.IN_TABLE_BODY
                return
            if t.data.name in ["tbody", "tfoot", "thead"]:
                # If the stack of open elements does not have an element in table scope that is an HTML element with the same tag name as the token, this is a parse error; ignore the token.
                # If the stack of open elements does not have a tr element in table scope, ignore the token.
                self.clear_stack_to_table_row_ctx()
                self.open_element_stack.pop()
                self.insertion_mode = PState.IN_TABLE_BODY
                return self.insertion_mode_in_table_body(t)
            if t.data.name in [
                "body",
                "caption",
                "col",
                "colgroup",
                "html",
                "td",
                "th",
            ]:
                return  # parse error, ignore
        self.insertion_mode_in_table(t)

    def insertion_mode_in_cell(self, t: Token):
        if t.kind == Tok.START_TAG:
            assert isinstance(t.data, TagData)
            if t.data.name in [
                "caption",
                "col",
                "colgroup",
                "tbody",
                "td",
                "tfoot",
                "th",
                "thead",
                "tr",
            ]:
                # Assert: The stack of open elements has a td or th element in table scope.
                self.table_close_cell()
                self.tree_contruct(t)
        if t.kind == Tok.END_TAG:
            assert isinstance(t.data, TagData)
            if t.data.name in ["td", "th"]:
                # If the stack of open elements does not have an element in table scope that is an HTML element with the same tag name as that of the token, then this is a parse error; ignore the token.
                # Otherwise:
                # Generate implied end tags.
                # Now, if the current node is not an HTML element with the same tag name as the token, then this is a parse error.
                while self.open_element_stack[-1].local_name != t.data.name:
                    self.open_element_stack.pop()
                self.open_element_stack.pop()
                # Clear the list of active formatting elements up to the last marker.
                self.insertion_mode = PState.IN_ROW
                return
            if t.data.name in ["body", "caption", "col", "colgroup", "html"]:
                return  # parse error, ignore
            if t.data.name in ["table", "tbody", "tfoot", "thead", "tr"]:
                # If the stack of open elements does not have an element in table scope that is an HTML element with the same tag name as that of the token, then this is a parse error; ignore the token.
                self.table_close_cell()
                self.tree_contruct(t)
        self.insertion_mode_in_body(t)

    def insertion_mode_in_template(self, t: Token):
        pass
        # A character token
        # A comment token
        # A DOCTYPE token
        #  Process the token using the rules for the "in body" insertion mode.
        # A start tag whose tag name is one of: "base", "basefont", "bgsound", "link", "meta", "noframes", "script", "style", "template", "title"
        # An end tag whose tag name is "template"
        #  Process the token using the rules for the "in head" insertion mode.
        # A start tag whose tag name is one of: "caption", "colgroup", "tbody", "tfoot", "thead"
        #  Pop the current template insertion mode off the stack of template insertion modes.
        #  Push "in table" onto the stack of template insertion modes so that it is the new current template insertion mode.
        #  Switch the insertion mode to "in table", and reprocess the token.
        # A start tag whose tag name is "col"
        #  Pop the current template insertion mode off the stack of template insertion modes.
        #  Push "in column group" onto the stack of template insertion modes so that it is the new current template insertion mode.
        #  Switch the insertion mode to "in column group", and reprocess the token.
        # A start tag whose tag name is "tr"
        #  Pop the current template insertion mode off the stack of template insertion modes.
        #  Push "in table body" onto the stack of template insertion modes so that it is the new current template insertion mode.
        #  Switch the insertion mode to "in table body", and reprocess the token.
        # A start tag whose tag name is one of: "td", "th"
        #  Pop the current template insertion mode off the stack of template insertion modes.
        #  Push "in row" onto the stack of template insertion modes so that it is the new current template insertion mode.
        #  Switch the insertion mode to "in row", and reprocess the token.
        # Any other start tag
        #  Pop the current template insertion mode off the stack of template insertion modes.
        #  Push "in body" onto the stack of template insertion modes so that it is the new current template insertion mode.
        #  Switch the insertion mode to "in body", and reprocess the token.
        # Any other end tag
        #  Parse error. Ignore the token.
        # An end-of-file token
        #  If there is no template element on the stack of open elements, then stop parsing. (fragment case)
        #  Otherwise, this is a parse error.
        #  Pop elements from the stack of open elements until a template element has been popped from the stack.
        #  Clear the list of active formatting elements up to the last marker.
        #  Pop the current template insertion mode off the stack of template insertion modes.
        #  Reset the insertion mode appropriately.
        #  Reprocess the token.

    def insertion_mode_after_body(self, t: Token):
        if is_space_token(t):
            self.insertion_mode_in_body(t)
        if t.kind == Tok.COMMENT:
            return self.insert_comment(t)  # as last child of first element in stack
        if t.kind == Tok.DOCTYPE:
            return  # parse error, ignore
        if t.kind == Tok.START_TAG:
            assert isinstance(t.data, TagData)
            if t.data.name == "html":
                return self.insertion_mode_in_body(t)
        if t.kind == Tok.END_TAG:
            assert isinstance(t.data, TagData)
            if t.data.name == "html":
                if self.is_fragment_parsing:
                    return  # parse error, ignore
                self.insertion_mode = PState.AFTER_AFTER_BODY
                return
        if t.kind == Tok.EOF:
            return  # stop parsing
        # parse error
        self.insertion_mode = PState.IN_BODY
        self.insertion_mode_in_body(t)

    def insertion_mode_in_frameset(self, t: Token):
        if is_space_token(t):
            return self.insert_character(t)
        if t.kind == Tok.COMMENT:
            return self.insert_comment(t)
        if t.kind == Tok.DOCTYPE:
            return  # parse error, ignore
        if t.kind == Tok.START_TAG:
            assert isinstance(t.data, TagData)
            if t.data.name == "html":
                return self.insertion_mode_in_body(t)
            if t.data.name == "frameset":
                return self.insert_html(t)
            if t.data.name == "frame":
                self.insert_html(t)
                self.open_element_stack.pop()
                # Acknowledge the token's self-closing flag, if it is set.
                return
            if t.data.name == "noframes":
                return self.insertion_mode_in_head(t)
        if t.kind == Tok.EOF:
            # If the current node is not the root html element, then this is a parse error.
            # The current node can only be the root html element in the fragment case.
            return  # stop parsing
        if t.kind == Tok.END_TAG:
            assert isinstance(t.data, TagData)
            if t.data.name == "frameset":
                if len(self.open_element_stack) == 1:
                    return  # parse error, ignore
                self.open_element_stack.pop()
                if (
                    not self.is_fragment_parsing
                    and self.open_element_stack[-1].local_name != "frameset"
                ):
                    self.insertion_mode = PState.AFTER_FRAMESET
        # parse error, ignore

    def insertion_mode_after_frameset(self, t: Token):
        if is_space_token(t):
            return self.insert_character(t)
        if t.kind == Tok.COMMENT:
            return self.insert_comment(t)
        if t.kind == Tok.DOCTYPE:
            return  # parse error, ignore
        if t.kind == Tok.EOF:
            return  # stop parsing
        if t.kind == Tok.START_TAG:
            assert isinstance(t.data, TagData)
            if t.data.name == "html":
                return self.insertion_mode_in_body(t)
            if t.data.name == "noframes":
                return self.insertion_mode_in_head(t)
        if t.kind == Tok.END_TAG:
            assert isinstance(t.data, TagData)
            if t.data.name == "html":
                self.insertion_mode = PState.AFTER_AFTER_FRAMESET
                return
        # parse error, ignore

    def insertion_mode_after_after_body(self, t: Token):
        if t.kind == Tok.COMMENT:
            return self.insert_comment(t)  # last child of document
        if t.kind == Tok.DOCTYPE or is_space_token(t):
            return self.insertion_mode_in_body(t)
        if t.kind == Tok.EOF:
            return  # stop parsing
        if t.kind == Tok.START_TAG:
            assert isinstance(t.data, TagData)
            if t.data.name == "html":
                return self.insertion_mode_in_body(t)
        # parse error
        self.insertion_mode = PState.IN_BODY
        self.insertion_mode_in_body(t)

    def insertion_mode_after_after_frameset(self, t: Token):
        if t.kind == Tok.COMMENT:
            return self.insert_comment(t)  # last child of document
        if t.kind == Tok.DOCTYPE or is_space_token(t):
            return self.insertion_mode_in_body(t)
        if t.kind == Tok.EOF:
            return  # stop parsing
        if t.kind == Tok.START_TAG:
            assert isinstance(t.data, TagData)
            if t.data.name == "html":
                return self.insertion_mode_in_body(t)
            if t.data.name == "noframes":
                return self.insertion_mode_in_head(t)
        # parse error, ignore

    def parse_tokens_in_foreign_content(self, t: Token):
        pass
        # A character token that is U+0000 NULL
        #  Parse error. Insert a U+FFFD REPLACEMENT CHARACTER character.
        # A character token that is one of U+0009 CHARACTER TABULATION, U+000A LINE FEED (LF), U+000C FORM FEED (FF), U+000D CARRIAGE RETURN (CR), or U+0020 SPACE
        #  Insert the token's character.
        # Any other character token
        #  Insert the token's character.
        #  Set the frameset-ok flag to "not ok".
        # A comment token
        #  Insert a comment.
        # A DOCTYPE token
        #  Parse error. Ignore the token.
        # A start tag whose tag name is one of: "b", "big", "blockquote", "body", "br", "center", "code", "dd", "div", "dl", "dt", "em", "embed", "h1", "h2", "h3", "h4", "h5", "h6", "head", "hr", "i", "img", "li", "listing", "menu", "meta", "nobr", "ol", "p", "pre", "ruby", "s", "small", "span", "strong", "strike", "sub", "sup", "table", "tt", "u", "ul", "var"
        # A start tag whose tag name is "font", if the token has any attributes named "color", "face", or "size"
        # An end tag whose tag name is "br", "p"
        #  Parse error.
        #  While the current node is not a MathML text integration point, an HTML integration point, or an element in the HTML namespace, pop elements from the stack of open elements.
        #  Reprocess the token according to the rules given in the section corresponding to the current insertion mode in HTML content.
        # Any other start tag
        #  If the adjusted current node is an element in the MathML namespace, adjust MathML attributes for the token. (This fixes the case of MathML attributes that are not all lowercase.)
        #  If the adjusted current node is an element in the SVG namespace, and the token's tag name is one of the ones in the first column of the following table, change the tag name to the name given in the corresponding cell in the second column. (This fixes the case of SVG elements that are not all lowercase.)
        #    Tag name	Element name
        #    altglyph	altGlyph
        #    altglyphdef	altGlyphDef
        #    altglyphitem	altGlyphItem
        #    animatecolor	animateColor
        #    animatemotion	animateMotion
        #    animatetransform	animateTransform
        #    clippath	clipPath
        #    feblend	feBlend
        #    fecolormatrix	feColorMatrix
        #    fecomponenttransfer	feComponentTransfer
        #    fecomposite	feComposite
        #    feconvolvematrix	feConvolveMatrix
        #    fediffuselighting	feDiffuseLighting
        #    fedisplacementmap	feDisplacementMap
        #    fedistantlight	feDistantLight
        #    fedropshadow	feDropShadow
        #    feflood	feFlood
        #    fefunca	feFuncA
        #    fefuncb	feFuncB
        #    fefuncg	feFuncG
        #    fefuncr	feFuncR
        #    fegaussianblur	feGaussianBlur
        #    feimage	feImage
        #    femerge	feMerge
        #    femergenode	feMergeNode
        #    femorphology	feMorphology
        #    feoffset	feOffset
        #    fepointlight	fePointLight
        #    fespecularlighting	feSpecularLighting
        #    fespotlight	feSpotLight
        #    fetile	feTile
        #    feturbulence	feTurbulence
        #    foreignobject	foreignObject
        #    glyphref	glyphRef
        #    lineargradient	linearGradient
        #    radialgradient	radialGradient
        #    textpath	textPath
        #  If the adjusted current node is an element in the SVG namespace, adjust SVG attributes for the token. (This fixes the case of SVG attributes that are not all lowercase.)
        #  Adjust foreign attributes for the token. (This fixes the use of namespaced attributes, in particular XLink in SVG.)
        #  Insert a foreign element for the token, with the adjusted current node's namespace and false.
        #  If the token has its self-closing flag set, then run the appropriate steps from the following list:
        #  If the token's tag name is "script", and the new current node is in the SVG namespace
        #  Acknowledge the token's self-closing flag, and then act as described in the steps for a "script" end tag below.
        #  Otherwise
        #  Pop the current node off the stack of open elements and acknowledge the token's self-closing flag.
        #  An end tag whose tag name is "script", if the current node is an SVG script element
        #  Pop the current node off the stack of open elements.
        #  Let the old insertion point have the same value as the current insertion point. Let the insertion point be just before the next input character.
        #  Increment the parser's script nesting level by one. Set the parser pause flag to true.
        #  If the active speculative HTML parser is null and the user agent supports SVG, then Process the SVG script element according to the SVG rules. [SVG]
        #  Even if this causes new characters to be inserted into the tokenizer, the parser will not be executed reentrantly, since the parser pause flag is true.
        #  Decrement the parser's script nesting level by one. If the parser's script nesting level is zero, then set the parser pause flag to false.
        #  Let the insertion point have the value of the old insertion point. (In other words, restore the insertion point to its previous value. This value might be the "undefined" value.)
        # Any other end tag
        #  Run these steps:
        #  Initialize node to be the current node (the bottommost node of the stack).
        #  If node's tag name, converted to ASCII lowercase, is not the same as the tag name of the token, then this is a parse error.
        #  Loop: If node is the topmost element in the stack of open elements, then return. (fragment case)
        #  If node's tag name, converted to ASCII lowercase, is the same as the tag name of the token, pop elements from the stack of open elements until node has been popped from the stack, and then return.
        #  Set node to the previous entry in the stack of open elements.
        #  If node is not an element in the HTML namespace, return to the step labeled loop.
        #  Otherwise, process the token according to the rules given in the section corresponding to the current insertion mode in HTML content.
