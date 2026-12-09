import datetime
import unittest

from fhportal.obituaries.testing import INTEGRATION_TESTING
from plone import api
from plone.app.testing import setRoles
from plone.app.testing import TEST_USER_ID
from Products.CMFPlone.utils import get_installer


class TestUninstall(unittest.TestCase):
    layer = INTEGRATION_TESTING

    def setUp(self):
        self.portal = self.layer["portal"]
        setRoles(self.portal, TEST_USER_ID, ["Manager"])
        self.installer = get_installer(self.portal)

    def test_can_be_listed_as_uninstallable(self):
        self.assertTrue(self.installer.is_product_installed("fhportal.obituaries"))
        profile = "fhportal.obituaries:uninstall"
        ids = [p["id"] for p in self.portal.portal_setup.listProfileInfo()]
        self.assertIn(profile, ids)

    def test_uninstall_removes_indexes_and_unused_types(self):
        self.installer.uninstall_product("fhportal.obituaries")
        self.assertFalse(self.installer.is_product_installed("fhportal.obituaries"))
        catalog = self.portal.portal_catalog
        for name in ("obit_publication_id", "obit_sort_name",
                     "obit_death_date", "obit_last_event"):
            self.assertNotIn(name, catalog.indexes())
        self.assertNotIn("last_name", catalog.schema())
        self.assertNotIn("Obituary", self.portal.portal_types.objectIds())
        self.assertNotIn("Video", self.portal.portal_types.objectIds())

    def test_uninstall_keeps_types_when_content_exists(self):
        api.content.create(
            container=self.portal["obituaries"], type="Obituary", title="Jane Doe",
            publication_id=5, last_name="Doe", death_date=datetime.date(2026, 1, 1),
        )
        self.installer.uninstall_product("fhportal.obituaries")
        self.assertIn("Obituary", self.portal.portal_types.objectIds())
        self.assertNotIn("obit_sort_name", self.portal.portal_catalog.indexes())

    def test_reinstall_restores_indexes(self):
        self.installer.uninstall_product("fhportal.obituaries")
        self.installer.install_product("fhportal.obituaries")
        self.assertIn("obit_publication_id", self.portal.portal_catalog.indexes())
        self.assertIn("Obituary", self.portal.portal_types.objectIds())
