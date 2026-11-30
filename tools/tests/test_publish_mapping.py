"""Tests for the deferral in tools/publish-mapping.py.

The publisher runs from a timer against a ministry server that answers 500 while
it republishes and 404 once it takes the archive down - both seen on 27-28
November 2026. What matters is which failures it retries, which it reports as
"ask again next hour" (so the unit is not marked failed), and which it leaves as
a real failure for someone to look at.
"""

import contextlib
import importlib.util
import io
import pathlib
import sys
import unittest
import urllib.error

HERE = pathlib.Path(__file__).resolve().parent
TOOLS = HERE.parent
sys.path.insert(0, str(TOOLS))

spec = importlib.util.spec_from_file_location(
    "publish_mapping", TOOLS / "publish-mapping.py")
publish = importlib.util.module_from_spec(spec)
spec.loader.exec_module(publish)


def http_error(code):
    return urllib.error.HTTPError(
        "https://portal.example/JDF.zip", code, "boom", {}, None)


def transient_code(code):
    """`transient()` for one HTTP status, closing the error object it is given."""
    error = http_error(code)
    try:
        return publish.transient(error)
    finally:
        error.close()


class ClassificationTests(unittest.TestCase):
    def test_a_broken_portal_is_transient(self):
        for code in (500, 502, 503, 504, 429, 408):
            with self.subTest(code=code):
                self.assertTrue(transient_code(code))

    def test_a_wrong_request_is_not_transient(self):
        for code in (400, 403, 404, 410):
            with self.subTest(code=code):
                self.assertFalse(transient_code(code))

    def test_network_failures_are_transient(self):
        for error in (urllib.error.URLError("timed out"),
                      ConnectionResetError("reset"),
                      TimeoutError("timed out")):
            with self.subTest(error=type(error).__name__):
                self.assertTrue(publish.transient(error))

    def test_a_bug_is_not_transient(self):
        self.assertFalse(publish.transient(KeyError("Linky.txt")))
        self.assertFalse(publish.transient(ValueError("bad etag")))


class AttemptTests(unittest.TestCase):
    def setUp(self):
        self.original = publish.BACKOFF
        publish.BACKOFF = (0, 0)

    def tearDown(self):
        publish.BACKOFF = self.original

    def test_a_transient_failure_is_retried_then_deferred(self):
        calls = []

        def operation():
            calls.append(1)
            error = http_error(500)
            self.addCleanup(error.close)
            raise error

        with self.assertRaises(publish.Defer) as caught:
            publish.attempt("polling", operation)
        self.assertEqual(len(calls), publish.ATTEMPTS)
        self.assertIn("HTTP Error 500", str(caught.exception))

    def test_a_retry_that_succeeds_is_used(self):
        calls = []

        def operation():
            calls.append(1)
            if len(calls) < 2:
                raise urllib.error.URLError("temporary")
            return "ok"

        self.assertEqual(publish.attempt("polling", operation), "ok")
        self.assertEqual(len(calls), 2)

    def test_a_missing_archive_is_deferred_without_retrying(self):
        """404 means the portal took the archive down or moved it: not ours."""
        calls = []

        def operation():
            calls.append(1)
            error = http_error(404)
            self.addCleanup(error.close)
            raise error

        with self.assertRaises(publish.Defer) as caught:
            publish.attempt("polling", operation, hint=" listed here")
        self.assertEqual(len(calls), 1, "a 404 will not change within the run")
        self.assertIn("HTTP Error 404", str(caught.exception))
        self.assertIn("listed here", str(caught.exception))

    def test_a_refused_request_is_deferred_too(self):
        for code in (401, 403, 410):
            with self.subTest(code=code):
                error = http_error(code)
                self.addCleanup(error.close)
                with self.assertRaises(publish.Defer):
                    publish.attempt("polling", lambda error=error: (_ for _ in ()).throw(error))

    def test_our_own_failure_still_fails_the_unit(self):
        calls = []

        def operation():
            calls.append(1)
            raise KeyError("Linky.txt")

        with self.assertRaises(KeyError):
            publish.attempt("building", operation)
        self.assertEqual(len(calls), 1)


class UnusableTests(unittest.TestCase):
    """An archive the region cannot use is a deferral with a distinct word."""

    def test_unusable_is_a_deferral(self):
        self.assertTrue(issubclass(publish.Unusable, publish.Defer))

    def test_it_is_reported_as_refused_not_deferred(self):
        # refresh-mapping.sh mails on the word, so it has to be the printed one.
        original = publish.publish

        def refuse(arguments):
            raise publish.Unusable("the archive yields 10 lines for this region")

        publish.publish = refuse
        original_argv = sys.argv
        sys.argv = ["publish-mapping.py", "/tmp/out.json"]
        try:
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = publish.main()
        finally:
            publish.publish = original
            sys.argv = original_argv
        self.assertEqual(code, publish.DEFERRED)
        self.assertTrue(out.getvalue().startswith("refused: "), out.getvalue())


class HintTests(unittest.TestCase):
    def test_the_directory_is_where_the_message_points(self):
        self.assertEqual(
            publish.directory_of("https://portal.example/pub/JDF/JDF.zip"),
            "https://portal.example/pub/JDF/")

    def test_a_url_without_a_slash_is_returned_as_it_is(self):
        self.assertEqual(publish.directory_of("JDF.zip"), "JDF.zip")


class ExitCodeTests(unittest.TestCase):
    def test_deferred_is_ex_tempfail(self):
        self.assertEqual(publish.DEFERRED, 75)


if __name__ == "__main__":
    unittest.main()
