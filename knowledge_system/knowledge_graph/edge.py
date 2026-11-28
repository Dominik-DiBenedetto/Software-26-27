""" 
A relationship between two nodes.
"""
import dataclasses
from enums import relationship_type

@dataclasses.dataclass
class Edge:
    source_node_id: str
    target_node_id: str
    description: str
    relationship: relationship_type.RelationshipType
    conditions: list
    equation: str
    metadata: dict

    # def __init__(self, attrs):
    #     for key, val in attrs.items():
    #         self.__setattr__(key, val)

    def __str__(self):
        return f"Edge({self.source_node_id}->{self.target_node_id})"

    def serialize(self):
        edge_dict = self.__dict__
        edge_dict["relationship"] = self.relationship.name
        return edge_dict