from .base import MarkdownToHTMLConverter  # noqa
from .errors import MarkdownToHTMLConverterException  # noqa
from .github import GithubMarkdownToHTMLConverter  # noqa

# Provider used when no converter is explicitly given. Swap it here to change
# the provider used across the addon.
DefaultMarkdownToHTMLConverter = GithubMarkdownToHTMLConverter
