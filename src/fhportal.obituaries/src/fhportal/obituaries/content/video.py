"""The Video content type: a link to an embeddable video or livestream.

Videos are stored as structured data (a URL and a kind) and rendered by the
view, instead of storing generated HTML.  Only a small allowlist of hosts can
be embedded, so a bad URL can never become an arbitrary iframe.
"""
import re
from urllib.parse import urlparse

from fhportal.obituaries import _
from plone.dexterity.content import Item
from plone.supermodel import model
from zope import schema
from zope.interface import implementer
from zope.schema.interfaces import ConstraintNotSatisfied
from zope.schema.vocabulary import SimpleTerm
from zope.schema.vocabulary import SimpleVocabulary


KIND_VOCABULARY = SimpleVocabulary(
    [
        SimpleTerm("embed", title=_("Video")),
        SimpleTerm("livestream", title=_("Livestream")),
    ]
)

_VIMEO_PAGE = re.compile(r"^/(?P<id>\d+)(?:/(?P<hash>[0-9a-f]+))?/?$")
_VIMEO_PLAYER = re.compile(r"^/video/\d+/?$")
_VIMEO_EVENT = re.compile(r"^/event/\d+/embed(?:/[0-9a-f]+)?/?$")


def embed_src(url):
    """Return a safe iframe ``src`` for ``url``, or ``None`` if not embeddable.

    Accepted (https only):
    - ``https://vimeo.com/<id>`` and ``https://vimeo.com/<id>/<hash>``
    - ``https://player.vimeo.com/video/<id>[?h=<hash>]``
    - ``https://vimeo.com/event/<id>/embed[/<hash>]``
    """
    if not url:
        return None
    try:
        parsed = urlparse(url.strip())
        has_port = parsed.port is not None
    except ValueError:
        return None
    if parsed.scheme != "https" or parsed.username or parsed.password or has_port:
        return None
    host = (parsed.hostname or "").lower()
    path = parsed.path or ""

    if host == "player.vimeo.com" and _VIMEO_PLAYER.match(path):
        query = parsed.query if re.fullmatch(r"h=[0-9a-f]+", parsed.query or "") else ""
        return "https://player.vimeo.com%s%s" % (path.rstrip("/"), "?" + query if query else "")
    if host == "vimeo.com":
        if _VIMEO_EVENT.match(path):
            return "https://vimeo.com%s" % path.rstrip("/")
        match = _VIMEO_PAGE.match(path)
        if match:
            src = "https://player.vimeo.com/video/%s" % match.group("id")
            if match.group("hash"):
                src += "?h=%s" % match.group("hash")
            return src
    return None


class NotEmbeddable(ConstraintNotSatisfied):
    __doc__ = _("Only https Vimeo video, player or event-embed URLs are allowed.")


def is_embeddable(value):
    if embed_src(value) is None:
        raise NotEmbeddable(value)
    return True


class IVideo(model.Schema):
    """A video or livestream shown on an obituary."""

    url = schema.URI(
        title=_("Video URL"),
        description=_("A Vimeo video, player or livestream embed address."),
        required=True,
        constraint=is_embeddable,
    )
    kind = schema.Choice(
        title=_("Kind"),
        vocabulary=KIND_VOCABULARY,
        default="embed",
        required=True,
    )


@implementer(IVideo)
class Video(Item):
    """A video or livestream."""

    @property
    def embed_src(self):
        return embed_src(getattr(self, "url", None))
