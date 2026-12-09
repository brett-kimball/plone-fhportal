"""Keep an obituary's ``obit_last_event`` index in step with its Events."""
from fhportal.obituaries.content.obituary import IObituary


def _reindex(parent):
    if parent is not None and IObituary.providedBy(parent):
        parent.reindexObject(idxs=["obit_last_event"])


def event_changed(obj, event):
    """Event added or modified under an obituary."""
    _reindex(getattr(obj, "__parent__", None))


def event_removed(obj, event):
    """Event removed from an obituary."""
    _reindex(getattr(event, "oldParent", None))
