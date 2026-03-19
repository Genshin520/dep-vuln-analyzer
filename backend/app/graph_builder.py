from pathlib import Path

import networkx as nx

from .parsers import parse_package_json, parse_pom_xml, parse_requirements


class DependencyGraphBuilder:
    def __init__(self, root_path: str):
        self.root_path = Path(root_path).resolve()
        self.graph = nx.DiGraph()

    @staticmethod
    def _service_key(language: str, name: str) -> str:
        return f"service:{language}:{name}"

    @staticmethod
    def _dependency_key(language: str, name: str, version: str) -> str:
        return f"dependency:{language}:{name}:{version}"

    def _add_service(self, language: str, name: str, version: str, path: Path) -> str:
        node_key = self._service_key(language, name)
        self.graph.add_node(
            node_key,
            key=node_key,
            name=name,
            version=version,
            language=language,
            component_type="service",
            file_path=str(path),
        )
        return node_key

    def _add_dependency(self, language: str, name: str, version: str) -> str:
        node_key = self._dependency_key(language, name, version)
        self.graph.add_node(
            node_key,
            key=node_key,
            name=name,
            version=version,
            language=language,
            component_type="dependency",
        )
        return node_key

    def _handle_python_project(self, file_path: Path):
        service_name = file_path.parent.name.lower()
        service_key = self._add_service("python", service_name, "local", file_path)
        for dep in parse_requirements(file_path):
            dep_key = self._add_dependency("python", dep["name"], dep["version"])
            self.graph.add_edge(service_key, dep_key, relation="depends_on", scope=dep["scope"])

    def _handle_javascript_project(self, file_path: Path):
        pkg = parse_package_json(file_path)
        service_key = self._add_service("javascript", pkg["service_name"], pkg["version"], file_path)
        for dep in pkg["dependencies"]:
            dep_key = self._add_dependency("javascript", dep["name"], dep["version"])
            self.graph.add_edge(service_key, dep_key, relation="depends_on", scope=dep["scope"])

    def _handle_java_project(self, file_path: Path):
        pom = parse_pom_xml(file_path)
        service_key = self._add_service("java", pom["service_name"], pom["version"], file_path)
        for dep in pom["dependencies"]:
            dep_key = self._add_dependency("java", dep["name"], dep["version"])
            self.graph.add_edge(service_key, dep_key, relation="depends_on", scope=dep["scope"])

    def build(self) -> nx.DiGraph:
        for file_path in self.root_path.rglob("requirements.txt"):
            self._handle_python_project(file_path)
        for file_path in self.root_path.rglob("package.json"):
            if "node_modules" not in str(file_path):
                self._handle_javascript_project(file_path)
        for file_path in self.root_path.rglob("pom.xml"):
            self._handle_java_project(file_path)
        return self.graph
