from uuid import UUID
from dataclasses import dataclass
from app.application.interfaces import IGitService, ConflictInfo


@dataclass
class ConflictDetectionResult:
    source_branch: str
    target_branch: str
    conflicts: list[ConflictInfo]
    total_conflicts: int


class DetectConflictsUseCase:
    def __init__(self, git_service: IGitService):
        self._git_service = git_service
    
    async def execute(
        self,
        repo_id: UUID,
        source_branch: str,
        target_branch: str
    ) -> ConflictDetectionResult:
        """
        Detect merge conflicts between two branches.
        
        Args:
            repo_id: Repository ID
            source_branch: The branch with changes to merge
            target_branch: The branch to merge into
            
        Returns:
            ConflictDetectionResult with all conflicting files
        """
        conflicts = await self._git_service.detect_conflicts(
            repo_id, source_branch, target_branch
        )
        
        return ConflictDetectionResult(
            source_branch=source_branch,
            target_branch=target_branch,
            conflicts=conflicts,
            total_conflicts=len(conflicts)
        )
