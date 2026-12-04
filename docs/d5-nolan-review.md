# D5 verification and review

Reviewed the `integration` snapshot at `1fe64f3` on December 4, 2026. The
Week 6 brief, [D3 implementation PR](https://github.com/FR1X10N/AJN-prgrm-repository/pull/14)
and [D3 module issues](https://github.com/FR1X10N/AJN-prgrm-repository/issues?q=is%3Aissue+D3)
provided the security criteria. The original D3 document was unavailable, so
this review cannot confirm requirements absent from those sources.

## Verification

- `python -m unittest discover -s tests -v` passed all 26 tests on Windows.
  The initial run passed 12 of 13. The failing assertion expected a fixed
  15-character password before the User Mode length changed to 18–25.
  Renaming the existing timeout test brought it into normal discovery.
- The 12 new tests use Python `assert` statements and cover User and Company
  Mode policy behavior, generation and rechecking after a breach, explicit
  display consent, wiping, generic error output, and real JSON cleanup.
  The CLI tests use simulated input and network responses.
- A separate live HIBP check with a public test password returned `BREACHED`.
- [Gitleaks 8.30.1](https://github.com/gitleaks/gitleaks/releases/tag/v8.30.1)
  exited 0 with no findings for the fetched Git history and the working
  directory. Run from the repository root with the default rules:

  ```sh
  gitleaks git --log-opts="--all" --redact=100 .
  gitleaks dir --redact=100 .
  ```

## Security and privacy

| Area | Review result |
| --- | --- |
| Input and hashing | Hidden input fails closed if terminal echo cannot be disabled. SHA-1 is used for HIBP compatibility. The lookup hashes locally. The CLI clears the mutable input buffer after checking and avoids retaining a decoded copy across requests. Immutable Python strings and internal copies can remain in memory. |
| API and credentials | The client sends only the five-character hash prefix over certificate-verified HTTPS. It requests padding and uses no API key. HIBP still receives the prefix and connection metadata, including source IP. The client rejects redirects, bounds the response, validates the response format and reports transport failures separately. |
| Temporary files | The response file contains the API's range suffixes and counts. Lookup and matching stay local. A unique temporary directory and cleanup run on ordinary success and failure. POSIX file permissions are owner-only. Windows relies on inherited ACLs. Abrupt termination can leave residue, and ordinary deletion does not securely erase disk contents. |
| Errors, logs and display | The entry point does not configure application logging. Lookup errors stay distinct from a successful negative result, and generation stops on an inconclusive check. Unknown statuses use a fixed message. Policy file errors distinguish read, encoding, and JSON failures without echoing paths or raw exceptions. Generated passwords appear only after confirmation and may then remain in terminal scrollback. The logging helper accepts arbitrary strings and relies on callers passing fixed non-sensitive messages. |
| Process and misuse | Startup checks for elevated privileges and attempts to disable Unix core dumps. Startup proceeds if these protections are unavailable. Windows crash dumps, swap, and hibernation depend on OS configuration. A local Company Mode policy can request impractically large lengths, and the CLI has no rate limit for repeated checks. |
| Policy differences from D3 | User Mode currently accepts any input for lookup, while the D3 issue specifies a user minimum length. Company Mode has no setting to disable the manual option. The existing generation range and policy schema are preserved. |
| Repository data | The legacy `API/ip_api_test_response.json` contains IP and location fields whose provenance was not verified. [PR #22](https://github.com/FR1X10N/AJN-prgrm-repository/pull/22) proposes removal from the current tree and replacement of real names in module headers. Removal from the tree leaves earlier copies in Git history. Gitleaks checks known secret patterns and does not validate personal data. |

## Quality review

- Reused the password-wipe helper in the CLI and removed an unnecessary
  random draw in Company Mode. Added docstrings to the CLI entry points and
  breach-check orchestrator and removed a stale inline status comment.
- The HTTP client validates untrusted response text and storage independently
  parses its input for JSON conversion. Those checks serve separate call sites.
- CLI prompts, the Company Mode schema, and the pending banner and README
  work keep their existing behavior. EOF at a menu prompt can still raise
  an exception. Interactive terminal behavior and POSIX-only protections
  were outside the Windows test run.
