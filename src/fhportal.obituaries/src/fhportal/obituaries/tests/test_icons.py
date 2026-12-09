import json
import unittest

from fhportal.obituaries.testing import INTEGRATION_TESTING


class TestIcons(unittest.TestCase):
    layer = INTEGRATION_TESTING

    def test_icons_resolve_to_real_icons(self):
        portal = self.layer["portal"]
        types = portal.portal_types
        self.assertEqual(types["Obituary"].icon_expr, "string:newspaper")
        self.assertIn("plone.categorization", types["Obituary"].behaviors)
        self.assertIn("plone.relateditems", types["Obituary"].behaviors)
        self.assertEqual(types["Video"].icon_expr, "string:camera-video")
