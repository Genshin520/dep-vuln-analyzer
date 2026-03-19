from .models import Component, DependencyEdge, ScanRecord, VulnerabilityRecord, db


def persist_scan(project_path: str, graph, vulnerabilities: list[dict]) -> int:
    scan = ScanRecord(project_path=project_path)
    db.session.add(scan)
    db.session.flush()

    for _, attrs in graph.nodes(data=True):
        db.session.add(
            Component(
                scan_id=scan.id,
                name=attrs["name"],
                version=attrs.get("version"),
                language=attrs["language"],
                component_type=attrs["component_type"],
                node_key=attrs["key"],
            )
        )

    for source, target, attrs in graph.edges(data=True):
        db.session.add(
            DependencyEdge(
                scan_id=scan.id,
                source_key=source,
                target_key=target,
                relation=attrs.get("relation", "depends_on"),
            )
        )

    for finding in vulnerabilities:
        db.session.add(
            VulnerabilityRecord(
                scan_id=scan.id,
                node_key=finding["node_key"],
                cve_id=finding["cve_id"],
                severity=finding["severity"],
                summary=finding["summary"],
                fixed_version=finding.get("fixed_version"),
            )
        )

    db.session.commit()
    return scan.id
