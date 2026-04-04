"""
Base Analyzer class for all storage analyzers
"""
from abc import ABC, abstractmethod
from typing import Dict, List
from dataclasses import dataclass, field


@dataclass
class Finding:
    """Represents a single finding from analysis"""
    severity: str  # CRITICAL, HIGH, MEDIUM, LOW, INFO
    category: str  # e.g., "Disk", "LVM", "Filesystem"
    title: str
    description: str
    affected_resources: List[str] = field(default_factory=list)
    recommendation: str = ""
    raw_data: Dict = field(default_factory=dict)

    def to_dict(self) -> Dict:
        return {
            'severity': self.severity,
            'category': self.category,
            'title': self.title,
            'description': self.description,
            'affected_resources': self.affected_resources,
            'recommendation': self.recommendation,
            'raw_data': self.raw_data
        }


class BaseAnalyzer(ABC):
    """Base class for all analyzers"""

    def __init__(self, parser):
        self.parser = parser
        self.findings: List[Finding] = []

    @abstractmethod
    def analyze(self) -> List[Finding]:
        """Perform analysis and return findings"""
        pass

    def add_finding(self, severity: str, category: str, title: str,
                   description: str, affected_resources: List[str] = None,
                   recommendation: str = "", raw_data: Dict = None):
        """Helper method to add a finding"""
        finding = Finding(
            severity=severity,
            category=category,
            title=title,
            description=description,
            affected_resources=affected_resources or [],
            recommendation=recommendation,
            raw_data=raw_data or {}
        )
        self.findings.append(finding)
        return finding
