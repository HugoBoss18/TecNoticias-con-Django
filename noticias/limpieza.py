import nh3


def limpiar_html(html):
    """Quita scripts, eventos (onclick, etc.) y enlaces peligrosos del HTML de una noticia."""
    return nh3.clean(
        html or "",
        url_schemes={"http", "https", "mailto"},
        link_rel="noopener noreferrer",
    )
