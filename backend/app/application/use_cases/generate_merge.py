from uuid import UUID
from dataclasses import dataclass
from app.application.interfaces import IAIAnalysisService, IGitService, MergeSuggestion, ConflictAnalysis


@dataclass
class MergeGenerationResult:
    file_path: str
    suggestion: MergeSuggestion
    success: bool
    error: str | None = None


class GenerateMergeUseCase:
    def __init__(
        self, 
        git_service: IGitService,
        ai_service: IAIAnalysisService
    ):
        self._git_service = git_service
        self._ai_service = ai_service
    
    async def execute(
        self,
        repo_id: UUID,
        file_path: str,
        base_content: str | None,
        ours_content: str,
        theirs_content: str,
        prior_analysis: ConflictAnalysis | None = None,
        language: str | None = None
    ) -> MergeGenerationResult:
        """
        Generate a merge suggestion for a conflicted file.
        
        Args:
            repo_id: Repository ID
            file_path: Path to the conflicting file
            base_content: The common ancestor content
            ours_content: Our branch version
            theirs_content: Their branch version
            prior_analysis: Optional prior analysis to build upon
            language: Programming language for context
            
        Returns:
            MergeGenerationResult with the suggested merge
        """
        try:
            suggestion = await self._ai_service.generate_merge_suggestion(
                file_path=file_path,
                base_content=base_content,
                ours_content=ours_content,
                theirs_content=theirs_content,
                ai_analysis=prior_analysis,
                language=language
            )
            
            return MergeGenerationResult(
                file_path=file_path,
                suggestion=suggestion,
                success=True
            )
        except Exception as e:
            return MergeGenerationResult(
                file_path=file_path,
                suggestion=None,
                success=False,
                error=str(e)
            )
    
    async def apply_merge(
        self,
        repo_id: UUID,
        file_path: str,
        resolved_content: str
    ) -> None:
        """Apply the resolved content to the repository."""
        await self._git_service.write_resolved_content(
            repo_id, file_path, resolved_content
        )
