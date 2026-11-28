from abc import ABC, abstractmethod


class MarkdownToHTMLConverter(ABC):
    """Interface for any provider able to render markdown into HTML."""

    @abstractmethod
    def run(self, md_text: str) -> str:
        """Convert markdown into HTML.

        Args:
            md_text (str): Markdown code to be converted.

        Raises:
            MarkdownToHTMLConverterException: If the provider fails to convert the markdown.

        Returns:
            str: The HTML generated from the markdown.
        """
