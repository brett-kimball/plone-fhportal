"""Plain, theme-neutral views.  The theme is expected to restyle these."""
from Products.Five.browser import BrowserView


def _format(value):
    """``date``/``datetime`` -> "March 4, 2026" (no locale dependency)."""
    if value is None:
        return ""
    return "%s %d, %d" % (value.strftime("%B"), value.day, value.year)


class ObituaryView(BrowserView):
    def display_name(self):
        return self.context.Title()

    def birth_text(self):
        obituary = self.context
        if obituary.hide_dob or not obituary.birth_date:
            return ""
        return _format(obituary.birth_date)

    def death_text(self):
        return _format(self.context.death_date)

    def residence(self):
        obituary = self.context
        return ", ".join(p for p in (obituary.home_city, obituary.home_state) if p)

    def _children(self, portal_type):
        context = self.context
        catalog = context.portal_catalog
        brains = catalog(
            path={"query": "/".join(context.getPhysicalPath()), "depth": 1},
            portal_type=portal_type,
            sort_on="getObjPositionInParent",
        )
        return [brain.getObject() for brain in brains]

    def videos(self):
        return self._children("Video")

    def events(self):
        return sorted(
            self._children("Event"),
            key=lambda event: getattr(event, "start", None) or 0,
        )

    def photos(self):
        return self._children("Image")


class VideoView(BrowserView):
    def embed_src(self):
        return self.context.embed_src

    def is_livestream(self):
        return self.context.kind == "livestream"
