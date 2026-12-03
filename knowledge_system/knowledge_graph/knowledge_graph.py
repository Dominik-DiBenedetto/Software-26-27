"""
Add nodes.
Add edges.
Remove nodes.
Remove edges.
Retrieve nodes by ID.
Retrieve edges by ID.
"""
import networkx as nx
import json
import tempfile, os, pathlib
from knowledge_system.knowledge_graph.edge import Edge
from knowledge_system.knowledge_graph.node import Node
from knowledge_system.knowledge_graph.errors import *
from knowledge_system.knowledge_graph.enums.relationship_type import RelationshipType
from knowledge_system.knowledge_graph.enums.category import Category
import knowledge_system.knowledge_graph.schemas as schemas

def atomic_write(filepath, data):
    path = pathlib.Path(filepath)
    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=path.parent, prefix=f'.{path.name}.', suffix='.tmp', delete=False) as f:
            tmp_path = pathlib.Path(f.name)
            f.write(data)

            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, path)
    except:
        if tmp_path is not None and tmp_path.exists():
            tmp_path.unlink(missing_ok=True)
        raise

class KnowledgeGraph:
    def __init__(self):
        self.graph = nx.DiGraph()

    def get_prerequisite_graph(self) -> nx.DiGraph:
        return nx.subgraph_view(self.graph, filter_edge=lambda u,v: self.graph.edges[u,v].get("attr").relationship == RelationshipType.PREREQUISITE)

    def add_node(self, node) -> None:
        if not isinstance(node, Node): raise ValueError(f"Argument 2 expected instance of 'Node' got '{type(node)}'")
        if self.graph.has_node(node.id): raise DuplicateNodeError(f"Failed to create node. Node with ID {node.id} already exists!")

        self.graph.add_node(node.id, attr=node)

    def remove_node(self, node_id) -> None:
        if not node_id in self.graph.nodes: raise NodeNotFoundError
        self.graph.remove_node(node_id)

    def retrieve_node(self, node_id) -> Node:
        node = self.graph.nodes.get(node_id)

        if node is None: raise NodeNotFoundError(f"Couldn't find {node_id}!")
        node = node.get("attr")

        if node is None: raise NodeNotFoundError(f"Node {node_id} is missing 'attr' field!")

        return node

    def add_edge(self, edge) -> None:
        if not isinstance(edge, Edge): raise TypeError(f"Argument 2 expected instance of 'Edge' got '{type(edge)}'")
        self.retrieve_node(edge.source_node_id)
        self.retrieve_node(edge.target_node_id)

        if self.graph.has_edge(edge.source_node_id, edge.target_node_id): raise DuplicateEdgeError(f"Edge between '{edge.source_node_id}' and '{edge.target_node_id}' already exists!")
        self.graph.add_edge(edge.source_node_id, edge.target_node_id, attr=edge)

    def remove_edge(self, source_node_id=None, target_node_id=None, edge_id=None) -> None:
        if edge_id is not None:
            raise NotImplementedError("No support for MultiDiGraph yet, thus cannot accept edge id lookup!")
        
        if source_node_id == None or target_node_id == None: raise ValueError("Must provide either a source AND target node OR an edge id!")
        self.retrieve_node(source_node_id)
        self.retrieve_node(target_node_id)
        self.retrieve_edge(source_node_id=source_node_id, target_node_id=target_node_id)

        self.graph.remove_edge(source_node_id, target_node_id)

    def retrieve_edge(self, source_node_id=None, target_node_id=None, edge_id=None) -> Edge:
        if edge_id is not None:
            raise NotImplementedError("No support for MultiDiGraph yet, thus cannot accept edge id lookup!")

        if source_node_id is None or target_node_id is None: raise ValueError("If no edge ID is provided, valid source and target node IDs must be provided!")
        self.retrieve_node(source_node_id)
        self.retrieve_node(target_node_id)

        edge = self.graph.get_edge_data(source_node_id, target_node_id)
        if edge is None: raise EdgeNotFoundError(f"EDGE between {source_node_id} and {target_node_id} is missing!")

        edge = edge.get("attr")
        if edge is None: raise EdgeNotFoundError(f"EDGE between {source_node_id} and {target_node_id} is missing 'attr' field!")

        return edge

    def get_predecessors(self, node_id) -> list[Node]:
        if not node_id in self.graph.nodes: raise NodeNotFoundError()
        predecessors = []
         
        for key in self.graph.predecessors(node_id):
            node = self.retrieve_node(key)
            predecessors.append(node)
        return predecessors

    def get_successors(self, node_id) -> list[Node]:
        if not node_id in self.graph.nodes: raise NodeNotFoundError()
        successors = []
            
        for key in self.graph.successors(node_id):
            node = self.retrieve_node(key)
            successors.append(node)
        return successors

    def get_neighbors(self, node_id) -> list[Node]:
        if not node_id in self.graph.nodes: raise NodeNotFoundError()
        neighbors = []
        seen_ids = []

        for node in self.get_predecessors(node_id):
            if node.id in seen_ids: continue
            seen_ids.append(node.id)
            neighbors.append(node)
        for node in self.get_successors(node_id):
            if node.id in seen_ids: continue
            seen_ids.append(node.id)
            neighbors.append(node)
        return neighbors
    
    def get_incoming_edges(self, node_id) -> list[Edge]:
        if not node_id in self.graph.nodes: raise NodeNotFoundError()

        edges = []
        for edge_data in self.graph.in_edges(node_id, True):
            edge = edge_data[2]
            if edge == None: raise EdgeNotFoundError()

            attr = edge.get("attr")
            if attr == None: raise EdgeNotFoundError("Edge missing 'attr' field!")

            edges.append(attr)
        return edges

    def get_outgoing_edges(self, node_id) -> list[Edge]:
        if not node_id in self.graph.nodes: raise NodeNotFoundError()

        edges = []
        for edge_data in self.graph.out_edges(node_id, True):
            edge = edge_data[2]
            if edge == None: raise EdgeNotFoundError()

            attr = edge.get("attr")
            if attr == None: raise EdgeNotFoundError("Edge missing 'attr' field!")

            edges.append(attr)
        return edges

    def get_ancestors(self, node_id) -> list[Node]:
        if not node_id in self.graph.nodes: raise NodeNotFoundError()

        filtered_graph = self.get_prerequisite_graph()
        ancestors = nx.ancestors(filtered_graph, node_id)

        ancestor_nodes = []
        for ancestor in ancestors:
            node = self.retrieve_node(ancestor)
            ancestor_nodes.append(node)

        return ancestor_nodes

    def get_descendants(self, node_id) -> list[Node]:
        if not node_id in self.graph.nodes: raise NodeNotFoundError()

        filtered_graph = self.get_prerequisite_graph()
        descendants = nx.descendants(filtered_graph, node_id)

        descendant_nodes = []
        for descendant in descendants:
            node = self.retrieve_node(descendant)
            descendant_nodes.append(node)
        return descendant_nodes

    def get_learning_order(self) -> list[Node]:
        filtered_graph = self.get_prerequisite_graph()

        try:
            sorted_graph = list(nx.topological_sort(filtered_graph))
        except nx.NetworkXUnfeasible as e:
            raise CyclicalReferenceError(e)
        
        sorted_nodes = []
        for node_id in sorted_graph:
            node = self.retrieve_node(node_id)
            sorted_nodes.append(node)

        return sorted_nodes

    # SERIALIZATION
    def to_dict(self) -> dict:
        kg_dict = {"nodes": [], "edges": []}
        for node_id in list(self.graph.nodes):
            node = self.retrieve_node(node_id)
            kg_dict["nodes"].append(node.serialize())
        for edge_endpoints in list(self.graph.edges):
            edge = self.retrieve_edge(edge_endpoints[0], edge_endpoints[1])
            kg_dict["edges"].append(edge.serialize())
        return kg_dict

    def deserialize(self, kg_dict: schemas.SaveFile) -> None:
        data = kg_dict.data.model_dump()
        if not data: return

        temp_graph = KnowledgeGraph()
        for node_attrs in data.get("nodes"):
            node_attrs["category"] = Category[node_attrs["category"]]
            node = Node(**dict(node_attrs))
            if not node: continue
            temp_graph.add_node(node)
        for edge_attrs in data.get("edges"):
            edge_attrs["relationship"] = RelationshipType[edge_attrs["relationship"]]
            edge = Edge(**dict(edge_attrs))
            temp_graph.add_edge(edge)

        self.graph = temp_graph.graph
    
    def save(self, filepath) -> None:
        save_kg = schemas.KnowledgeGraph(**self.to_dict())
        save_obj = schemas.SaveFile(data=save_kg)
        atomic_write(filepath, save_obj.model_dump_json(indent=2))

    def load(self, filepath) -> None:
        kg_dict = {}
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read().strip()
            kg_dict = json.loads(content) if content else {}
        save_file = schemas.SaveFile.model_validate(kg_dict)
        self.deserialize(save_file)