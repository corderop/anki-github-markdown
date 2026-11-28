from html import escape
from itertools import groupby
from typing import Optional

from .lib.pygments import lex
from .lib.pygments.lexer import Lexer
from .lib.pygments.lexers import get_lexer_by_name
from .lib.pygments.token import Token, _TokenType
from .lib.pygments.util import ClassNotFound

# Maps Pygments token types to the classes GitHub uses for syntax highlighting
# ("PrettyLights", `pl-*`), so the existing card CSS styles the code. A token
# without an entry takes its closest ancestor's class. Tokens that resolve to no
# class are rendered as plain text.
TOKEN_CLASSES = {
    Token.Comment: "pl-c",
    Token.Comment.Preproc: "pl-k",
    Token.Comment.PreprocFile: "pl-s",
    Token.Keyword: "pl-k",
    Token.Keyword.Constant: "pl-c1",
    Token.Operator: "pl-c1",
    Token.Operator.Word: "pl-k",
    Token.Literal.Number: "pl-c1",
    Token.Literal.String: "pl-s",
    Token.Literal.String.Delimiter: "pl-pds",
    Token.Literal.String.Escape: "pl-c1",
    Token.Literal.String.Interpol: "pl-smi",
    Token.Literal.String.Regex: "pl-sr",
    Token.Name.Attribute: "pl-e",
    Token.Name.Builtin: "pl-en",
    Token.Name.Builtin.Pseudo: "pl-smi",
    Token.Name.Class: "pl-en",
    Token.Name.Constant: "pl-c1",
    Token.Name.Decorator: "pl-en",
    Token.Name.Entity: "pl-c1",
    Token.Name.Exception: "pl-v",
    Token.Name.Function: "pl-en",
    Token.Name.Tag: "pl-ent",
    Token.Name.Variable: "pl-smi",
    Token.Generic.Deleted: "pl-md",
    Token.Generic.Emph: "pl-mi",
    Token.Generic.Heading: "pl-mh",
    Token.Generic.Inserted: "pl-mi1",
    Token.Generic.Strong: "pl-mb",
    Token.Generic.Subheading: "pl-mh",
}


def _css_class(token_type: _TokenType) -> Optional[str]:
    while token_type is not None:
        if token_type in TOKEN_CLASSES:
            return TOKEN_CLASSES[token_type]
        token_type = token_type.parent
    return None


def _find_lexer(lang: str) -> Optional[Lexer]:
    if not lang:
        return None
    try:
        # Keep the code as written: no stripping, no extra trailing newline.
        return get_lexer_by_name(lang, stripnl=False, ensurenl=False)
    except ClassNotFound:
        return None


def highlight(code: str, lang: str) -> Optional[str]:
    """Highlight code the way GitHub does, using its `pl-*` classes.

    Args:
        code (str): Code to highlight.
        lang (str): Language of the code, as written in the code fence.

    Returns:
        Optional[str]: A `div.highlight` block like GitHub's, or None if the
            language is unknown and the code shouldn't be highlighted.
    """
    lexer = _find_lexer(lang)
    if lexer is None:
        return None

    tokens = [(_css_class(token_type), value) for token_type, value in lex(code, lexer)]
    # Lex with the trailing newline (line-based lexers, e.g. diff, need it to
    # match the last line) but don't render it, as GitHub does.
    if tokens and tokens[-1][1].endswith("\n"):
        css_class, value = tokens.pop()
        tokens.append((css_class, value[:-1]))
    spans = []
    # Merge adjacent tokens sharing a class to avoid a span per character.
    for css_class, group in groupby(tokens, key=lambda token: token[0]):
        text = escape("".join(value for _, value in group), quote=False)
        spans.append(f'<span class="{css_class}">{text}</span>' if css_class else text)

    return f'<div class="highlight highlight-source-{escape(lang)}"><pre>{"".join(spans)}</pre></div>\n'
