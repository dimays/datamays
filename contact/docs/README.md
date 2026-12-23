# contact

The contact form. One form, one email, no database, about 100 lines.

## What it does

A visitor submits name, email and a message, and it's emailed to
`CONTACT_RECIPIENT_EMAIL` through the configured SMTP account (Gmail).
**Nothing is stored.** The email is the only copy.

| Path | What |
|---|---|
| `/contact/` | The form |
| `/contact/success/` | The thank-you page |

## The one thing worth knowing

**Email delivery depends on `EMAIL_HOST_USER` and `EMAIL_HOST_PASSWORD`.**
If sending fails, the visitor gets an error page, the error is reported to
Sentry, and the message is gone: `send_mail` runs with `fail_silently=False`
and there's no saved record to resend. If someone reports an error when
writing in, check the config vars before checking the code.

If someone says they saw the thank-you page and you got nothing, the mail
server accepted it. Check that `CONTACT_RECIPIENT_EMAIL` is right, then look
in spam.

The finance app's alerts and scheduled reports use the same SMTP settings, so
a mail problem here is usually a mail problem there too.

## Tests

```bash
uv run python manage.py test contact --settings=datamays.settings_test
```

Mail is captured by Django's locmem backend under the test settings. No test
sends real email.
