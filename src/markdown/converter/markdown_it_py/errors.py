from ..errors import MarkdownToHTMLConverterException


class MarkdownItException(MarkdownToHTMLConverterException):
    def __init__(self, message):
        super().__init__(message)
