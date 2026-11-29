from knowledge_graph import KnowledgeGraph

KG = KnowledgeGraph()
KG.load("knowledge_graph.json")

print(KG.graph)