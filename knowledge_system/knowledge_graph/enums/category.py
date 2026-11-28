import enum

class Category(enum.Enum):
    UNDEFINED = enum.auto()
    KINEMATICS = enum.auto()
    DYNAMICS = enum.auto()
    ENERGY = enum.auto()
    MOMENTUM = enum.auto()