"""Keep an obituary's ``obit_last_event`` index in step with its Events."""
from fhportal.obituaries.content.obituary import IObituary
from plone import api


def _reindex(parent):
    if parent is not None and IObituary.providedBy(parent):
        parent.reindexObject(idxs=["obit_last_event"])


def event_changed(obj, event):
    """Event added or modified under an obituary."""
    _reindex(getattr(obj, "__parent__", None))


def event_removed(obj, event):
    """Event removed from an obituary."""
    _reindex(getattr(event, "oldParent", None))


def obituary_state_changed(obj, event):
    """Keep an obituary's children in step with its workflow state.

    A published item inside a private folder is still reachable by its own
    URL and shows up in searches, so children must be retracted explicitly
    when the obituary stops being published.  Deleting the obituary deletes
    its children without help.
    """
    new_state = getattr(event, "new_state", None)
    if new_state is None:
        return
    wf = api.portal.get_tool("portal_workflow")
    publishing = new_state.id == "published"
    wanted = "publish" if publishing else "retract"
    for child in obj.objectValues():
        try:
            state = api.content.get_state(child, default=None)
        except Exception:
            continue
        if state is None:
            continue
        if publishing and state == "published":
            continue
        if not publishing and state != "published":
            continue
        try:
            wf.doActionFor(child, wanted)
        except Exception:
            pass
