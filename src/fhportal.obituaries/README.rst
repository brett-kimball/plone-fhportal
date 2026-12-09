fhportal.obituaries
===================

Obituary and Video content types for the FH Portal family of Plone sites
(fhportal, karrersimpson, pollockrandall).

**Caseman is the source of truth.**  An *Obituary* here is a published copy of
a caseman *publication*; the sync worker creates and updates it through
``plone.restapi``.  Nothing is meant to be edited by hand in Plone.

Content types
-------------

``Obituary`` (folderish)
    ``publication_id`` (caseman publication id, indexed, the stable identity),
    ``first_name``, ``middle_name``, ``last_name``, ``suffix``, ``alias_name``,
    ``maiden_name``, ``birth_date``, ``death_date``, ``hide_dob``,
    ``home_city``, ``home_state``.  Title, description, body ``text``, lead
    image and publishing dates come from standard behaviors.  May contain
    ``Video``, ``Event`` and ``Image`` items only.

``Video`` (item, only inside an Obituary)
    ``url`` and ``kind`` (``embed`` or ``livestream``).  Only https Vimeo
    video, player and event-embed addresses are accepted, so a URL can never
    become an arbitrary iframe.

Catalog
-------

Indexes: ``obit_publication_id`` (text), ``obit_sort_name`` (``last first middle``,
lowercase), ``obit_death_date``, ``obit_last_event`` (latest end of the
obituary's Events, kept current by event subscribers).  Metadata columns carry
the person fields so listings render from brains without waking objects.

Installation
------------

The install profile also creates ``/obituaries`` (a Folder allowing only
Obituary items) and publishes it.  Obituaries and Videos use
``simple_publication_workflow``; the sync worker publishes them with the
``publish`` transition.

Design notes
------------

* No sync-tracking fields on content.  The worker keeps its own state and uses
  caseman's ``updated_at``; the only key stored on the content is
  ``publication_id``.
* The package does not depend on caseman's database layout.  It matches the
  JSON export contract documented with the sync worker.
* Uniqueness of ``publication_id`` is the worker's job (look up with
  ``@search?obit_publication_id=N`` before creating).

Tests
-----

``bin/test -s fhportal.obituaries`` (see ``test.cfg`` in the buildout).
