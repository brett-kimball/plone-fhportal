"""The sync worker talks to Plone only through plone.restapi.

These tests send the payloads the worker will send and check the results, so
a schema change that breaks the sync fails here first.
"""
import unittest

import requests
from fhportal.obituaries.testing import REST_FUNCTIONAL_TESTING
from plone.app.testing import SITE_OWNER_NAME
from plone.app.testing import SITE_OWNER_PASSWORD


OBITUARY = {
    "@type": "Obituary",
    "id": "jane-q-doe-101",
    "title": "Jane Q. Doe",
    "description": "Jane Q. Doe of Marysville, 1940-2026",
    "publication_id": 101,
    "first_name": "Jane",
    "middle_name": "Q",
    "last_name": "Doe",
    "birth_date": "1940-03-04",
    "death_date": "2026-06-01",
    "hide_dob": False,
    "home_city": "Marysville",
    "home_state": "OH",
    "text": {"data": "<p>Jane loved gardening.</p>", "content-type": "text/html"},
}


class TestRestApi(unittest.TestCase):
    layer = REST_FUNCTIONAL_TESTING

    def setUp(self):
        self.base = self.layer["portal"].absolute_url()
        self.api = requests.Session()
        self.api.auth = (SITE_OWNER_NAME, SITE_OWNER_PASSWORD)
        self.api.headers.update({"Accept": "application/json"})

    def _create(self, payload=None):
        return self.api.post(self.base + "/obituaries", json=payload or OBITUARY)

    def test_create_read_update_publish_and_delete(self):
        response = self._create()
        self.assertEqual(response.status_code, 201, response.text)
        body = response.json()
        self.assertEqual(body["@type"], "Obituary")
        self.assertEqual(body["publication_id"], 101)
        self.assertEqual(body["death_date"], "2026-06-01")
        url = body["@id"]

        patched = self.api.patch(url, json={"home_city": "Columbus", "hide_dob": True})
        self.assertEqual(patched.status_code, 204, patched.text)
        got = self.api.get(url).json()
        self.assertEqual(got["home_city"], "Columbus")
        self.assertTrue(got["hide_dob"])

        published = self.api.post(url + "/@workflow/publish")
        self.assertEqual(published.status_code, 200, published.text)
        anonymous = requests.get(url, headers={"Accept": "application/json"})
        self.assertEqual(anonymous.status_code, 200)

        self.assertEqual(self.api.delete(url).status_code, 204)

    def test_lookup_by_publication_id_via_search(self):
        self._create()
        result = self.api.get(
            self.base + "/@search",
            params={"portal_type": "Obituary", "obit_publication_id": 101,
                    "metadata_fields": ["publication_id", "last_name"]},
        ).json()
        self.assertEqual(result["items_total"], 1)
        self.assertEqual(result["items"][0]["last_name"], "Doe")
        self.assertEqual(result["items"][0]["publication_id"], 101)  # int column

    def test_video_child_accepts_vimeo_and_rejects_others(self):
        url = self._create().json()["@id"]
        good = self.api.post(url, json={
            "@type": "Video", "title": "Service",
            "url": "https://vimeo.com/123456789/d8d510c17b", "kind": "embed"})
        self.assertEqual(good.status_code, 201, good.text)
        bad = self.api.post(url, json={
            "@type": "Video", "title": "Evil", "url": "https://evil.example/x"})
        self.assertEqual(bad.status_code, 400, bad.text)

    def test_event_child(self):
        url = self._create().json()["@id"]
        response = self.api.post(url, json={
            "@type": "Event", "title": "Funeral Service",
            "start": "2026-06-05T11:00:00", "end": "2026-06-05T12:00:00"})
        self.assertEqual(response.status_code, 201, response.text)

    def test_document_child_is_refused(self):
        url = self._create().json()["@id"]
        response = self.api.post(url, json={"@type": "Document", "title": "No"})
        self.assertEqual(response.status_code, 403, response.text)
