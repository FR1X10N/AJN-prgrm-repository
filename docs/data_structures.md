# Use of lists and dictionaries

Requirement from the supervisor: the program should use at least one list and
one dictionary in a meaningful way. Both are used where they fit the problem
best, not only to meet the requirement.

## Dictionaries

| Where | What it stores | Why a dictionary |
|---|---|---|
| `storage.py` – `save_api_response()` / `check_suffix_in_response()` | API response as `{hash_suffix: breach_count}`, saved as JSON | The core lookup: we must find one suffix among several hundred. A dictionary finds it in constant time (`entries.get(suffix)`), and the count tells us whether the entry is real (> 0) or padding (0). The structure also maps directly to a JSON object. |
| `cli.py` – `report_result()` | `{result_status: user_message}` | Maps each check result (`BREACHED`, `NOT_FOUND`, `NETWORK_ERROR`, ...) to its message. A new status needs only one new entry instead of another `if`/`elif` branch. |
| `policy.py` – `load_policy()` | Company policy loaded from JSON (`min_length`, `max_length`, `require_special`, `exclude_special`) | The policy file is a JSON object, so it becomes a dictionary. Each rule is accessed by its name, e.g. `policy["min_length"]`. |

## Lists

| Where | What it stores | Why a list |
|---|---|---|
| `policy.json` / `policy.py` – `exclude_special` | Special characters a company does not allow | An ordered collection of any length that the company can extend; JSON arrays become Python lists. |
| `password.py` – `generate_password()` | The characters of a new password | A list is mutable, so the characters can be collected first and then shuffled with `secrets.SystemRandom().shuffle()`. This puts the required special character at a random position. A string could not be shuffled in place. |
| `banner.py` – `MAINTAINERS`, `USAGE` | Maintainer usernames and usage examples | Ordered entries that are printed one after another. |

## Related: sets

`api_client.py` uses a set (`seen`) to detect duplicate records in the API
response, and `policy.py` uses sets to compare allowed and excluded special
characters. A set is the right choice here because only membership matters,
not order or duplicates.

## Conclusion

The requirement is met: dictionaries are central to the breach lookup and the
result messages, and lists are needed for the character shuffling in password
generation and for the configurable list of excluded characters.
