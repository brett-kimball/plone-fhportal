"""Install and uninstall handlers."""
import logging

from plone import api
from plone.base.interfaces.constrains import ENABLED
from plone.base.interfaces.constrains import ISelectableConstrainTypes


FOLDER_ID = "obituaries"


def post_install(context):
    """Create ``/obituaries``, restricted to Obituary items, and publish it."""
    portal = api.portal.get()
    if FOLDER_ID in portal.objectIds():
        return
    folder = api.content.create(
        container=portal,
        type="Folder",
        id=FOLDER_ID,
        title="Obituaries",
    )
    constraints = ISelectableConstrainTypes(folder)
    constraints.setConstrainTypesMode(ENABLED)
    constraints.setLocallyAllowedTypes(["Obituary"])
    constraints.setImmediatelyAddableTypes(["Obituary"])
    if api.content.get_state(obj=folder, default=None) == "private":
        api.content.transition(obj=folder, transition="publish")


logger = logging.getLogger("fhportal.obituaries")
CONTENT_TYPES = ("Obituary", "Video")


def post_uninstall(context):
    """Remove the content types, but only if nothing uses them.

    The catalog indexes are removed by the uninstall profile.  Deleting a
    content type that still has objects would leave those objects broken, so in
    that case the types stay (and a warning is logged); reinstalling the add-on
    rebuilds the indexes.
    """
    catalog = api.portal.get_tool("portal_catalog")
    in_use = catalog.unrestrictedSearchResults(portal_type=list(CONTENT_TYPES))
    if len(in_use):
        logger.warning(
            "Not removing the Obituary/Video types: %d object(s) still use them.",
            len(in_use),
        )
        return
    types_tool = api.portal.get_tool("portal_types")
    workflow_tool = api.portal.get_tool("portal_workflow")
    workflow_tool.setChainForPortalTypes(CONTENT_TYPES, ())
    for name in CONTENT_TYPES:
        if name in types_tool.objectIds():
            types_tool.manage_delObjects([name])
