from pydantic import BaseModel, Field

class Node(BaseModel):
    id: str
    name: str
    definition: str
    category: str
    equations: list[str]
    examples: list[str]
    difficulty: int
    metadata: dict

class Edge(BaseModel):
    source_node_id: str
    target_node_id: str
    description: str
    relationship: str
    conditions: list
    equation: str
    metadata: dict

class KnowledgeGraph(BaseModel):
    nodes: list[Node]
    edges: list[Edge]

class SaveFile(BaseModel):
    schema_version: int = Field(default=1, frozen=True)
    data: KnowledgeGraph