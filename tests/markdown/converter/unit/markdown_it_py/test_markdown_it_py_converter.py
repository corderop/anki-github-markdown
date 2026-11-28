from unittest.mock import patch

import pytest

from markdown.converter import DefaultMarkdownToHTMLConverter
from markdown.converter.markdown_it_py import MarkdownItMarkdownToHTMLConverter
from markdown.converter.markdown_it_py.errors import MarkdownItException
from markdown.converter.markdown_it_py.lib.markdown_it import MarkdownIt


@pytest.fixture
def convert():
    return MarkdownItMarkdownToHTMLConverter().run


class TestMarkdownItMarkdownToHTMLConverter:
    def test_is_default_converter(self):
        assert DefaultMarkdownToHTMLConverter is MarkdownItMarkdownToHTMLConverter

    def test_empty(self, convert):
        assert convert("") == ""

    def test_heading(self, convert):
        assert convert("# Hello") == "<h1>Hello</h1>\n"

    def test_table(self, convert):
        html = convert("| a | b |\n|---|:-:|\n| 1 | 2 |")

        assert "<table>" in html
        assert '<th style="text-align:center">b</th>' in html
        assert "<td>1</td>" in html

    def test_strikethrough(self, convert):
        assert convert("~~gone~~") == "<p><s>gone</s></p>\n"

    def test_autolink(self, convert):
        assert (
            convert("www.example.com")
            == '<p><a href="http://www.example.com">www.example.com</a></p>\n'
        )

    def test_task_list(self, convert):
        html = convert("- [x] done\n- [ ] todo")

        assert '<ul class="contains-task-list">' in html
        assert html.count('<li class="task-list-item">') == 2
        assert (
            '<input class="task-list-item-checkbox" checked="checked" disabled="disabled" type="checkbox">'
            in html
        )

    def test_raw_html_is_kept(self, convert):
        assert convert("<kbd>Ctrl</kbd>") == "<p><kbd>Ctrl</kbd></p>\n"

    def test_fence_with_known_language_is_highlighted(self, convert):
        html = convert("```python\nx = 1\n```")

        assert html == (
            '<div class="highlight highlight-source-python"><pre>'
            'x <span class="pl-c1">=</span> <span class="pl-c1">1</span></pre></div>\n'
        )

    def test_fence_language_ignores_extra_info(self, convert):
        assert convert("```python {.extra}\npass\n```").startswith(
            '<div class="highlight highlight-source-python">'
        )

    def test_fence_with_unknown_language_is_not_highlighted(self, convert):
        assert (
            convert("```nope\n<b>\n```")
            == '<pre><code class="language-nope">&lt;b&gt;\n</code></pre>\n'
        )

    def test_fence_without_language_is_not_highlighted(self, convert):
        assert convert("```\nplain\n```") == "<pre><code>plain\n</code></pre>\n"

    def test_error_is_wrapped(self, convert):
        with patch.object(MarkdownIt, "render", side_effect=ValueError("boom")):
            with pytest.raises(MarkdownItException, match="boom"):
                convert("# Hello")
