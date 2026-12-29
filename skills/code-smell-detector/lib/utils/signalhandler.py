import sys


class SignalHandler():
    def __init__(self, workers):
        self._workers = workers

    def __call__(self, signum, frame):
        for worker in self._workers:
            worker.terminate()

        sys.exit(False)
