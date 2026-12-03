from knowledge_system.knowledge_graph.graph_validator import GraphValidator
from knowledge_system.knowledge_graph.tests import graphs

def has_error_code(errors, code) -> bool:
    for error in errors:
        if error.code == code: return True
    return False

def test_graph_a():
    graph = graphs.make_graph_a()
    validator = GraphValidator(graph)
    success, errors = validator.validate_all()

    assert success
    assert errors is None

def test_graph_b():
    graph = graphs.make_graph_b()
    validator = GraphValidator(graph)
    success, errors = validator.validate_all()

    assert success
    assert errors.get("warnings") is not None
    assert errors.get("errors") is None
    assert len(errors.get("warnings")) == 1
    assert has_error_code(errors.get("warnings"), "DISCONNECTED_PREREQUISITE_GROUPS")

def test_graph_c():
    graph = graphs.make_graph_c()
    validator = GraphValidator(graph)
    success, errors = validator.validate_all()

    assert not success
    assert len(errors.get("warnings")) == 0
    assert len(errors.get("errors")) == 1
    assert has_error_code(errors.get("errors"), "PREREQUISITE_CYCLE")

def test_graph_d():
    graph = graphs.make_graph_d()
    validator = GraphValidator(graph)
    success, errors = validator.validate_all()

    assert success
    assert errors.get("warnings") is not None
    assert errors.get("errors") is None
    assert len(errors.get("warnings")) == 1
    assert has_error_code(errors.get("warnings"), "ISOLATE_NODE")

def test_graph_e():
    graph = graphs.make_graph_e()
    validator = GraphValidator(graph)
    success, errors = validator.validate_all()

    assert not success
    assert len(errors.get("warnings")) == 0
    assert len(errors.get("errors")) == 2
    assert has_error_code(errors.get("errors"), "SELF_LOOP_EDGE")
    assert has_error_code(errors.get("errors"), "PREREQUISITE_CYCLE")

def test_graph_f():
    graph = graphs.make_graph_f()
    validator = GraphValidator(graph)
    success, errors = validator.validate_all()

    assert not success
    assert len(errors.get("warnings")) == 0
    assert len(errors.get("errors")) == 6

    assert has_error_code(errors.get("errors"), "MISSING_ATTR")
    assert has_error_code(errors.get("errors"), "INVALID_ATTR_DATA")
    assert has_error_code(errors.get("errors"), "NODE_ID_MISMATCH")
    assert has_error_code(errors.get("errors"), "EDGE_NODE_MISMATCH")

def test_graph_g():
    graph = graphs.make_graph_g()
    validator = GraphValidator(graph)
    success, errors = validator.validate_all()

    assert not success
    assert len(errors.get("warnings")) == 0
    assert len(errors.get("errors")) == 1
    assert has_error_code(errors.get("errors"), "INVALID_GRAPH_TYPE")