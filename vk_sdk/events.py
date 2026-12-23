class EventType:
    ON = 1
    ONCE = 2

class Event(object):
    """Custom class for event handling"""
    callbacks = {}

    __slots__ = ("name", "func", "param")

    def __init__(self, name, func, param=""):
        self.name = name
        self.func = func
        self.param = param
        Event.callbacks.setdefault(name, {})[self] = None

    def __repr__(self):
        return f"Event(name={self.name}, func={self.func}, param={self.param})"


def on(name):
    """
    The on function is a decorator that registers an event handler.
    It takes the name of the event as its first argument, and a function as its second argument.
    The decorated function will be called whenever the named event is triggered.

    :param name: Used to Identify the event.
    :return: A function that takes a function as an argument.
    """
    def func_wrap(func):
        Event(name, func, EventType.ON)
    return func_wrap


def once(name):
    """
    The once function is a decorator that will only call the decorated function once. 
    The decorated function will be called whenever the named event is triggered and then callback will be removed.

    :param name: Used to Identify the event.
    :return: A function that takes a function as an argument.
    """
    def func_wrap(func):
        Event(name, func, EventType.ONCE)
    return func_wrap


def emit(name, *args, **kwargs):
    callbacks = Event.callbacks.get(name)
    to_raise = []
    if callbacks is not None:
        snapshot = list(callbacks)
        for callback in snapshot:
            if callback not in Event.callbacks[name]:
                continue
            if callback.param is EventType.ONCE and callback in Event.callbacks[name]:
                del Event.callbacks[name][callback]
            try:
                callback.func(*args, **kwargs)
            except Exception as e:
                to_raise.append(e)

    if to_raise:
        raise ExceptionGroup(
            "Exception(s) occurred in the callbacks", to_raise)