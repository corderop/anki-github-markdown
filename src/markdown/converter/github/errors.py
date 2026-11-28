from ..errors import MarkdownToHTMLConverterException


class GithubException(MarkdownToHTMLConverterException):
    def __init__(self, message):
        super().__init__(message)
