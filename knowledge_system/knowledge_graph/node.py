"""
Node - an individual concept
Node should contain:
    Concept name.
    Definition.
    Relevant equations.
    Prerequisite concepts.
    Common misconceptions.
    Examples.
"""
import dataclasses
from knowledge_system.knowledge_graph.enums.category import Category

@dataclasses.dataclass
class Node:
    id: str
    name: str
    definition: str
    category: Category
    equations: list[str]
    examples: list[str]
    difficulty: int
    metadata: dict

    def __str__(self):
        return f"Node({self.id}/{self.name})"
    
    def serialize(self):
        node_dict = self.__dict__.copy()
        node_dict["category"] = self.category.name
        return node_dict
