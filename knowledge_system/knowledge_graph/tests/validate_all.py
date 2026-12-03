from knowledge_system.knowledge_graph.graph_validator import GraphValidator
from knowledge_system.knowledge_graph.tests import graphs

def validate_graph(graph, name):
    print(f"----- {name} -----")
    validator = GraphValidator(graph)
    success, errors = validator.validate_all()
    if success:
        if errors is not None:
            for warning in errors["warnings"]:
                print(warning)
        else:
            print(f"'{name}' succeeded with 0 warnings and 0 errors!")
    else:
        for error in errors["errors"]:
            print(error)
        for warning in errors["warnings"]:
            print(warning)
    print(f"----- {name} -----")
    print()

graph_a = graphs.make_graph_a()
validate_graph(graph_a, "Graph A")

graph_b = graphs.make_graph_b()
validate_graph(graph_b, "Graph B")

graph_c = graphs.make_graph_c()
validate_graph(graph_c, "Graph C")

graph_d = graphs.make_graph_d()
validate_graph(graph_d, "Graph D")

graph_e = graphs.make_graph_e()
validate_graph(graph_e, "Graph E")

graph_f = graphs.make_graph_f()
validate_graph(graph_f, "Graph F")

graph_g = graphs.make_graph_g()
validate_graph(graph_g, "Graph G")