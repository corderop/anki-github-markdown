from .base import MarkdownToHTMLConverter  # noqa
from .errors import MarkdownToHTMLConverterException  # noqa
from .github import GithubMarkdownToHTMLConverter  # noqa
from .markdown_it_py import MarkdownItMarkdownToHTMLConverter  # noqa

# Provider used when no converter is explicitly given. Swap it here to change
# the provider used across the addon.
DefaultMarkdownToHTMLConverter = MarkdownItMarkdownToHTMLConverter
