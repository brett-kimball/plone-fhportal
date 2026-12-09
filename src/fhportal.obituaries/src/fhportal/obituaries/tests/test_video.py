import unittest

from fhportal.obituaries.content.video import embed_src
from fhportal.obituaries.content.video import is_embeddable
from zope.interface import Invalid


class TestEmbedSrc(unittest.TestCase):
    def test_vimeo_page_with_hash(self):
        self.assertEqual(
            embed_src("https://vimeo.com/123456789/d8d510c17b"),
            "https://player.vimeo.com/video/123456789?h=d8d510c17b",
        )

    def test_vimeo_page_without_hash(self):
        self.assertEqual(
            embed_src("https://vimeo.com/123456789"),
            "https://player.vimeo.com/video/123456789",
        )

    def test_player_url_keeps_only_a_hex_h_parameter(self):
        self.assertEqual(
            embed_src("https://player.vimeo.com/video/42?h=abc123&autoplay=1"),
            "https://player.vimeo.com/video/42",
        )
        self.assertEqual(
            embed_src("https://player.vimeo.com/video/42?h=abc123"),
            "https://player.vimeo.com/video/42?h=abc123",
        )

    def test_event_embed(self):
        self.assertEqual(
            embed_src("https://vimeo.com/event/5675299/embed/fba9d20b3d"),
            "https://vimeo.com/event/5675299/embed/fba9d20b3d",
        )

    def test_rejected(self):
        for bad in (
            None,
            "",
            "javascript:alert(1)",
            "http://vimeo.com/123",
            "https://evil.example/video/1",
            "https://vimeo.com.evil.example/123",
            "https://evil.example/https://vimeo.com/123",
            "https://user:pw@vimeo.com/123",
            "https://vimeo.com:8443/123",
            "https://vimeo.com:notaport/123",
            "https://vimeo.com/channels/staffpicks",
            "https://player.vimeo.com/video/abc",
            "https://vimeo.com/123/<script>",
            "data:text/html,<iframe>",
        ):
            self.assertIsNone(embed_src(bad), bad)

    def test_constraint(self):
        self.assertTrue(is_embeddable("https://vimeo.com/123456789"))
        with self.assertRaises(Invalid):
            is_embeddable("https://example.com/video")
