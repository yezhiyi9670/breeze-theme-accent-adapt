from typing import TextIO


class Color:
    def __init__(self):
        raise NotImplementedError('TODO')

class KDEColorScheme:
    def __init__(self):
        raise NotImplementedError('TODO')

def load_color_scheme(input: TextIO) -> KDEColorScheme:
    raise NotImplementedError('TODO')

def dump_color_scheme(scheme: KDEColorScheme, output: TextIO) -> None:
    raise NotImplementedError('TODO')
