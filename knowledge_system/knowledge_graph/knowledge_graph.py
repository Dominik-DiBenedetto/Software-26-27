"""
Add nodes.
Add edges.
Remove nodes.
Remove edges.
Retrieve nodes by ID.
Retrieve edges by ID.
"""
import networkx as nx
import json, os, schemas
from edge import Edge
from node import Node
from errors import *
from enums.relationship_type import RelationshipType

class KnowledgeGraph:
    def __init__(self):
        self.graph = nx.DiGraph()

    def get_filtered_graph(self, filters: dict):
        filtered_graph = KnowledgeGraph()
        for edge_endpoints in self.graph.edges:
            edge = self.retrieve_edge(edge_endpoints[0], edge_endpoints[1])
            if not edge: continue
            is_valid = True
            try:
                for key, val in filters.items():
                    if getattr(edge, key) == val: continue
                    is_valid = False
                    break
            except: pass
            if is_valid:
                node1 = self.retrieve_node(edge_endpoints[0])
                if not filtered_graph.retrieve_node(node1.id):
                    filtered_graph.add_node(node1)
                node2 = self.retrieve_node(edge_endpoints[1])
                if not filtered_graph.retrieve_node(node2.id):
                    filtered_graph.add_node(node2)
                filtered_graph.add_edge(edge)
        return filtered_graph

    def add_node(self, node):
        if not isinstance(node, Node): raise ValueError(f"Argument 2 expected instance of 'Node' got '{type(node)}'")
        if self.retrieve_node(node.id): raise DuplicateNodeError("Failed to create node. Node with the same ID already exists!")
        self.graph.add_node(node.id, attr=node)

    def remove_node(self, node_id):
        self.graph.remove_node(node_id)

    def retrieve_node(self, node_id) -> Node | None:
        node = self.graph.nodes.get(node_id)
        return node and node["attr"] or None

    def add_edge(self, edge):
        if not isinstance(edge, Edge): raise TypeError(f"Argument 2 expected instance of 'Edge' got '{type(edge)}'")
        if not self.retrieve_node(edge.source_node_id) or not self.retrieve_node(edge.target_node_id): 
            msg = f"To create an edge, both nodes must exist. Invalid nodeId: {not self.retrieve_node(edge.source_node_id) and edge.source_node_id or edge.target_node_id}"
            raise NodeNotFoundError(msg)
        if self.retrieve_edge(edge.source_node_id, edge.target_node_id): raise DuplicateEdgeError(f"Edge between '{edge.source_node_id}' and '{edge.target_node_id}' already exists!")
        self.graph.add_edge(edge.source_node_id, edge.target_node_id, attr=edge)

    def remove_edge(self, source_node_id=None, target_node_id=None, edge_id=None):
        if edge_id:
            return
        if source_node_id == None or target_node_id == None: raise ValueError("Must provide either a source AND target node OR an edge id!")
        if self.retrieve_node(source_node_id) == None or self.retrieve_node(target_node_id) == None: raise NodeNotFoundError(f"Failed to find either {source_node_id} or {target_node_id}!")
        if self.retrieve_edge(source_node_id=source_node_id, target_node_id=target_node_id) == None: raise EdgeNotFoundError(f"Failed to find edge connecting {source_node_id} and {target_node_id}")

        self.graph.remove_edge(source_node_id, target_node_id)

    def retrieve_edge(self, source_node_id=None, target_node_id=None, edge_id=None):
        if source_node_id and self.retrieve_node(source_node_id) and target_node_id and self.retrieve_node(target_node_id):
            edge = self.graph.edges.get((source_node_id, target_node_id))
            return edge and edge.get("attr")
        elif edge_id:
            return

    def get_predecessors(self, node_id) -> list[Node]:
        predecessors = []
        if not self.retrieve_node(node_id): raise NodeNotFoundError()
         
        for key in self.graph.predecessors(node_id):
            node = self.retrieve_node(key)
            if node == None: continue
            predecessors.append(node)
        return predecessors

    def get_successors(self, node_id) -> list[Node]:
        successors = []
        if not self.retrieve_node(node_id): raise NodeNotFoundError()
            
        for key in self.graph.successors(node_id):
            node = self.retrieve_node(key)
            if node == None: continue
            successors.append(node)
        return successors

    def get_neighbors(self, node_id) -> set[Node]:
        neighbors = set()
        if not self.retrieve_node(node_id): raise NodeNotFoundError()

        for node in self.get_predecessors(node_id):
            neighbors.add(node)
        for node in self.get_successors(node_id):
            neighbors.add(node)
        return neighbors
    
    def get_incoming_edges(self, node_id) -> list[Edge]:
        edges = []
        for edge in self.graph.in_edges(node_id, True):
            attr = edge[2]
            if attr == None: continue
            edges.append(attr.get("attr"))
        return edges

    def get_outgoing_edges(self, node_id) -> list[Edge]:
        edges = []
        for edge in self.graph.out_edges(node_id, True):
            attr = edge[2]
            if attr == None: continue
            edges.append(attr.get("attr"))
        return edges

    def get_ancestors(self, node_id) -> list[Node]:
        filtered_graph = self.get_filtered_graph({"relationship": RelationshipType.PREREQUISITE})
        ancestors = nx.ancestors(filtered_graph.graph, node_id)

        ancestor_nodes = []
        for ancestor in ancestors:
            node = self.retrieve_node(ancestor)
            if not node: continue
            ancestor_nodes.append(node)

        filtered_graph.graph.clear()
        filtered_graph = None
        return ancestor_nodes

    def get_descendants(self, node_id) -> list[Node]:
        filtered_graph = self.get_filtered_graph({"relationship": RelationshipType.PREREQUISITE})
        descendants = nx.descendants(filtered_graph.graph, node_id)

        descendant_nodes = []
        for descendant in descendants:
            node = self.retrieve_node(descendant)
            if not node: continue
            descendant_nodes.append(node)

        filtered_graph.graph.clear()
        filtered_graph = None
        return descendant_nodes

    def get_learning_order(self) -> list[Node]:
        filtered_graph = self.get_filtered_graph({"relationship": RelationshipType.PREREQUISITE})

        sorted_graph = list(nx.topological_sort(filtered_graph.graph))
        sorted_nodes = []
        for node_id in sorted_graph:
            node = self.retrieve_node(node_id)
            if not node: continue
            sorted_nodes.append(node)

        filtered_graph.graph.clear()
        filtered_graph = None
        return sorted_nodes

    # SERIALIZATION
    def to_dict(self) -> str:
        kg_dict = {"nodes": [], "edges": []}
        for node_id in list(self.graph.nodes):
            node = self.retrieve_node(node_id)
            if not node: continue
            kg_dict["nodes"].append(node.serialize())
        for edge_endpoints in list(self.graph.edges):
            edge = self.retrieve_edge(edge_endpoints[0], edge_endpoints[1])
            if not edge: continue
            kg_dict["edges"].append(edge.serialize())
        return kg_dict

    def deserialize(self, kg_dict):
        data = kg_dict.get("data")
        if not data: return

        for node_attrs in data.get("nodes"):
            node = Node(**dict(node_attrs))
            if not node: continue
            self.add_node(node)
        for edge_attrs in data.get("edges"):
            edge = Edge(**dict(edge_attrs))
            self.add_edge(edge)
    
    def save(self, filepath):
        save_kg = schemas.KnowledgeGraph(**self.to_dict())
        save_obj = schemas.SaveFile(data=save_kg)
        with open("temp_kg.json", "w", encoding="utf-8") as f:
            f.write(save_obj.model_dump_json(indent=2))
        os.replace("temp_kg.json", filepath)

    def load(self, filepath):
        kg_dict = {}
        with open(filepath, "r", encoding="utf-8") as f:
            kg_dict = json.load(f)
        self.deserialize(kg_dict)