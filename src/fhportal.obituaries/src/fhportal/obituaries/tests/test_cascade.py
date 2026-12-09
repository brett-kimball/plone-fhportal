import datetime
import unittest

from fhportal.obituaries.testing import INTEGRATION_TESTING
from plone import api
from plone.app.testing import setRoles
from plone.app.testing import TEST_USER_ID


class TestCascade(unittest.TestCase):
    layer = INTEGRATION_TESTING

    def setUp(self):
        self.portal = self.layer["portal"]
        setRoles(self.portal, TEST_USER_ID, ["Manager"])
        self.obit = api.content.create(
            container=self.portal["obituaries"], type="Obituary",
            title="Jane Doe", publication_id=1, last_name="Doe")
        self.video = api.content.create(
            container=self.obit, type="Video", title="V",
            url="https://vimeo.com/123", kind="embed")
        self.event = api.content.create(
            container=self.obit, type="Event", title="E",
            start=datetime.datetime(2026, 6, 5, 11), end=datetime.datetime(2026, 6, 5, 12))
        self.photo = api.content.create(
            container=self.obit, type="Image", title="P")

    def _states(self):
        return [api.content.get_state(o) for o in (self.video, self.event)]

    def test_images_have_no_workflow_and_inherit(self):
        self.assertEqual(self.portal.portal_workflow.getChainForPortalType("Image"), ())

    def test_publish_publishes_children(self):
        api.content.transition(self.obit, "publish")
        self.assertEqual(self._states(), ["published"] * 2)

    def test_retract_retracts_children(self):
        api.content.transition(self.obit, "publish")
        self.assertEqual(self._states(), ["published"] * 2)
        api.content.transition(self.obit, "retract")
        self.assertEqual(api.content.get_state(self.obit), "private")
        self.assertEqual(self._states(), ["private"] * 2)

    def test_children_not_visible_to_anonymous_after_retract(self):
        api.content.transition(self.obit, "publish")
        api.content.transition(self.obit, "retract")
        from plone.app.testing import logout
        logout()
        self.assertEqual(len(api.content.find(portal_type="Video")), 0)

    def test_delete_removes_children(self):
        path = "/".join(self.video.getPhysicalPath())
        api.content.delete(obj=self.obit)
        setRoles(self.portal, TEST_USER_ID, ["Manager"])
        self.assertEqual(len(self.portal.portal_catalog.unrestrictedSearchResults(path=path)), 0)
