import datetime
import unittest

from fhportal.obituaries.testing import INTEGRATION_TESTING
from plone import api
from plone.app.testing import setRoles
from plone.app.testing import TEST_USER_ID
from zope.interface import Invalid


class TestObituary(unittest.TestCase):
    layer = INTEGRATION_TESTING

    def setUp(self):
        self.portal = self.layer["portal"]
        setRoles(self.portal, TEST_USER_ID, ["Manager"])
        self.folder = self.portal["obituaries"]

    def _make(self, publication_id=101, **kw):
        values = dict(
            container=self.folder,
            type="Obituary",
            title="Jane Q Doe",
            publication_id=publication_id,
            first_name="Jane",
            middle_name="Q",
            last_name="Doe",
            birth_date=datetime.date(1940, 3, 4),
            death_date=datetime.date(2026, 6, 1),
            home_city="Marysville",
            home_state="OH",
        )
        values.update(kw)
        return api.content.create(**values)

    def test_create_and_find_by_publication_id(self):
        obit = self._make()
        brains = api.content.find(obit_publication_id="101")
        self.assertEqual([b.getPath() for b in brains], ["/".join(obit.getPhysicalPath())])
        self.assertEqual(brains[0].last_name, "Doe")
        self.assertEqual(brains[0].death_date, datetime.date(2026, 6, 1))

    def test_alphabetical_sort_index(self):
        self._make(publication_id=1, title="Zed", first_name="Zed", last_name="Young")
        self._make(publication_id=2, title="Amy", first_name="Amy", last_name="Adams")
        self._make(publication_id=3, title="Bob", first_name="Bob", last_name="Baker")
        brains = api.content.find(portal_type="Obituary", sort_on="obit_sort_name")
        self.assertEqual([b.last_name for b in brains], ["Adams", "Baker", "Young"])

    def test_sort_by_death_date_newest_first(self):
        self._make(publication_id=1, title="Old", last_name="Old",
                   death_date=datetime.date(2020, 1, 1))
        self._make(publication_id=2, title="New", last_name="New",
                   death_date=datetime.date(2026, 5, 1))
        brains = api.content.find(
            portal_type="Obituary", sort_on="obit_death_date", sort_order="reverse"
        )
        self.assertEqual([b.last_name for b in brains], ["New", "Old"])

    def test_no_death_date_is_not_indexed_but_obituary_still_findable(self):
        self._make(publication_id=7, death_date=None)
        self.assertEqual(len(api.content.find(obit_publication_id="7")), 1)
        self.assertEqual(
            len(api.content.find(obit_publication_id="7", obit_death_date={
                "query": datetime.datetime(2000, 1, 1), "range": "min"})),
            0,
        )

    def test_only_video_event_image_children_allowed(self):
        obit = self._make()
        api.content.create(container=obit, type="Video", title="Service",
                           url="https://vimeo.com/123456789", kind="embed")
        with self.assertRaises(Exception):
            api.content.create(container=obit, type="Document", title="Nope")

    def test_video_not_addable_outside_an_obituary(self):
        with self.assertRaises(Exception):
            api.content.create(container=self.folder, type="Video", title="Loose",
                               url="https://vimeo.com/1")

    def test_last_event_index_follows_events(self):
        obit = self._make()
        path = {"query": "/".join(obit.getPhysicalPath()), "depth": 0}
        self.assertEqual(len(api.content.find(path=path, obit_last_event={
            "query": datetime.datetime(2000, 1, 1), "range": "min"})), 0)
        api.content.create(
            container=obit, type="Event", title="Funeral",
            start=datetime.datetime(2026, 6, 5, 11, 0),
            end=datetime.datetime(2026, 6, 5, 12, 0),
        )
        self.assertEqual(len(api.content.find(path=path, obit_last_event={
            "query": datetime.datetime(2026, 6, 5, 0, 0), "range": "min"})), 1)

    def test_last_event_index_cleared_when_event_removed(self):
        obit = self._make()
        event = api.content.create(
            container=obit, type="Event", title="Funeral",
            start=datetime.datetime(2026, 6, 5, 11, 0),
            end=datetime.datetime(2026, 6, 5, 12, 0),
        )
        api.content.delete(obj=event)
        path = {"query": "/".join(obit.getPhysicalPath()), "depth": 0}
        self.assertEqual(len(api.content.find(path=path, obit_last_event={
            "query": datetime.datetime(2000, 1, 1), "range": "min"})), 0)

    def test_video_rejects_unsafe_url(self):
        obit = self._make()
        with self.assertRaises(Invalid):
            from fhportal.obituaries.content.video import IVideo

            IVideo["url"].validate("https://evil.example/x")
        video = api.content.create(container=obit, type="Video", title="V",
                                   url="https://vimeo.com/123/abcdef", kind="embed")
        self.assertEqual(video.embed_src,
                         "https://player.vimeo.com/video/123?h=abcdef")


class TestViews(unittest.TestCase):
    layer = INTEGRATION_TESTING

    def setUp(self):
        self.portal = self.layer["portal"]
        setRoles(self.portal, TEST_USER_ID, ["Manager"])
        self.folder = self.portal["obituaries"]

    def _obit(self, **kw):
        values = dict(
            container=self.folder, type="Obituary", title="Jane Q Doe",
            publication_id=101, first_name="Jane", last_name="Doe",
            birth_date=datetime.date(1940, 3, 4), death_date=datetime.date(2026, 6, 1),
            home_city="Marysville", home_state="OH",
        )
        values.update(kw)
        return api.content.create(**values)

    def test_view_shows_dates_and_residence(self):
        obit = self._obit()
        html = obit.restrictedTraverse("@@view")()
        self.assertIn("March 4, 1940", html)
        self.assertIn("June 1, 2026", html)
        self.assertIn("Marysville, OH", html)

    def test_hide_dob_hides_birth_date(self):
        obit = self._obit(hide_dob=True)
        html = obit.restrictedTraverse("@@view")()
        self.assertNotIn("March 4, 1940", html)
        self.assertNotIn("1940", html)
        self.assertIn("June 1, 2026", html)

    def test_video_rendered_as_safe_iframe(self):
        obit = self._obit()
        api.content.create(container=obit, type="Video", title="Service",
                           url="https://vimeo.com/123456789/d8d510c17b", kind="embed")
        html = obit.restrictedTraverse("@@view")()
        self.assertIn("https://player.vimeo.com/video/123456789?h=d8d510c17b", html)
        self.assertIn("sandbox=", html)
