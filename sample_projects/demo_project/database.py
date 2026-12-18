users = [
    {
        "username": "admin",
        "password": "dummy_hash"
    },
    {
        "username": "student",
        "password": "another_hash"
    }
]


def get_user(username):

    for user in users:

        if user["username"] == username:

            return user

    return None


def get_all_users():

    return users