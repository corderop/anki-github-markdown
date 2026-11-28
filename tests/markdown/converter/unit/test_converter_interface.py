import pytest

from markdown.converter import (
    DefaultMarkdownToHTMLConverter,
    GithubMarkdownToHTMLConverter,
    MarkdownToHTMLConverter,
    MarkdownToHTMLConverterException,
)
from markdown.converter.github.errors import GithubException


class TestMarkdownToHTMLConverterInterface:
    def test_cannot_instantiate_interface(self):
        with pytest.raises(TypeError):
            MarkdownToHTMLConverter()

    def test_implementation_must_define_run(self):
        class IncompleteConverter(MarkdownToHTMLConverter):
            pass

        with pytest.raises(TypeError):
            IncompleteConverter()

    def test_github_implements_interface(self):
        assert isinstance(GithubMarkdownToHTMLConverter(), MarkdownToHTMLConverter)

    def test_github_exception_is_converter_exception(self):
        assert issubclass(GithubException, MarkdownToHTMLConverterException)

    def test_default_converter_is_github(self):
        assert DefaultMarkdownToHTMLConverter is GithubMarkdownToHTMLConverter
