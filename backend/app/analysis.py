import networkx as nx


class PropagationAnalyzer:
    def __init__(self, graph):
        self.graph = graph

    def analyze_from_vulnerable_node(self, vulnerable_key: str, method: str = "bfs") -> dict:
        reversed_graph = self.graph.reverse(copy=True)
        impacted_paths = []
        impacted_services = []
        depths = {}

        if vulnerable_key not in reversed_graph:
            return {"impacted_services": [], "paths": [], "depths": {}}

        if method == "dfs":
            traversal_edges = list(nx.dfs_edges(reversed_graph, vulnerable_key))
            visited = {vulnerable_key}
            for source, target in traversal_edges:
                visited.add(target)
                parent_depth = depths.get(source, 0)
                depths[target] = parent_depth + 1
        else:
            shortest_paths = nx.single_source_shortest_path(reversed_graph, vulnerable_key)
            visited = set(shortest_paths.keys())
            for node_key, path in shortest_paths.items():
                depths[node_key] = len(path) - 1

        for node_key in visited:
            attrs = reversed_graph.nodes[node_key]
            if attrs.get("component_type") == "service":
                path = nx.shortest_path(reversed_graph, vulnerable_key, node_key)
                impacted_paths.append(path)
                impacted_services.append(
                    {
                        "key": attrs["key"],
                        "name": attrs["name"],
                        "language": attrs["language"],
                        "depth": depths.get(node_key, len(path) - 1),
                    }
                )

        impacted_services.sort(key=lambda item: (item["depth"], item["name"]))
        return {
            "impacted_services": impacted_services,
            "paths": impacted_paths,
            "depths": depths,
        }
