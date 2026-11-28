from ..base import MarkdownToHTMLConverter
from .errors import MarkdownItException
from .highlighter import highlight
from .lib.markdown_it import MarkdownIt
from .lib.markdown_it.common.utils import unescapeAll
from .lib.mdit_py_plugins.tasklists import tasklists_plugin


def _fence(renderer, tokens, idx, options, env) -> str:
    """Render code fences as GitHub does, falling back to markdown-it's default
    `<pre><code>` block when the language is missing or unknown."""
    token = tokens[idx]
    info = unescapeAll(token.info).strip()
    lang = info.split(maxsplit=1)[0] if info else ""

    return highlight(token.content, lang) or renderer.fence(tokens, idx, options, env)


class MarkdownItMarkdownToHTMLConverter(MarkdownToHTMLConverter):
    """Render GitHub Flavored Markdown locally with markdown-it-py."""

    def __init__(self):
        # "gfm-like" is CommonMark plus tables, strikethrough, autolinks and raw HTML.
        self.__md = MarkdownIt("gfm-like").use(tasklists_plugin)
        self.__md.add_render_rule("fence", _fence)

    def run(self, md_text: str) -> str:
        try:
            return self.__md.render(md_text)
        except Exception as e:
            raise MarkdownItException(str(e)) from e
