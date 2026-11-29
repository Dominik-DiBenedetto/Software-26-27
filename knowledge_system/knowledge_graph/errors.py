class DuplicateNodeError(Exception):
    pass
class NodeNotFoundError(Exception):
    pass

class DuplicateEdgeError(Exception):
    pass
class EdgeNotFoundError(Exception):
    pass
class CyclicalReferenceError(Exception):
    pass
class SelfReferenceError(Exception):
    pass
class InvalidFilterError(Exception):
    pass