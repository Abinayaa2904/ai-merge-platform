from uuid import UUID
from dataclasses import dataclass
from app.application.interfaces import IAIAnalysisService, ConflictAnalysis


@dataclass
class ConflictAnalysisResult:
    file_path: str
    analysis: ConflictAnalysis


class AnalyzeConflictUseCase:
    def __init__(self, ai_service: IAIAnalysisService):
        self._ai_service = ai_service
    
    async def execute(
        self,
        file_path: str,
        base_content: str | None,
        ours_content: str,
        theirs_content: str,
        language: str | None = None
    ) -> ConflictAnalysisResult:
        """
        Analyze a single merge conflict using AI.
        
        Args:
            file_path: Path to the conflicting file
            base_content: The common ancestor content
            ours_content: Our branch version
            theirs_content: Their branch version
            language: Programming language for context
            
        Returns:
            ConflictAnalysisResult with detailed analysis
        """
        analysis = await self._ai_service.analyze_conflict(
            file_path=file_path,
            base_content=base_content,
            ours_content=ours_content,
            theirs_content=theirs_content,
            language=language
        )
        
        return ConflictAnalysisResult(
            file_path=file_path,
            analysis=analysis
        )
