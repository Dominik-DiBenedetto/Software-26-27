from knowledge_system.knowledge_graph.graph_validator import GraphValidator, ValidationIssue
from knowledge_system.knowledge_graph.tests import graphs
from knowledge_system.knowledge_graph.knowledge_graph import KnowledgeGraph
from knowledge_system.knowledge_graph import edge, node
from knowledge_system.knowledge_graph.enums import category, relationship_type



# This test is to test the individual validator functions that comprise the GraphValidator

def get_error_codes(errors: list[ValidationIssue]):
    return sorted([error.code for error in errors])

def get_node_ids(nodes: list[tuple]):
    return sorted([node[1].get("attr").id for node in nodes])

def _test_structure_validation(graph: KnowledgeGraph, expected_return, expected_errors, expected_warnings, valid_nodes=None):
    validator = GraphValidator(graph)
    result = validator.validate_structure()

    assert result == expected_return
    assert get_error_codes(validator.errors) == sorted(expected_errors)
    assert get_error_codes(validator.warnings) == sorted(expected_warnings)

    assert validator.nodes == tuple(graph.graph.nodes(data=True))
    assert validator.edges == tuple(graph.graph.edges(data=True))

    if len(validator.valid_nodes) < len(validator.nodes):
        assert get_node_ids(sorted(validator.valid_nodes)) == valid_nodes


def test_structure_validation():
    _test_structure_validation(graphs.make_graph_a(), True, [],[])
    _test_structure_validation(graphs.make_graph_b(), True, [],[])
    _test_structure_validation(graphs.make_graph_c(), True, [],[])
    _test_structure_validation(graphs.make_graph_d(), True, [],[])
    _test_structure_validation(graphs.make_graph_e(), True, [],[])
    _test_structure_validation(graphs.make_graph_f(), True, ["MISSING_ATTR", "INVALID_ATTR_DATA", "NODE_ID_MISMATCH", "MISSING_ATTR", "INVALID_ATTR_DATA", "EDGE_NODE_MISMATCH"],[], ["A"])
    _test_structure_validation(graphs.make_graph_g(), False, ["INVALID_GRAPH_TYPE"],[])
    _test_structure_validation(KnowledgeGraph(), True, [], [])

def test_node_validation():
    graph = KnowledgeGraph()
    validator = GraphValidator(graph)

    graph.add_node(node.Node("TEST", "Test", "Testing", category.Category.ENERGY, ["test eq"], ["test ex"], 2, {}))
    validator.valid_nodes = list(graph.graph.nodes(data=True)) # force cause this usually gets populated by structure validation first
    validator.validate_nodes()
    assert (validator.warnings) == []
    assert (validator.errors) == []

    validator.warnings = []
    validator.errors = []
    graph.remove_node("TEST")

    graph.add_node(node.Node("", "Test", "Testing", category.Category.ENERGY, ["test eq"], ["test ex"], 2, {}))
    validator.valid_nodes = list(graph.graph.nodes(data=True))
    validator.validate_nodes()
    assert (validator.warnings) == []
    assert get_error_codes(validator.errors) == sorted(["INVALID_NODE_ID"])

    validator.warnings = []
    validator.errors = []
    graph.remove_node("")

    graph.add_node(node.Node("TEST", "", "Testing", category.Category.ENERGY, ["test eq"], ["test ex"], 2, {}))
    validator.valid_nodes = list(graph.graph.nodes(data=True))
    validator.validate_nodes()
    assert (validator.warnings) == []
    assert get_error_codes(validator.errors) == sorted(["INVALID_NODE_NAME"])

    validator.warnings = []
    validator.errors = []
    graph.remove_node("TEST")

    graph.add_node(node.Node("TEST", "Test", "", category.Category.ENERGY, ["test eq"], ["test ex"], 2, {}))
    validator.valid_nodes = list(graph.graph.nodes(data=True))
    validator.validate_nodes()
    assert (validator.warnings) == []
    assert get_error_codes(validator.errors) == sorted(["INVALID_NODE_DEFINITION"])

    validator.warnings = []
    validator.errors = []
    graph.remove_node("TEST")

    graph.add_node(node.Node("TEST", "Test", "Testing", "Energy", ["test eq"], ["test ex"], 2, {}))
    validator.valid_nodes = list(graph.graph.nodes(data=True))
    validator.validate_nodes()
    assert (validator.warnings) == []
    assert get_error_codes(validator.errors) == sorted(["INVALID_NODE_CATEGORY"])

    validator.warnings = []
    validator.errors = []
    graph.remove_node("TEST")

    graph.add_node(node.Node("TEST", "Test", "Testing", category.Category.ENERGY, [], ["test ex"], 2, {}))
    validator.valid_nodes = list(graph.graph.nodes(data=True))
    validator.validate_nodes()
    assert get_error_codes(validator.warnings) == sorted(["INVALID_EQUATIONS"])
    assert get_error_codes(validator.errors) == sorted([])

    validator.warnings = []
    validator.errors = []
    graph.remove_node("TEST")

    graph.add_node(node.Node("TEST", "Test", "Testing", category.Category.ENERGY, [5], ["test ex"], 2, {}))
    validator.valid_nodes = list(graph.graph.nodes(data=True))
    validator.validate_nodes()
    assert get_error_codes(validator.warnings) == sorted([])
    assert get_error_codes(validator.errors) == sorted(["INVALID_EQUATION"])

    validator.warnings = []
    validator.errors = []
    graph.remove_node("TEST")

    graph.add_node(node.Node("TEST", "Test", "Testing", category.Category.ENERGY, [""], ["test ex"], 2, {}))
    validator.valid_nodes = list(graph.graph.nodes(data=True))
    validator.validate_nodes()
    assert get_error_codes(validator.warnings) == sorted(["INVALID_EQUATION"])
    assert get_error_codes(validator.errors) == sorted([])

    validator.warnings = []
    validator.errors = []
    graph.remove_node("TEST")

    graph.add_node(node.Node("TEST", "Test", "Testing", category.Category.ENERGY, 10, ["test ex"], 2, {}))
    validator.valid_nodes = list(graph.graph.nodes(data=True))
    validator.validate_nodes()
    assert get_error_codes(validator.warnings) == sorted([])
    assert get_error_codes(validator.errors) == sorted(["INVALID_EQUATIONS"])

    validator.warnings = []
    validator.errors = []
    graph.remove_node("TEST")

    graph.add_node(node.Node("TEST", "Test", "Testing", category.Category.ENERGY, ["test eq"], [], 2, {}))
    validator.valid_nodes = list(graph.graph.nodes(data=True))
    validator.validate_nodes()
    assert get_error_codes(validator.warnings) == sorted(["INVALID_EXAMPLES"])
    assert get_error_codes(validator.errors) == sorted([])

    validator.warnings = []
    validator.errors = []
    graph.remove_node("TEST")

    graph.add_node(node.Node("TEST", "Test", "Testing", category.Category.ENERGY, ["test eq"], [5], 2, {}))
    validator.valid_nodes = list(graph.graph.nodes(data=True))
    validator.validate_nodes()
    assert get_error_codes(validator.warnings) == sorted([])
    assert get_error_codes(validator.errors) == sorted(["INVALID_EXAMPLE"])

    validator.warnings = []
    validator.errors = []
    graph.remove_node("TEST")

    graph.add_node(node.Node("TEST", "Test", "Testing", category.Category.ENERGY, ["test eq"], [""], 2, {}))
    validator.valid_nodes = list(graph.graph.nodes(data=True))
    validator.validate_nodes()
    assert get_error_codes(validator.warnings) == sorted(["INVALID_EXAMPLE"])
    assert get_error_codes(validator.errors) == sorted([])

    validator.warnings = []
    validator.errors = []
    graph.remove_node("TEST")

    graph.add_node(node.Node("TEST", "Test", "Testing", category.Category.ENERGY, ["test eq"], 10, 2, {}))
    validator.valid_nodes = list(graph.graph.nodes(data=True))
    validator.validate_nodes()
    assert get_error_codes(validator.warnings) == sorted([])
    assert get_error_codes(validator.errors) == sorted(["INVALID_EXAMPLES"])

    validator.warnings = []
    validator.errors = []
    graph.remove_node("TEST")

    graph.add_node(node.Node("TEST", "Test", "Testing", category.Category.ENERGY, ["test eq"], ["test ex"], 0, {}))
    validator.valid_nodes = list(graph.graph.nodes(data=True))
    validator.validate_nodes()
    assert get_error_codes(validator.warnings) == sorted([])
    assert get_error_codes(validator.errors) == sorted(["INVALID_DIFFICULTY"])

    validator.warnings = []
    validator.errors = []
    graph.remove_node("TEST")

    graph.add_node(node.Node("TEST", "Test", "Testing", category.Category.ENERGY, ["test eq"], ["test ex"], "2", {}))
    validator.valid_nodes = list(graph.graph.nodes(data=True))
    validator.validate_nodes()
    assert get_error_codes(validator.warnings) == sorted([])
    assert get_error_codes(validator.errors) == sorted(["INVALID_DIFFICULTY"])

    validator.warnings = []
    validator.errors = []
    graph.remove_node("TEST")

    graph.add_node(node.Node("TEST", "Test", "Testing", category.Category.ENERGY, ["test eq"], ["test ex"], 2, []))
    validator.valid_nodes = list(graph.graph.nodes(data=True))
    validator.validate_nodes()
    assert get_error_codes(validator.warnings) == sorted([])
    assert get_error_codes(validator.errors) == sorted(["INVALID_METADATA"])