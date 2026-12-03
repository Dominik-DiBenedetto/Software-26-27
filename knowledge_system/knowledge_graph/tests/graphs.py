import networkx as nx

from knowledge_system.knowledge_graph.knowledge_graph import KnowledgeGraph
from knowledge_system.knowledge_graph.node import Node
from knowledge_system.knowledge_graph.edge import Edge
from knowledge_system.knowledge_graph.enums.category import Category
from knowledge_system.knowledge_graph.enums.relationship_type import RelationshipType

def make_node(id, name, definition, category=Category.KINEMATICS,
              equations=["Example eq"], examples=["Example example"], difficulty=1, metadata={}):
    return Node(
        id,
        name,
        definition,
        category,
        equations,
        examples,
        difficulty,
        metadata
    )


def make_edge(source, target, relationship=RelationshipType.PREREQUISITE,
              description="Test relationship", conditions=["example condition"],
              equation="Example equation", metadata={}):
    return Edge(
        source,
        target,
        description,
        relationship,
        conditions,
        equation,
        metadata
    )


# --------------------------------------------------
# GRAPH A: Clean, valid mechanics graph
# --------------------------------------------------

def make_graph_a() -> KnowledgeGraph:
    graph = KnowledgeGraph()

    graph.add_node(make_node(
        "KIN_DISPLACEMENT",
        "Displacement",
        "Change in position.",
        equations=["Final position - Initial position"],
        examples=["A change in an object's position."]
    ))

    graph.add_node(make_node(
        "KIN_VELOCITY",
        "Velocity",
        "Rate of change of displacement.",
        equations=["Displacement / time", "d/dt(f(t))"],
        examples=["An object's displacement per unit time."]
    ))

    graph.add_node(make_node(
        "KIN_ACCELERATION",
        "Acceleration",
        "Rate of change of velocity.",
        equations=[
            "Velocity / time",
            "Displacement / time^2",
            "d/dt(v(t))"
        ],
        examples=["A change in velocity over time."]
    ))

    graph.add_node(make_node(
        "MASS",
        "Mass",
        "A measure of an object's inertia.",
        category=Category.UNDEFINED,
        equations=["Force / acceleration"],
        examples=["An object's resistance to acceleration."],
        metadata={"units": [("kilograms", "kg")]}
    ))

    graph.add_node(make_node(
        "KIN_FORCE",
        "Force",
        "An interaction that can change an object's motion or shape.",
        equations=["Mass * acceleration"],
        examples=["A push or pull acting on an object."]
    ))

    graph.add_edge(make_edge(
        "KIN_DISPLACEMENT",
        "KIN_VELOCITY",
        equation="Displacement / time"
    ))

    graph.add_edge(make_edge(
        "KIN_VELOCITY",
        "KIN_ACCELERATION",
        equation="Velocity / time"
    ))

    graph.add_edge(make_edge(
        "MASS",
        "KIN_FORCE",
        equation="Mass * acceleration"
    ))

    graph.add_edge(make_edge(
        "KIN_ACCELERATION",
        "KIN_FORCE",
        equation="Mass * acceleration"
    ))

    # These relationships are deliberately not prerequisites.
    # They form a cycle in the full graph, but not the prerequisite graph.
    graph.add_edge(make_edge(
        "MASS",
        "KIN_ACCELERATION",
        relationship=RelationshipType.DERIVED_FROM,
        equation="Force / acceleration"
    ))

    graph.add_edge(make_edge(
        "KIN_ACCELERATION",
        "MASS",
        relationship=RelationshipType.DERIVED_FROM,
        equation="Force / mass"
    ))

    return graph


# --------------------------------------------------
# GRAPH B: Multiple disconnected prerequisite groups
# --------------------------------------------------

def make_graph_b():
    graph = KnowledgeGraph()

    graph.add_node(make_node(
        "POSITION",
        "Position",
        "An object's location relative to a reference point."
    ))

    graph.add_node(make_node(
        "DISPLACEMENT",
        "Displacement",
        "Change in position."
    ))

    graph.add_node(make_node(
        "VELOCITY",
        "Velocity",
        "Rate of change of displacement."
    ))

    graph.add_node(make_node(
        "MASS",
        "Mass",
        "A measure of an object's inertia.",
        category=Category.UNDEFINED
    ))

    graph.add_node(make_node(
        "FORCE",
        "Force",
        "An interaction that can change an object's motion."
    ))

    graph.add_edge(make_edge("POSITION", "DISPLACEMENT"))
    graph.add_edge(make_edge("DISPLACEMENT", "VELOCITY"))
    graph.add_edge(make_edge("MASS", "FORCE"))

    return graph


# --------------------------------------------------
# GRAPH C: Prerequisite cycle
# --------------------------------------------------

def make_graph_c():
    graph = KnowledgeGraph()

    for node in [
        make_node("A", "Concept A", "First test concept."),
        make_node("B", "Concept B", "Second test concept."),
        make_node("C", "Concept C", "Third test concept.")
    ]:
        graph.add_node(node)

    graph.add_edge(make_edge("A", "B"))
    graph.add_edge(make_edge("B", "C"))
    graph.add_edge(make_edge("C", "A"))

    return graph


# --------------------------------------------------
# GRAPH D: Isolated node
# --------------------------------------------------

def make_graph_d():
    graph = KnowledgeGraph()

    graph.add_node(make_node("A", "Concept A", "First test concept."))
    graph.add_node(make_node("B", "Concept B", "Second test concept."))
    graph.add_node(make_node("C", "Concept C", "Third test concept."))

    graph.add_edge(make_edge("A", "B"))

    return graph


# --------------------------------------------------
# GRAPH E: Self-referencing edge
# --------------------------------------------------

def make_graph_e():
    graph = KnowledgeGraph()

    graph.add_node(make_node("A", "Concept A", "First test concept."))
    graph.add_node(make_node("B", "Concept B", "Second test concept."))

    graph.add_edge(make_edge("A", "B"))
    graph.add_edge(make_edge("A", "A"))

    return graph


# --------------------------------------------------
# GRAPH F: Malformed structural data
# --------------------------------------------------

def make_graph_f():
    graph = KnowledgeGraph()

    # Valid node
    graph.add_node(make_node("A", "Concept A", "First test concept."))

    # Node missing its required attr field
    graph.graph.add_node("B")

    # Node whose attr is not a Node instance
    graph.graph.add_node("C", attr="Not a Node")

    # Node whose internal ID doesn't match its graph ID
    graph.graph.add_node(
        "D",
        attr=make_node("WRONG_ID", "Concept D", "Fourth test concept.")
    )

    # Edge missing its required attr field
    graph.graph.add_edge("A", "B")

    # Edge whose attr is not an Edge instance
    graph.graph.add_edge("A", "C", attr="Not an Edge")

    # Edge whose internal endpoints don't match its graph endpoints
    graph.graph.add_edge(
        "A",
        "D",
        attr=make_edge("D", "A")
    )

    return graph


# --------------------------------------------------
# GRAPH G: Invalid graph type
# --------------------------------------------------

def make_graph_g():
    graph = KnowledgeGraph()

    # Replace the underlying DiGraph with an undirected graph.
    graph.graph = nx.Graph()

    graph.graph.add_node(
        "A",
        attr=make_node("A", "Concept A", "First test concept.")
    )

    graph.graph.add_node(
        "B",
        attr=make_node("B", "Concept B", "Second test concept.")
    )

    graph.graph.add_edge(
        "A",
        "B",
        attr=make_edge("A", "B")
    )

    return graph
