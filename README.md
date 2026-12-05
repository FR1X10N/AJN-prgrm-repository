# pwned.py – Password Breach Checker

A command-line tool that checks whether a password has appeared in known data
breaches, using the free [Have I Been Pwned](https://haveibeenpwned.com/Passwords)
Pwned Passwords API. If a password is breached or breaks the company policy,
the tool can generate a secure replacement.

Developed as a 7-week international university project (Global API Project)
by students from the United States and Germany.

## Purpose

Reused and leaked passwords are one of the most common causes of account
takeovers. Following NIST SP 800-63B-4, passwords should be screened against
lists of compromised passwords and changed when a compromise is known.
`pwned.py` lets every employee or private user do this check themselves,
without typing a real password into a website.

## How it works (privacy)

The password **never leaves your computer**:

1. The password is entered hidden (no echo) and kept in a mutable buffer.
2. It is hashed locally with SHA-1.
3. Only the **first 5 characters** of the hash are sent over HTTPS to the
   range API (k-anonymity). The request is padded so its size reveals nothing.
4. The API returns several hundred hash endings for that prefix. The
   comparison with your hash ending happens **locally**.
5. The temporary response file is deleted, and the password buffer is
   overwritten with zeros.

No API key is needed, and nothing is stored permanently.

## Installation

Requirements: **Python 3.10 or newer**. No third-party packages are needed;
only Python's standard library is used.

```bash
git clone https://github.com/FR1X10N/AJN-prgrm-repository.git
cd AJN-prgrm-repository
```

Alternatively, download the ZIP from GitHub (**Code → Download ZIP**) and
extract it.

On Windows, use `py` instead of `python` if the `python` command is not found.

## Usage

Run the program from the project folder:

| Purpose | Command |
|---|---|
| Check a password (User Mode) | `python .` |
| Use a company policy (Company Mode) | `python . --company-mode --policy policy.json` |
| Show all options | `python . --help` |

Exit at any time with **Ctrl+C**.

### User Mode

The default mode for private users. Generated passwords are 18 to 25
characters long (random length) and use letters, digits and special characters.

### Company Mode

A company can define its own rules in a JSON policy file, for example:

```json
{
  "min_length": 12,
  "max_length": 64,
  "require_special": true,
  "exclude_special": ["'", "\"", "\\"]
}
```

| Field | Meaning |
|---|---|
| `min_length` / `max_length` | Allowed password length |
| `require_special` | `true` if a password must contain a special character |
| `exclude_special` | Special characters that must not be used |

A missing or invalid policy file stops the program with a clear message; it
never falls back silently to User Mode.

## Example session

```text
$ python . --company-mode --policy policy.json
+----------------------------------------------------------------------+
| pwned.py  v1.0.0                                                     |
| Check passwords against known data breaches (Have I Been Pwned)      |
+----------------------------------------------------------------------+
...
Enter the password you want to check or [Ctrl+C] to exit:

This password was found in known data breaches.

The password does not comply with the active policy.
Active policy: {'min_length': 12, 'max_length': 64, 'require_special': True, 'exclude_special': ["'", '"', '\\']}

Generate a new password [i] or set one manually [ii]? i

A new, randomly generated password is ready. It wasn't found in any known data breaches. Would you like to display it? [y/n] y
Generated password: Gi{n+rbO2Wd7po4/7m~QdBpT:L>wlIE?+Wbrl~y

Enter the password you want to check or [Ctrl+C] to exit:
```

- The password input is hidden on purpose, so it does not appear on screen.
- `[i]` generates a password that is checked against the API before it is offered.
- `[ii]` shows tips for creating a strong password yourself (long, unique, MFA).
- If you choose not to display a generated password, it is discarded and never stored.
- After each check the program asks for the next password. Exit with **Ctrl+C**.
  (There is no `quit` command, so that "quit" itself can still be checked as a password.)

## Results and error messages

| Message | Meaning |
|---|---|
| This password was found in known data breaches. | Change this password. |
| No breach was found for this password. | The password is not in the breach database. |
| Network error: the API host could not be reached. | No internet connection or the API is down. |
| The API request timed out. | The API did not answer within 5 seconds. |
| The API returned an error or an invalid response. | Unexpected answer from the API. |
| The password check failed because of a local error. | A problem on your computer (e.g. temporary file). |

If a check cannot be completed, the program never claims the password is safe.

## Running the tests

```bash
python -m unittest discover tests
```

## Project structure and authors

| Module | Responsibility | Author (GitHub) |
|---|---|---|
| `__main__.py` | Entry point | alicanli09 |
| `banner.py` | Startup banner | alicanli09 |
| `cli.py` | Arguments, workflow, output | joCSM |
| `policy.py` | Loading and checking the company policy | joCSM |
| `password.py` | Reading, wiping, hashing and generating passwords | FR1X10N |
| `breach_check.py` | One complete breach check | FR1X10N |
| `api_client.py` | HTTPS request to the range API | FR1X10N |
| `storage.py` | Temporary JSON file of the API response | alicanli09 |
| `safe_logging.py` | Logging without sensitive data | alicanli09 |
| `process_security.py` | Refuses admin rights, disables core dumps | alicanli09 |
| `tests/` | Unit and assertion tests | all |

## Known limitations

- **Internet required:** without a connection, passwords cannot be checked.
- **Python strings in memory:** `getpass` returns an immutable string that
  cannot be overwritten. The program wipes its own buffer, but copies made
  by Python itself may remain in memory until the program ends.
- **Displayed passwords:** a generated password is shown only once and only
  if you confirm. It can still remain in the terminal scrollback or be
  captured by screen sharing, terminal recording or monitoring software.
  Use a trusted local session without screen sharing or recording, save the
  password directly in a password manager, and close the terminal afterwards
  (clearing the screen does not reliably remove the scrollback).
- **"Not found" is not "secure":** the database only contains passwords
  that have appeared in breaches. A short or guessable password can still
  be unsafe. Use long passwords and multi-factor authentication (MFA).
- **Company Mode is a convenience, not enforcement:** users can start the
  program without the policy. The real policy must be enforced by the
  company's login system.
- **Core dumps** can only be disabled on Unix systems (Linux, macOS).
- **Trusted device:** on a computer that is already compromised (e.g.
  keylogger), no software can keep a password secret.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) and the
[GitHub Collaboration Guide](docs/GitHub.md).

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE)
file for details.
