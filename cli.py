#!/usr/bin/python3

import process_security
from breach_check import check_password_once
from password import generate_unbreached_password, read_password
from policy import load_policy, validate_password_policy


def parse_arguments():
    import argparse

    parser = argparse.ArgumentParser(
        description="Checks passwords and optionally supports Company Mode."
    )
    parser.add_argument(
        "--company-mode",
        action="store_true",
        help="Start the program in Company Mode.",
    )
    parser.add_argument(
        "--policy",
        metavar="FILE",
        help="Path to the policy JSON file (required in Company Mode).",
    )

    args = parser.parse_args()

    if args.company_mode and not args.policy:
        parser.error("--policy FILE is required in Company Mode.")
    if args.policy and not args.company_mode:
        parser.error("--policy can only be used together with --company-mode.")

    return args


def verify_password(password):
    """Check the password once, then clear its mutable buffer."""
    try:
        return check_password_once(password)
    finally:
        # Overwrite the password buffer, even if the check raises an exception.
        password[:] = b"\x00" * len(password)


def report_result(result):
    """Print the password check result in the terminal."""
    messages = {
        "BREACHED": "\nThis password was found in known data breaches.",
        "NOT_FOUND": "\nGood News! No breach was found for this password.",
        "NETWORK_ERROR": "\nNetwork error: the API host could not be reached.",
        "API_TIMEOUT": "\nThe API request timed out.",
        "API_ERROR": "\nThe API returned an error or an invalid response.",
        "CHECK_ERROR": "\nThe password check failed because of a local error.",
    }

    print(messages.get(result, f"Unexpected result: {result}"))


def display_generated_password(password):
    """Display a generated password after the user confirms."""
    confirmation = input(
        "\nA new, randomly generated password is ready. It wasn’t found in any known data breaches. Would you like to display it? [y/n] "
    ).strip().lower()

    if confirmation in {"y", "yes"}:
        print(f"Generated password: {password}")
    if confirmation in {"n", "no"}:
        print(f"The password was discarded and not stored.")


def main():
    process_security.refuse_if_elevated()
    process_security.disable_core_dumps()

    args = parse_arguments()
    policy = load_policy(args)

    while True:
        password = read_password("\nEnter the password you want to check or [Ctrl+C] to exit: ")

        try:
            password_text = password.decode("utf-8")
        except UnicodeDecodeError:
            password[:] = b"\x00" * len(password)
            print("\nThe password must be valid UTF-8. Please try again.")
            continue

        complies_with_policy = validate_password_policy(password_text, policy)

        # Check for breaches regardless of policy compliance.
        result = verify_password(password)
        report_result(result)

        if not complies_with_policy:
            print("\nThe password does not comply with the active policy.")
            print(f"Active policy: {policy}")

        should_offer_generation = (
            not complies_with_policy or result == "BREACHED"
        )

        if should_offer_generation:
            if not complies_with_policy:
                prompt = (
                    "\nGenerate a new password [i] or set one manually [ii]? "
                )
            else:
                prompt = (
                    "\nGenerate an unbreached password [i] "
                    "or set one manually [ii]? "
                )

            choice = input(prompt).strip().lower()

            if choice == "i":
                generated_password = generate_unbreached_password(
                    policy,
                    check_password_once,
                )

                if generated_password is None:
                    print("\nCould not generate a verified password.")
                else:
                    display_generated_password(generated_password)

            elif choice == "ii":
                print(
                    "\nTips: Use a long, unique password. For example, remember the "
                    "sentence 'Bright owls guard 7 ancient keys while silver foxes "
                    "wander through moonlit forests and watch distant stars above "
                    "villages at night.' Taking the first letter of each word and "
                    "keeping the number gives 'Bog7akwsfwtmfawdsavn' (20 characters). "
                    "This is only an example—do not use it as your actual password. "
                    "Avoid common phrases, personal details, and passwords used for "
                    "other accounts. Enable multi-factor authentication (MFA) wherever "
                    "it is available.\n"
                )
