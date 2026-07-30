from backend.data_collection.retry_handler import RetryHandler

counter = 0


def unstable():

    global counter

    counter += 1

    print("Attempt", counter)

    if counter < 3:
        raise RuntimeError("Temporary failure")

    return "Success"


retry = RetryHandler(attempts=5, delay=1)

print(retry.execute(unstable))