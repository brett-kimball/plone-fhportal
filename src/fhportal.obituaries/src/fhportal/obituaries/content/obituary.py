"""The Obituary content type.

An Obituary is a published copy of a caseman *publication*.  Caseman is the
source of truth; nothing here is meant to be edited by hand.  The caseman
publication id is the stable identity used by the sync worker.
"""
from fhportal.obituaries import _
from plone.dexterity.content import Container
from plone.supermodel import model
from zope import schema
from zope.interface import implementer


class IObituary(model.Schema):
    """Schema of an obituary.

    Title, description, body text, lead image and publishing dates come from
    behaviors (see ``profiles/default/types/Obituary.xml``).
    """

    publication_id = schema.Int(
        title=_("Caseman publication id"),
        description=_("Identity of the publication in caseman. Set by the sync."),
        required=True,
        min=1,
    )

    first_name = schema.TextLine(title=_("First name"), required=False)
    middle_name = schema.TextLine(title=_("Middle name"), required=False)
    last_name = schema.TextLine(title=_("Last name"), required=False)
    suffix = schema.TextLine(title=_("Suffix"), required=False)
    alias_name = schema.TextLine(title=_("Also known as"), required=False)
    maiden_name = schema.TextLine(title=_("Maiden name"), required=False)

    birth_date = schema.Date(title=_("Date of birth"), required=False)
    death_date = schema.Date(title=_("Date of death"), required=False)
    hide_dob = schema.Bool(
        title=_("Hide date of birth"),
        description=_("When set, the date of birth is not shown."),
        required=False,
        default=False,
    )

    home_city = schema.TextLine(title=_("City"), required=False)
    home_state = schema.TextLine(title=_("State"), required=False)

    model.fieldset(
        "person",
        label=_("Person"),
        fields=[
            "first_name",
            "middle_name",
            "last_name",
            "suffix",
            "alias_name",
            "maiden_name",
            "birth_date",
            "death_date",
            "hide_dob",
            "home_city",
            "home_state",
        ],
    )
    model.fieldset(
        "source",
        label=_("Source"),
        fields=["publication_id"],
    )


@implementer(IObituary)
class Obituary(Container):
    """An obituary, with its videos, events and photos as children."""

    @property
    def sort_name(self):
        """Lowercased "last first middle" used for the listing sort index."""
        parts = [
            getattr(self, "last_name", None),
            getattr(self, "first_name", None),
            getattr(self, "middle_name", None),
        ]
        return " ".join(p.strip() for p in parts if p and p.strip()).lower()
