import pytest

from markdown.converter.markdown_it_py.highlighter import _css_class, highlight
from markdown.converter.markdown_it_py.lib.pygments.token import Token


class TestCssClass:
    @pytest.mark.parametrize(
        "token_type, expected",
        [
            (Token.Keyword, "pl-k"),
            (Token.Keyword.Constant, "pl-c1"),
            (Token.Comment.Single, "pl-c"),
            (Token.Comment.Preproc, "pl-k"),
            (Token.Literal.String.Double, "pl-s"),
            (Token.Literal.String.Regex, "pl-sr"),
            (Token.Literal.Number.Integer, "pl-c1"),
            (Token.Name.Function.Magic, "pl-en"),
            (Token.Name.Exception, "pl-v"),
            (Token.Name.Tag, "pl-ent"),
            (Token.Generic.Inserted, "pl-mi1"),
            (Token.Generic.Deleted, "pl-md"),
        ],
    )
    def test_maps_token_or_its_closest_ancestor(self, token_type, expected):
        assert _css_class(token_type) == expected

    @pytest.mark.parametrize(
        "token_type", [Token, Token.Text, Token.Name, Token.Punctuation]
    )
    def test_unmapped_tokens_have_no_class(self, token_type):
        assert _css_class(token_type) is None


class TestHighlight:
    def test_unknown_or_missing_language(self):
        assert highlight("x", "nope") is None
        assert highlight("x", "") is None

    def test_wraps_code_like_github(self):
        html = highlight("def f(): pass\n", "python")

        assert html == (
            '<div class="highlight highlight-source-python"><pre>'
            '<span class="pl-k">def</span> <span class="pl-en">f</span>(): '
            '<span class="pl-k">pass</span></pre></div>\n'
        )

    def test_language_aliases(self):
        assert highlight("let a", "js").startswith(
            '<div class="highlight highlight-source-js">'
        )

    def test_merges_adjacent_tokens_with_the_same_class(self):
        assert '<span class="pl-s">"abc"</span>' in highlight('"abc"', "python")

    def test_escapes_html(self):
        html = highlight('<a href="x">&</a>', "html")

        assert "<a" not in html.replace('<span class="pl-ent">&lt;a</span>', "")
        assert "&amp;" in html

    def test_last_line_of_line_based_lexers_is_highlighted(self):
        html = highlight("-a\n+b\n", "diff")

        assert html.endswith('<span class="pl-mi1">+b</span></pre></div>\n')

    def test_keeps_whitespace(self):
        assert "<pre>\n\n    <span" in highlight("\n\n    pass", "python")
