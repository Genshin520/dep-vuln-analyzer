from datetime import datetime

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class ScanRecord(db.Model):
    __tablename__ = "scan_records"

    id = db.Column(db.Integer, primary_key=True)
    project_path = db.Column(db.String(512), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)


class Component(db.Model):
    __tablename__ = "components"

    id = db.Column(db.Integer, primary_key=True)
    scan_id = db.Column(db.Integer, db.ForeignKey("scan_records.id"), nullable=False)
    name = db.Column(db.String(255), nullable=False)
    version = db.Column(db.String(128), nullable=True)
    language = db.Column(db.String(32), nullable=False)
    component_type = db.Column(db.String(32), nullable=False)
    node_key = db.Column(db.String(255), nullable=False)


class DependencyEdge(db.Model):
    __tablename__ = "dependency_edges"

    id = db.Column(db.Integer, primary_key=True)
    scan_id = db.Column(db.Integer, db.ForeignKey("scan_records.id"), nullable=False)
    source_key = db.Column(db.String(255), nullable=False)
    target_key = db.Column(db.String(255), nullable=False)
    relation = db.Column(db.String(32), nullable=False, default="depends_on")


class VulnerabilityRecord(db.Model):
    __tablename__ = "vulnerability_records"

    id = db.Column(db.Integer, primary_key=True)
    scan_id = db.Column(db.Integer, db.ForeignKey("scan_records.id"), nullable=False)
    node_key = db.Column(db.String(255), nullable=False)
    cve_id = db.Column(db.String(64), nullable=False)
    severity = db.Column(db.String(32), nullable=False)
    summary = db.Column(db.Text, nullable=False)
    fixed_version = db.Column(db.String(128), nullable=True)
