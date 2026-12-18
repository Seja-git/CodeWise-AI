import hashlib


def hash_password(password):

    return hashlib.sha256(
        password.encode()
    ).hexdigest()


def authenticate_user(user, password):

    hashed = hash_password(password)

    return user["password"] == hashed