from .html import get_interface as get_html_interface


def get_interface(local_name: str, namespace: str | None):
    if namespace == "html":
        return get_html_interface(local_name)
    # TODO...
    return get_html_interface(local_name)
