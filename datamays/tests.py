"""How settings.py behaves when it's first read.

Settings are read once per process, so each case starts a fresh one with its
own environment. PYTHON_DOTENV_DISABLED keeps the developer's .env out of it,
and no DATABASE_URL is passed, so nothing here can reach a real database.
"""

import os
import subprocess
import sys

from django.conf import settings
from django.test import SimpleTestCase


def start(code, **env):
    return subprocess.run(
        [sys.executable, "-c", code],
        cwd=settings.BASE_DIR,
        env={
            "PATH": os.environ.get("PATH", ""),
            "PYTHON_DOTENV_DISABLED": "1",
            "DJANGO_SETTINGS_MODULE": "datamays.settings",
            **env,
        },
        capture_output=True,
        text=True,
        timeout=60,
    )


SHOW = (
    "from django.conf import settings as s;"
    "print(s.WORKING_ENV, s.SECURE_SSL_REDIRECT, '127.0.0.1' in s.ALLOWED_HOSTS)"
)


class WorkingEnvTests(SimpleTestCase):
    def test_unset_gets_the_production_rules(self):
        r = start(SHOW, SECRET_KEY="a-real-one")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("production True False", r.stdout)

    def test_unset_without_a_key_says_what_to_do(self):
        r = start(SHOW)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("ImproperlyConfigured", r.stderr)
        self.assertIn("WORKING_ENV=dev", r.stderr)

    def test_a_blank_key_is_a_missing_key(self):
        r = start(SHOW, SECRET_KEY="")
        self.assertIn("ImproperlyConfigured", r.stderr)

    def test_dev_starts_with_nothing_else_set(self):
        r = start(SHOW, WORKING_ENV="DEV")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("dev False True", r.stdout)


class LoggingTests(SimpleTestCase):
    ERROR = (
        "import django, logging; django.setup();"
        "logging.getLogger('django.request').error('it broke');"
        "logging.getLogger('household').info('some detail')"
    )

    def test_an_error_reaches_the_console_once_with_debug_off(self):
        r = start(self.ERROR, SECRET_KEY="a-real-one")
        self.assertEqual(r.stderr.count("ERROR django.request: it broke"), 1, r.stderr)
        self.assertNotIn("some detail", r.stderr)

    def test_log_level_turns_the_detail_up(self):
        r = start(self.ERROR, SECRET_KEY="a-real-one", LOG_LEVEL="info")
        self.assertIn("INFO household: some detail", r.stderr)

    def test_tests_cant_reach_a_real_model(self):
        self.assertEqual(settings.OPENAI_API_KEY, "")
