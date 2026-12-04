"""D5 regressions for CLI privacy, policy, and real temporary storage."""

import io
import json
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

import breach_check
import cli
import password
import policy
import storage


class D5Tests(unittest.TestCase):
    def test_user_generation_accepts_both_length_endpoints(self):
        with patch("password.secrets.randbelow", side_effect=[0, 7]):
            assert [len(password.generate_password(None)) for _ in range(2)] == [18, 25]

    def test_company_candidate_satisfies_loaded_policy(self):
        args = SimpleNamespace(
            company_mode=True, policy=Path(__file__).resolve().parents[1] / "policy.json"
        )
        active = policy.load_policy(args)
        candidate = password.generate_password(active)
        assert policy.validate_password_policy(candidate.decode("ascii"), active)

    def test_company_policy_rejects_excluded_punctuation(self):
        active = dict(min_length=2, max_length=4, require_special=False, exclude_special=["!"])
        assert not policy.validate_password_policy("a!b", active)

    def test_company_policy_reports_invalid_utf8(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "policy.json"
            path.write_bytes(b"\xff")
            args = SimpleNamespace(company_mode=True, policy=path)
            with self.assertRaises(SystemExit) as error:
                policy.load_policy(args)
        assert str(error.exception) == "Invalid policy file: expected UTF-8 text."

    def test_company_mode_requires_policy_path(self):
        errors = io.StringIO()
        with patch.object(sys, "argv", ["pwned", "--company-mode"]):
            with self.assertRaises(SystemExit) as error, patch("sys.stderr", errors):
                cli.parse_arguments()
        assert error.exception.code == 2
        assert "--policy FILE is required" in errors.getvalue()

    def test_cli_wipes_input_if_lookup_raises(self):
        candidate = bytearray(b"fixture")
        with patch("cli.check_password_once", side_effect=OSError):
            with self.assertRaises(OSError):
                cli.verify_password(candidate)
        assert candidate == bytearray(len(candidate))

    def test_unknown_status_does_not_echo_arbitrary_text(self):
        output = io.StringIO()
        with redirect_stdout(output):
            cli.report_result("private fixture")
        assert "unexpected status" in output.getvalue()
        assert "private fixture" not in output.getvalue()

    def test_declining_display_hides_generated_password(self):
        output = io.StringIO()
        with patch("builtins.input", return_value=" no "), redirect_stdout(output):
            cli.display_generated_password("private fixture")
        assert output.getvalue().strip() == "The password was discarded and not stored."

    def test_confirming_display_shows_generated_password(self):
        output = io.StringIO()
        with patch("builtins.input", return_value=" YES "), redirect_stdout(output):
            cli.display_generated_password("synthetic candidate")
        assert output.getvalue().strip() == "Generated password: synthetic candidate"

    def test_real_storage_persists_only_range_records(self):
        suffix = "A" * 35
        with TemporaryDirectory() as directory:
            path = Path(directory) / "range.json"
            storage.save_api_response(f"{suffix}:0", path)
            assert json.loads(path.read_text(encoding="utf-8")) == {suffix: 0}
            assert storage.check_suffix_in_response(suffix.lower(), path) == "NOT_FOUND"
            storage.delete_api_response(path)
            assert not path.exists()

    def test_real_storage_lookup_cleans_up_after_match(self):
        candidate = bytearray(b"fixture")
        prefix, suffix = password.hash_and_split_password(candidate)
        with patch("breach_check.query_breach_api", return_value=f"{suffix}:3") as query:
            with patch("storage.save_api_response", wraps=storage.save_api_response) as save:
                assert breach_check.check_password_once(candidate) == "BREACHED"
        assert query.call_args.args == (prefix,)
        assert not save.call_args.args[1].parent.exists()

    def test_cli_rechecks_generated_candidates_after_breach(self):
        original = bytearray(b"fixture")
        first = bytearray(b"rejected fixture")
        second = bytearray(b"verified fixture")
        seen = []

        def lookup(candidate):
            seen.append(bytes(candidate))
            return "NOT_FOUND" if candidate is second else "BREACHED"

        output = io.StringIO()
        with (
            patch("cli.process_security.refuse_if_elevated"),
            patch("cli.process_security.disable_core_dumps"),
            patch.object(sys, "argv", ["pwned"]),
            patch("cli.read_password", side_effect=[original, KeyboardInterrupt]),
            patch("cli.check_password_once", side_effect=lookup),
            patch("password.generate_password", side_effect=[first, second]),
            patch("builtins.input", side_effect=["i", "yes"]),
            redirect_stdout(output),
            self.assertRaises(KeyboardInterrupt),
        ):
            cli.main()
        assert seen == [b"fixture", b"rejected fixture", b"verified fixture"]
        assert "Generated password: verified fixture" in output.getvalue()
        assert all(buffer == bytearray(len(buffer)) for buffer in (original, first, second))
