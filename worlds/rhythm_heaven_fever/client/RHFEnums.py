import enum

class LevelCompletion(enum.IntEnum):
    NOTRECEIVED = 0
    TRYAGAIN = 1
    OK = 2
    SUPERB = 3
    PERFECT = 4

class Region(enum.IntEnum):
    US = 0x45
    JP = 0x4a
    EU = 0x50
    KR = 0x4b