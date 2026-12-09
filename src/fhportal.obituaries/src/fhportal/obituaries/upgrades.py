from plone import api


def reload_types(context):
    """Re-import the type definitions (icons) on existing sites."""
    setup = api.portal.get_tool("portal_setup")
    setup.runImportStepFromProfile(
        "profile-fhportal.obituaries:default", "typeinfo"
    )
