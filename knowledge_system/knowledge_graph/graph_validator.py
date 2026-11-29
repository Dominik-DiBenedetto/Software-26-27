import networkx as nx
from knowledge_graph import KnowledgeGraph
from edge import Edge
from node import Node
from errors import *
from enums.relationship_type import RelationshipType

"""
Unique node IDs - Duplicates
Valid edge endpoints - Ensure edge node endpoints exist
Valid relationship types - check relationship types
No invalid self-referencing edges - make sure things arent depending on/referencing themselves
No prerequisite cycles - make sure if a is prereq of b that b isnt pre req of a
"""

class GraphValidator:
    def __init__(self, graph: KnowledgeGraph):
        if not isinstance(graph, KnowledgeGraph): raise TypeError("Graph must be of type KnowledgeGraph")
        self.graph: KnowledgeGraph = graph
    
    def validate_edge_endpoints(self) -> bool:
        for edge in list(self.graph.graph.edges):
            node1: Node = self.graph.retrieve_node(edge[0])
            node2: Node = self.graph.retrieve_node(edge[1])
            if not node1 or not node2:
                raise NodeNotFoundError("Edge missing endpoint(s)!")
            if node1 == node2:
                raise SelfReferenceError()
        return True

    def has_no_duplicate_nodes(self) -> bool:
        nodes = list(self.graph.graph.nodes)
        return len(nodes) == len(set(nodes))
    
    def validate_relationship_types(self):
        pass
        
    def check_prereq_cycles(self) -> bool:
        return nx.is_directed_acyclic_graph(self.graph.graph)
    
    def validate_all(self):
        self.has_no_duplicate_nodes()
        self.validate_edge_endpoints()
        self.validate_relationship_types()
        self.check_self_referencing()
        self.check_prereq_cycles()

