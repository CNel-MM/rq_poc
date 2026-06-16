import time


def add(x, y, wait):
    time.sleep(wait)
    return x + y


def bad_task():

    raise Exception("Bad task, bad!")
