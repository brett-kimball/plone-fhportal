import unittest

from fhportal.obituaries.testing import INTEGRATION_TESTING
from plone import api
from plone.app.testing import setRoles
from plone.app.testing import TEST_USER_ID
from plone.base.interfaces.constrains import ISelectableConstrainTypes


class TestSetup(unittest.TestCase):
    layer = INTEGRATION_TESTING

    def setUp(self):
        self.portal = self.layer["portal"]
        setRoles(self.portal, TEST_USER_ID, ["Manager"])

    def test_types_registered(self):
        types = self.portal.portal_types
        self.assertIn("Obituary", types.objectIds())
        self.assertIn("Video", types.objectIds())

    def test_obituary_children_are_restricted(self):
        fti = self.portal.portal_types["Obituary"]
        self.assertEqual(
            set(fti.allowed_content_types), {"Video", "Event", "Image"}
        )
        self.assertTrue(fti.filter_content_types)

    def test_video_is_not_addable_anywhere(self):
        self.assertFalse(self.portal.portal_types["Video"].global_allow)

    def test_catalog_indexes_and_columns(self):
        catalog = self.portal.portal_catalog
        for name in (
            "obit_publication_id",
            "obit_sort_name",
            "obit_death_date",
            "obit_last_event",
        ):
            self.assertIn(name, catalog.indexes())
        for name in ("publication_id", "last_name", "death_date", "home_city"):
            self.assertIn(name, catalog.schema())

    def test_obituaries_folder_created_constrained_and_published(self):
        folder = self.portal["obituaries"]
        self.assertEqual(api.content.get_state(folder), "published")
        constraints = ISelectableConstrainTypes(folder)
        self.assertEqual(constraints.getLocallyAllowedTypes(), ["Obituary"])

    def test_workflow_bound(self):
        workflow = self.portal.portal_workflow
        self.assertEqual(workflow.getChainForPortalType("Obituary"),
                         ("simple_publication_workflow",))
        self.assertEqual(workflow.getChainForPortalType("Video"),
                         ("simple_publication_workflow",))

    def test_install_is_idempotent(self):
        from fhportal.obituaries.setuphandlers import post_install

        post_install(None)
        self.assertEqual(
            [i for i in self.portal.objectIds() if i == "obituaries"],
            ["obituaries"],
        )
