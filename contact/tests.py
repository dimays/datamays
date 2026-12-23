from unittest.mock import patch

from django.core import mail
from django.test import SimpleTestCase, override_settings
from django.urls import reverse

MESSAGE = {"name": "Ada", "email": "ada@example.com", "message": "Hello there."}


# SimpleTestCase refuses every database query, so these also show that the
# form stores nothing.
@override_settings(CONTACT_RECIPIENT_EMAIL="owner@example.com")
class ContactFormTests(SimpleTestCase):
    def test_a_message_is_emailed(self):
        r = self.client.post(reverse("contact:contact"), MESSAGE)
        self.assertRedirects(r, reverse("contact:contact_success"), fetch_redirect_response=False)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["owner@example.com"])
        self.assertIn("Hello there.", mail.outbox[0].body)
        self.assertIn("ada@example.com", mail.outbox[0].body)

    def test_a_failed_send_is_an_error_not_a_thank_you(self):
        self.client.raise_request_exception = False
        with patch("contact.views.send_mail", side_effect=OSError("no mail server")):
            r = self.client.post(reverse("contact:contact"), MESSAGE)
        self.assertEqual(r.status_code, 500)

    def test_the_hidden_field_stops_a_bot(self):
        r = self.client.post(reverse("contact:contact"), {**MESSAGE, "website": "https://spam.example.com"})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(mail.outbox, [])
