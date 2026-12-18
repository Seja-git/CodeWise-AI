def format_response(message, success):

    return {
        "message": message,
        "success": success
    }


def calculate_total(values):

    return sum(values)


def calculate_average(values):

    if not values:
        return 0

    return sum(values) / len(values)