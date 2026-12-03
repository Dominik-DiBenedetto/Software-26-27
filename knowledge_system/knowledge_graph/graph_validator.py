import networkx as nx
from knowledge_system.knowledge_graph.knowledge_graph import KnowledgeGraph
from knowledge_system.knowledge_graph.edge import Edge
from knowledge_system.knowledge_graph.node import Node
from knowledge_system.knowledge_graph.errors import *
from knowledge_system.knowledge_graph.enums.relationship_type import RelationshipType
from knowledge_system.knowledge_graph.enums.category import Category
import dataclasses

@dataclasses.dataclass
class ValidationIssue:
    severity: str
    code: str
    message: str
    node_id: str | None = None
    source_node_id: str | None = None
    target_node_id: str | None = None
    details: dict | None = None

    def __repr__(self):
        where = "GRAPH"
        if self.node_id is not None:
            where = f'Node({self.node_id})'
        elif self.source_node_id is not None and self.target_node_id is not None:
            where = f'Edge({self.source_node_id}->{self.target_node_id})'
        return f"""[{self.severity}] - {self.code} 
    WHERE: {where}
    WHAT:  {self.message}
    {self.details is not None and 'HOW:   ' + repr(self.details) or 'HOW:   No additional details.'}"""


class GraphValidator:
    def __init__(self, graph: KnowledgeGraph):
        if not isinstance(graph, KnowledgeGraph): raise TypeError("Graph must be of type KnowledgeGraph")
        self.graph: KnowledgeGraph = graph

        self.warnings = []
        self.errors = []
        self.is_valid = False

        self.prereq_graph = None
        self.nodes = []
        self.edges = []
        self.valid_nodes = []
        self.valid_edges = []


    # Private methods
    def _add_issue(self, issue: ValidationIssue):
        match issue.severity:
            case "ERROR":
                self.errors.append(issue)
            case "WARNING":
                self.warnings.append(issue)
            case _:
                raise Exception(f"Unkown issue type for validation issue! Must be ERROR, or WARNING. {issue}")

    def _validate_node(self, node: Node) -> bool:
        valid = True
        if type(node.id) is not str or len(node.id.strip()) == 0:
            self._add_issue(ValidationIssue(
                "ERROR",
                "INVALID_NODE_ID",
                "Node id is either empty or the wrong type!",
                node_id=node.id,
                details={"type": type(node.id)}
            )) 
            valid = False

        if type(node.name) is not str or len(node.name.strip()) == 0:
            self._add_issue(ValidationIssue(
                "ERROR",
                "INVALID_NODE_NAME",
                "Node name is either empty or the wrong type!",
                node_id=node.id,
                details={"name": node.name, "type": type(node.name)}
            ))
            valid = False

        if type(node.definition) is not str or len(node.definition.strip()) == 0:
            self._add_issue(ValidationIssue(
                "ERROR",
                "INVALID_NODE_DEFINITION",
                "Node definition is either empty or the wrong type!",
                node_id=node.id,
                details={"definition": node.definition, "type": type(node.definition)}
            ))
            valid = False
        
        if not isinstance(node.category, Category):
            self._add_issue(ValidationIssue(
                "ERROR",
                "INVALID_NODE_CATEGORY",
                "Node category is either empty or the wrong type!",
                node_id=node.id,
                details={"category": node.category}
            ))
            valid = False
        
        if type(node.equations) is list:
            if len(node.equations) == 0:
                self._add_issue(ValidationIssue(
                    "WARNING",
                    "INVALID_EQUATIONS",
                    "Node's equations list is empty!",
                    node_id=node.id,
                    details={"equations": node.equations}
                ))
            for eq in node.equations:
                if type(eq) is not str:
                    self._add_issue(ValidationIssue(
                        "ERROR",
                        "INVALID_EQUATION",
                        "Node equation must be of type str!",
                        node_id=node.id,
                        details={"equations": node.equations, "equation": f"'{eq}'", "type": type(eq)}
                    ))
                    valid = False
                elif len(eq.strip()) == 0:
                    self._add_issue(ValidationIssue(
                        "WARNING",
                        "INVALID_EQUATION",
                        "Node equation is an empty string!",
                        node_id=node.id,
                        details={"equations": node.equations, "equation": f"'{eq.strip()}'"}
                    ))
        else:
            self._add_issue(ValidationIssue(
                "ERROR",
                "INVALID_EQUATIONS",
                "Node equations should be of type list[str]!",
                node_id=node.id,
                details={"equations": node.equations, "type": type(node.equations)}
            ))
            valid = False

        if type(node.examples) is list:
            if len(node.examples) == 0:
                self._add_issue(ValidationIssue(
                    "WARNING",
                    "INVALID_EXAMPLES",
                    "Node's examples list is empty!",
                    node_id=node.id,
                    details={"examples": node.examples}
                ))
            for ex in node.examples:
                if type(ex) is not str:
                    self._add_issue(ValidationIssue(
                        "ERROR",
                        "INVALID_EXAMPLE",
                        "Node example must be of type str!",
                        node_id=node.id,
                        details={"examples": node.examples, "example": f"'{ex}'", "type": type(ex)}
                    ))
                    valid = False
                elif len(ex.strip()) == 0:
                    self._add_issue(ValidationIssue(
                        "WARNING",
                        "INVALID_EXAMPLE",
                        "Node example is an empty string!",
                        node_id=node.id,
                        details={"examples": node.examples, "example": f"'{ex.strip()}'"}
                    ))
        else:
            self._add_issue(ValidationIssue(
                "ERROR",
                "INVALID_EXAMPLES",
                "Node examples should be of type list[str]!",
                node_id=node.id,
                details={"examples": node.examples}
            ))
            valid = False

        if type(node.difficulty) is not int or node.difficulty < 1 or node.difficulty > 5:
            self._add_issue(ValidationIssue(
                "ERROR",
                "INVALID_DIFFICULTY",
                "Node difficulty must be of type int and between 1-5 (inclusive)!",
                node_id=node.id,
                details={"difficulty": node.difficulty}
            ))
            valid = False

        if type(node.metadata) is not dict:
            self._add_issue(ValidationIssue(
                "ERROR",
                "INVALID_METADATA",
                "Node's metadata must be of type dict!",
                node_id=node.id,
                details={"metadata": node.metadata, "type": type(node.metadata)}
            ))
            valid = False
        return valid

    def _validate_edge(self, edge: Edge) -> bool:
        valid = True
        if type(edge.source_node_id) is not str or len(edge.source_node_id.strip()) == 0 or type(edge.target_node_id) is not str or len(edge.target_node_id.strip()) == 0:
            self._add_issue(ValidationIssue(
                "ERROR",
                "INVALID_EDGE_ENDPOINT",
                "Edge endpoint is either empty or the wrong type!",
                source_node_id=edge.source_node_id,
                target_node_id=edge.target_node_id,
                details={"source_type": type(edge.source_node_id), "target_type": type(edge.target_node_id)}
            ))
            valid = False

        if type(edge.description) is not str or len(edge.description.strip()) == 0:
            self._add_issue(ValidationIssue(
                "ERROR",
                "INVALID_EDGE_DESCRIPTION",
                "Edge description is either empty or the wrong type!",
                source_node_id=edge.source_node_id,
                target_node_id=edge.target_node_id,
                details={"type": type(edge.description), "description": edge.description}
            ))
            valid = False

        if not isinstance(edge.relationship, RelationshipType):
            self._add_issue(ValidationIssue(
                "ERROR",
                "INVALID_EDGE_RELATIONSHIP",
                "Edge relationship must be a valid RelationshipType!",
                source_node_id=edge.source_node_id,
                target_node_id=edge.target_node_id,
                details={"relationship": edge.relationship}
            ))
            valid = False

        if type(edge.conditions) is list:
            if len(edge.conditions) == 0:
                self._add_issue(ValidationIssue(
                    "WARNING",
                    "INVALID_CONDITIONS",
                    "Edge's conditions list is empty!",
                    source_node_id=edge.source_node_id,
                    target_node_id=edge.target_node_id,
                    details={"conditions": edge.conditions}
                ))
            for condition in edge.conditions:
                if type(condition) is not str:
                    self._add_issue(ValidationIssue(
                        "ERROR",
                        "INVALID_CONDITION",
                        "Edge condition must be of type str!",
                        source_node_id=edge.source_node_id,
                        target_node_id=edge.target_node_id,
                        details={"conditions": edge.conditions, "condition": f"'{condition}'", "type": type(condition)}
                    ))
                    valid = False

                elif len(condition.strip()) == 0:
                    self._add_issue(ValidationIssue(
                        "WARNING",
                        "INVALID_CONDITION",
                        "Edge condition is an empty string!",
                        source_node_id=edge.source_node_id,
                        target_node_id=edge.target_node_id,
                        details={"conditions": edge.conditions, "condition": f"'{condition.strip()}'"}
                    ))
        else:
            self._add_issue(ValidationIssue(
                "ERROR",
                "INVALID_CONDITIONS",
                "Edge conditions should be of type list[str]!",
                source_node_id=edge.source_node_id,
                target_node_id=edge.target_node_id,
                details={"conditions": edge.conditions, "type": type(edge.conditions)}
            ))
            valid = False

        if type(edge.equation) is not str:
            self._add_issue(ValidationIssue(
                "ERROR",
                "INVALID_EQUATION",
                "Edge equation must be of type str!",
                source_node_id=edge.source_node_id,
                target_node_id=edge.target_node_id,
                details={"equation": edge.equation, "type": type(edge.equation)}
            ))
            valid = False

        elif len(edge.equation.strip()) == 0:
            self._add_issue(ValidationIssue(
                "WARNING",
                "INVALID_EQUATION",
                "Edge equation is empty!",
                source_node_id=edge.source_node_id,
                target_node_id=edge.target_node_id,
                details={"equation": edge.equation}
            ))

        if type(edge.metadata) is not dict:
            self._add_issue(ValidationIssue(
                "ERROR",
                "INVALID_METADATA",
                "Edge's metadata must be of type dict!",
                source_node_id=edge.source_node_id,
                target_node_id=edge.target_node_id,
                details={"metadata": edge.metadata, "type": type(edge.metadata)}
            ))
            valid = False
        return valid
        
    # Public methods
    def validate_structure(self) -> bool:
        valid_graph_type = True
        if not self.graph.graph.is_directed() or self.graph.graph.is_multigraph():
            self._add_issue(ValidationIssue(
                "ERROR",
                "INVALID_GRAPH_TYPE",
                "Expected directed non-multigraph graph!"
            ))
            valid_graph_type = False
            
        self.nodes = tuple(self.graph.graph.nodes(data=True))
        self.valid_nodes = []
        for node_data in self.nodes:
            node_id = node_data[0]
            node = node_data[1].get("attr")
            if node is None:
                self._add_issue(ValidationIssue(
                    "ERROR",
                    "MISSING_ATTR",
                    "Node is missing 'attr' field!",
                    node_id=node_id
                ))
            elif not isinstance(node, Node):
                self._add_issue(ValidationIssue(
                    "ERROR",
                    "INVALID_ATTR_DATA",
                    "Node is 'attr' field is not a valid instance of 'Node'!",
                    node_id=node_id
                ))
            elif node.id != node_id:
                self._add_issue(ValidationIssue(
                    "ERROR",
                    "NODE_ID_MISMATCH",
                    "Node instance ID does not match graph's node id!",
                    node_id=node_id,
                    details={"attr_node_id": node.id}
                ))
            else:
                self.valid_nodes.append(node_data)

        self.edges = tuple(self.graph.graph.edges(data=True))
        self.valid_edges = []
        for edge_data in self.edges:
            source_node_id, target_node_id, attrs = edge_data
            edge = attrs.get("attr")
            if edge is None:
                self._add_issue(ValidationIssue(
                    "ERROR",
                    "MISSING_ATTR",
                    "Edge is missing 'attr' field!",
                    source_node_id=source_node_id,
                    target_node_id=target_node_id
                ))
            elif not isinstance(edge, Edge):
                self._add_issue(ValidationIssue(
                    "ERROR",
                    "INVALID_ATTR_DATA",
                    "Edge's 'attr' field is not a valid instance of 'Edge'!",
                    source_node_id=source_node_id,
                    target_node_id=target_node_id,
                    details={"attr": edge}
                ))
            elif edge.source_node_id != source_node_id or edge.target_node_id != target_node_id:
                self._add_issue(ValidationIssue(
                    "ERROR",
                    "EDGE_NODE_MISMATCH",
                    "Edge source or target node ID does not match that of the graph!",
                    source_node_id=source_node_id,
                    target_node_id=target_node_id,
                    details={"attr_source_node_id": edge.source_node_id, "attr_target_node_id": edge.target_node_id}
                ))
            else:
                self.valid_edges.append(edge_data)
        return valid_graph_type

    def validate_nodes(self):
        all_nodes_valid = len(self.nodes) == len(self.valid_nodes)
        for node_data in self.valid_nodes:
            node = node_data[1].get("attr")
            if node is None or not isinstance(node,Node): continue

            valid = self._validate_node(node)
            if not valid:
                all_nodes_valid = False
        return all_nodes_valid
    
    def validate_edges(self):
        all_edges_valid = len(self.edges) == len(self.valid_edges)
        for edge_data in self.valid_edges:
            edge = edge_data[2].get("attr")
            if edge is None or not isinstance(edge,Edge): continue

            valid = self._validate_edge(edge)
            if not valid:
                all_edges_valid = False
        return all_edges_valid

    def validate_self_referencing(self):
        self_loops = nx.selfloop_edges(self.graph.graph)
        for edge_data in self_loops:
            self._add_issue(ValidationIssue(
                severity="ERROR",
                code="SELF_LOOP_EDGE",
                message="Found self loop edge!",
                source_node_id=edge_data[0],
                target_node_id=edge_data[1]
            ))
    
    def validate_prerequisites(self):
        self.prereq_graph: nx.DiGraph = self.graph.get_prerequisite_graph()
        if nx.is_directed_acyclic_graph(self.prereq_graph): 
            return
        
        cycle_path = nx.find_cycle(self.prereq_graph)
        self._add_issue(ValidationIssue(
            severity="ERROR",
            code="PREREQUISITE_CYCLE",
            message="Found cyclical reference in prerequisite graph!",
            node_id=cycle_path[0][0],
            details={"cycle": list(cycle_path)}
        ))
    
    def validate_connectivity(self):
        isolates = nx.isolates(self.graph.graph)
        for isolate in isolates:
            self._add_issue(ValidationIssue(
                severity="WARNING",
                code="ISOLATE_NODE",
                message="Found isolated node!",
                node_id=isolate
            ))

        if self.prereq_graph is None:
            self.prereq_graph: nx.DiGraph = self.graph.get_prerequisite_graph()
        weak_connections = list(nx.weakly_connected_components(self.prereq_graph))
        weak_connections = [conn for conn in weak_connections if len(conn) > 1]

        if len(weak_connections) < 2: return
        self._add_issue(ValidationIssue(
            severity="WARNING",
            code="DISCONNECTED_PREREQUISITE_GROUPS",
            message="Found multiple disconnected groups!",
            details={"connections": weak_connections}
        ))

    def validate_all(self) -> tuple[bool, dict | None]:
        self.warnings.clear()
        self.errors.clear()
        self.prereq_graph = None

        valid_graph_type = self.validate_structure()
        all_nodes_valid = self.validate_nodes()
        all_edges_valid = self.validate_edges()
        self.validate_self_referencing()
        if valid_graph_type and all_nodes_valid and all_edges_valid:
            self.validate_prerequisites()
            self.validate_connectivity()

        self.is_valid = len(self.errors) == 0
        if len(self.errors) == 0:
            if len(self.warnings) != 0:
                return True, {"warnings": self.warnings}
            return True, None
            
        return False, {"errors": self.errors, "warnings": self.warnings}