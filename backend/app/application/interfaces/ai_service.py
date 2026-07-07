from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional


@dataclass
class ConflictAnalysis:
    explanation: str
    why_conflict: str
    semantic_difference: str
    suggested_resolution: str
    confidence: float  # 0.0 to 1.0


@dataclass
class MergeSuggestion:
    resolved_content: str
    explanation: str
    changes_made: list[str]
    confidence: float


@dataclass
class BranchAnalysis:
    summary: str
    main_changes: list[str]
    potential_conflicts: list[str]
    recommendations: list[str]


class IAIAnalysisService(ABC):
    @abstractmethod
    async def analyze_conflict(
        self,
        file_path: str,
        base_content: Optional[str],
        ours_content: str,
        theirs_content: str,
        language: Optional[str] = None
    ) -> ConflictAnalysis:
        """Analyze a merge conflict and provide insights"""
        pass
    
    @abstractmethod
    async def generate_merge_suggestion(
        self,
        file_path: str,
        base_content: Optional[str],
        ours_content: str,
        theirs_content: str,
        ai_analysis: Optional[ConflictAnalysis] = None,
        language: Optional[str] = None
    ) -> MergeSuggestion:
        """Generate a merge suggestion for a conflicted file"""
        pass
    
    @abstractmethod
    async def analyze_branch(
        self,
        branch_name: str,
        files_changed: list[dict],
        commit_messages: list[str]
    ) -> BranchAnalysis:
        """Analyze a branch to understand its purpose and changes"""
        pass
    
    @abstractmethod
    async def explain_merge_conflict(
        self,
        source_branch: str,
        target_branch: str,
        conflict_files: list[str],
        conflict_details: dict
    ) -> str:
        """Provide a human-readable explanation of why conflicts occurred"""
        pass
