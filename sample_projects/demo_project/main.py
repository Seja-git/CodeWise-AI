from auth import authenticate_user
from database import get_user
from sample_projects.demo_project.utils import format_response


def login(username, password):

    user = get_user(username)

    if user and authenticate_user(user, password):

        return format_response(
            "Login successful",
            True
        )

    return format_response(
        "Invalid credentials",
        False
    )


def logout(username):

    return format_response(
        f"{username} logged out",
        True
    )


if __name__ == "__main__":

    result = login("admin", "password123")

    print(result)