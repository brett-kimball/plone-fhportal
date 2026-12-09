"""Catalog indexers so obituary listings never need to wake up objects."""
from datetime import datetime
from datetime import time

from fhportal.obituaries.content.obituary import IObituary
from plone.indexer import indexer


def _as_datetime(value):
    if value is None:
        return None
    if isinstance(value, datetime):
        return value
    return datetime.combine(value, time.min)


def latest_event_end(obituary):
    """The latest end (or start) among the obituary's Event children."""
    latest = None
    for child in obituary.objectValues():
        if getattr(child, "portal_type", None) != "Event":
            continue
        when = getattr(child, "end", None) or getattr(child, "start", None)
        if when is not None and (latest is None or when > latest):
            latest = when
    return latest


@indexer(IObituary)
def obit_publication_id(obj):
    """Text, because REST @search passes query values as strings.

    The ``publication_id`` metadata column (read straight from the object)
    stays an integer.
    """
    if obj.publication_id is None:
        raise AttributeError("obit_publication_id")
    return str(obj.publication_id)


@indexer(IObituary)
def obit_sort_name(obj):
    return obj.sort_name or ""


@indexer(IObituary)
def obit_death_date(obj):
    value = _as_datetime(obj.death_date)
    if value is None:
        raise AttributeError("obit_death_date")
    return value


@indexer(IObituary)
def obit_last_event(obj):
    value = latest_event_end(obj)
    if value is None:
        raise AttributeError("obit_last_event")
    return value
