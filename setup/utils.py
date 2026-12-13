import os


def get_guest_id(request) -> str:
    return request.headers.get(os.getenv("SESSION_KEY"))
