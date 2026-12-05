#!/usr/bin/python3
"""Load and validate password policies.

This module loads a password policy from a JSON file in Company Mode,
checks that the policy contains the expected fields and valid values, and
validates passwords against its length and special-character requirements.
In User Mode, no policy is applied.

Owner: joCSM
"""

import json
import string
from pathlib import Path


def load_policy(args):
    """Return the active policy, or None in User Mode."""
    # No policy is needed when the program is running in User Mode.
    if not args.company_mode:
        return None

    # Convert the supplied path string into a Path object.
    policy_path = Path(args.policy)

    try:
        # Open the policy file as UTF-8 text and parse its JSON contents.
        with policy_path.open("r", encoding="utf-8") as file:
            policy = json.load(file)
    except (OSError, ValueError) as exc:
        # ValueError covers JSONDecodeError and UnicodeDecodeError.
        # Stop the program with a clear error if the file cannot be read or parsed.
        raise SystemExit(f"Invalid policy file: {exc}")

    # Require the policy to contain exactly these four fields.
    required_keys = {
        "min_length",
        "max_length",
        "require_special",
        "exclude_special",
    }

    # Reject policies that are not JSON objects or have missing/extra fields.
    if not isinstance(policy, dict) or set(policy) != required_keys:
        raise SystemExit(
            "Invalid policy: expected exactly these fields: "
            "min_length, max_length, require_special, and exclude_special."
        )

    # Assign the policy values to local variables for validation.
    min_length = policy["min_length"]
    max_length = policy["max_length"]
    require_special = policy["require_special"]
    exclude_special = policy["exclude_special"]

    # In Python, bool is a subclass of int, so check the types explicitly.
    if type(min_length) is not int or type(max_length) is not int:
        raise SystemExit("min_length and max_length must be integers.")

    # Require a positive minimum length and a maximum no smaller than the minimum.
    if min_length < 1 or max_length < min_length:
        raise SystemExit(
            "Password lengths must be valid: 1 <= min_length <= max_length."
        )

    # Ensure the special-character requirement is a true Boolean value.
    if type(require_special) is not bool:
        raise SystemExit("require_special must be true or false.")

    # Ensure each excluded character is represented by a one-character string.
    if not isinstance(exclude_special, list) or not all(
        isinstance(char, str) and len(char) == 1 for char in exclude_special
    ):
        raise SystemExit(
            "exclude_special must be a list containing single characters."
        )

    # Find punctuation characters that are allowed by this policy.
    allowed_specials = set(string.punctuation) - set(exclude_special)

    # Reject policies that require a special character but exclude them all.
    if require_special and not allowed_specials:
        raise SystemExit(
            "Invalid policy: require_special is true, but all special characters "
            "are excluded."
        )

    # Return the validated policy for use by the rest of the program.
    return policy


def validate_password_policy(password, policy):
    """Return True if the password complies with the policy."""
    # In User Mode, there is no active policy to enforce.
    if policy is None:
        return True

    # Passwords must be strings to be checked by this function.
    if not isinstance(password, str):
        return False

    # Check that the password length is within the configured limits.
    if not policy["min_length"] <= len(password) <= policy["max_length"]:
        return False

    # Collect punctuation characters that the policy excludes.
    excluded_specials = set(policy["exclude_special"])
    # Find punctuation characters present in the password.
    password_specials = {
        char for char in password
        if char in string.punctuation
    }

    # Reject the password if it contains any excluded punctuation character.
    if password_specials & excluded_specials:
        return False

    # If required, ensure the password contains at least one allowed special character.
    if policy["require_special"]:
        allowed_specials = set(string.punctuation) - excluded_specials
        if not password_specials & allowed_specials:
            return False

    # The password passed all checks.
    return True
