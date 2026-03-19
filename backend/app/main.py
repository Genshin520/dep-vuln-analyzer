from pathlib import Path

from flask import Flask, jsonify, render_template, request

from .analysis import PropagationAnalyzer
from .config import Config
from .graph_builder import DependencyGraphBuilder
from .models import db
from .repositories import persist_scan
from .vulnerability_matcher import VulnerabilityMatcher


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "backend" / "data"


def serialize_graph(graph):
    return {
        "nodes": list(graph.nodes(data=True)),
        "edges": [
            {"source": source, "target": target, **attrs}
            for source, target, attrs in graph.edges(data=True)
        ],
    }


def create_app():
    app = Flask(
        __name__,
        template_folder=str(Path(__file__).resolve().parent / "templates"),
        static_folder=str(Path(__file__).resolve().parent / "static"),
    )
    app.config.from_object(Config)
    db.init_app(app)

    with app.app_context():
        db.create_all()

    @app.get("/")
    def index():
        return render_template("index.html", default_path=str(PROJECT_ROOT / "sample_project"))

    @app.post("/api/analyze")
    def analyze():
        payload = request.get_json(silent=True) or {}
        project_path = payload.get("project_path")
        method = (payload.get("method") or "bfs").lower()

        if not project_path:
            return jsonify({"error": "project_path 不能为空"}), 400

        path_obj = Path(project_path)
        if not path_obj.exists():
            return jsonify({"error": f"项目路径不存在: {project_path}"}), 400

        graph = DependencyGraphBuilder(project_path).build()
        matcher = VulnerabilityMatcher(str(DATA_DIR / "vulnerability_db.json"))
        findings = matcher.match(graph)
        analyzer = PropagationAnalyzer(graph)

        propagation = {}
        for finding in findings:
            propagation[finding["node_key"]] = analyzer.analyze_from_vulnerable_node(
                finding["node_key"], method=method
            )

        scan_id = persist_scan(project_path, graph, findings)
        return jsonify(
            {
                "scan_id": scan_id,
                "graph": serialize_graph(graph),
                "vulnerabilities": findings,
                "propagation": propagation,
                "summary": {
                    "service_count": sum(
                        1 for _, attrs in graph.nodes(data=True) if attrs["component_type"] == "service"
                    ),
                    "dependency_count": sum(
                        1 for _, attrs in graph.nodes(data=True) if attrs["component_type"] == "dependency"
                    ),
                    "vulnerability_count": len(findings),
                },
            }
        )

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
