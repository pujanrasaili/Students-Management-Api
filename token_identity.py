import hashlib
import hmac


def account_fingerprint(user):
    return hashlib.sha256(
        user.password.encode("utf-8")
    ).hexdigest()


def matches_account_fingerprint(user, fingerprint):
    if not isinstance(fingerprint, str):
        return False

    return hmac.compare_digest(
        account_fingerprint(user),
        fingerprint
    )
