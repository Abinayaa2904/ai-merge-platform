import json
import os
from openai import AsyncOpenAI
from app.application.interfaces import (
    IAIAnalysisService,
    ConflictAnalysis,
    MergeSuggestion,
    BranchAnalysis,
)
from app.core.config import get_settings
from app.core.exceptions import AIAnalysisException

settings = get_settings()


class AIAnalysisService(IAIAnalysisService):
    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.openai_api_key)
        self.model = settings.openai_model
        self.temperature = settings.openai_temperature
    
    async def analyze_conflict(
        self,
        file_path: str,
        base_content: str | None,
        ours_content: str,
        theirs_content: str,
        language: str | None = None
    ) -> ConflictAnalysis:
        """Analyze a merge conflict using OpenAI."""
        
        prompt = self._build_conflict_analysis_prompt(
            file_path, base_content, ours_content, theirs_content, language
        )
        
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert software engineer specializing in merge conflict resolution. Analyze the provided merge conflict and provide detailed insights."
                    },
                    {"role": "user", "content": prompt}
                ],
                temperature=self.temperature,
                response_format={"type": "json_object"}
            )
            
            result = json.loads(response.choices[0].message.content)
            
            return ConflictAnalysis(
                explanation=result.get("explanation", ""),
                why_conflict=result.get("why_conflict", ""),
                semantic_difference=result.get("semantic_difference", ""),
                suggested_resolution=result.get("suggested_resolution", ""),
                confidence=result.get("confidence", 0.5)
            )
        except json.JSONDecodeError as e:
            raise AIAnalysisException(f"Failed to parse AI response: {e}")
        except Exception as e:
            raise AIAnalysisException(f"AI analysis failed: {e}")
    
    def _build_conflict_analysis_prompt(
        self,
        file_path: str,
        base_content: str | None,
        ours_content: str,
        theirs_content: str,
        language: str | None
    ) -> str:
        """Build a prompt for conflict analysis."""
        
        language_hint = f"This is a {language} file." if language else ""
        
        prompt = f"""Analyze the following merge conflict in file: {file_path}
{language_hint}

BASE CONTENT (common ancestor - what the file looked like before both changes):
```
{base_content or "(file did not exist in base)"}
```

OUR VERSION (current branch):
```
{ours_content}
```

THEIR VERSION (incoming branch):
```
{theirs_content}
```

Please analyze this conflict and return a JSON object with the following structure:
{{
    "explanation": "A clear explanation of what each version changes and why",
    "why_conflict": "Why these changes conflict with each other semantically",
    "semantic_difference": "The key semantic difference between the two versions",
    "suggested_resolution": "How to resolve this conflict while preserving both intentions",
    "confidence": 0.0-1.0 confidence score for this analysis
}}

Be specific and technical. Focus on code semantics, not just textual differences."""
        
        return prompt
    
    async def generate_merge_suggestion(
        self,
        file_path: str,
        base_content: str | None,
        ours_content: str,
        theirs_content: str,
        ai_analysis: ConflictAnalysis | None = None,
        language: str | None = None
    ) -> MergeSuggestion:
        """Generate a merge suggestion using OpenAI."""
        
        prompt = self._build_merge_suggestion_prompt(
            file_path, base_content, ours_content, theirs_content, ai_analysis, language
        )
        
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": """You are an expert software engineer. Your task is to merge conflicting code changes intelligently.
Always provide syntactically correct, working code that preserves the intent of BOTH changes.
When in doubt, prefer the more defensive or safer approach."""
                    },
                    {"role": "user", "content": prompt}
                ],
                temperature=self.temperature
            )
            
            result_text = response.choices[0].message.content
            
            # Try to parse as JSON first, if not just return the content
            try:
                result = json.loads(result_text)
                return MergeSuggestion(
                    resolved_content=result.get("resolved_content", result_text),
                    explanation=result.get("explanation", ""),
                    changes_made=result.get("changes_made", []),
                    confidence=result.get("confidence", 0.5)
                )
            except json.JSONDecodeError:
                return MergeSuggestion(
                    resolved_content=result_text,
                    explanation="Generated by AI based on conflict analysis",
                    changes_made=[],
                    confidence=0.5
                )
        except Exception as e:
            raise AIAnalysisException(f"Failed to generate merge suggestion: {e}")
    
    def _build_merge_suggestion_prompt(
        self,
        file_path: str,
        base_content: str | None,
        ours_content: str,
        theirs_content: str,
        ai_analysis: ConflictAnalysis | None,
        language: str | None
    ) -> str:
        """Build a prompt for merge suggestion generation."""
        
        language_hint = f"This is a {language} file." if language else ""
        analysis_hint = f"\n\nPrevious analysis suggests: {ai_analysis.suggested_resolution}" if ai_analysis else ""
        
        prompt = f"""Generate a merged version of the following conflicting file: {file_path}
{language_hint}{analysis_hint}

BASE CONTENT:
```
{base_content or "(file did not exist in base)"}
```

OUR VERSION:
```
{ours_content}
```

THEIR VERSION:
```
{theirs_content}
```

Please generate the resolved content. If you can fully merge these changes, provide the complete merged file.
If there are semantic conflicts that cannot be automatically resolved, make your best effort and explain what you did.

Return your response as a JSON object with this structure:
{{
    "resolved_content": "The complete merged file content",
    "explanation": "Explanation of how you resolved the conflicts",
    "changes_made": ["List of specific changes made"],
    "confidence": 0.0-1.0 confidence score
}}

If you cannot provide a complete solution, set confidence to a lower value and explain what requires manual intervention."""
        
        return prompt
    
    async def analyze_branch(
        self,
        branch_name: str,
        files_changed: list[dict],
        commit_messages: list[str]
    ) -> BranchAnalysis:
        """Analyze a branch to understand its purpose and changes."""
        
        prompt = f"""Analyze the following branch: {branch_name}

Changed files:
{json.dumps(files_changed, indent=2)}

Commit messages:
{chr(10).join(f"- {msg}" for msg in commit_messages)}

Please provide:
1. A summary of what this branch does
2. The main changes it introduces
3. Potential areas of conflict with other branches
4. Recommendations for merging

Return as JSON:
{{
    "summary": "Brief description of the branch",
    "main_changes": ["List of key changes"],
    "potential_conflicts": ["Areas likely to conflict"],
    "recommendations": ["Suggestions for merge strategy"]
}}"""
        
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a code analysis expert."},
                    {"role": "user", "content": prompt}
                ],
                temperature=self.temperature,
                response_format={"type": "json_object"}
            )
            
            result = json.loads(response.choices[0].message.content)
            
            return BranchAnalysis(
                summary=result.get("summary", ""),
                main_changes=result.get("main_changes", []),
                potential_conflicts=result.get("potential_conflicts", []),
                recommendations=result.get("recommendations", [])
            )
        except Exception as e:
            raise AIAnalysisException(f"Branch analysis failed: {e}")
    
    async def explain_merge_conflict(
        self,
        source_branch: str,
        target_branch: str,
        conflict_files: list[str],
        conflict_details: dict
    ) -> str:
        """Provide a human-readable explanation of why conflicts occurred."""
        
        prompt = f"""Explain why merge conflicts occurred between branches:
- Source branch: {source_branch}
- Target branch: {target_branch}

Conflicting files:
{chr(10).join(f"- {f}" for f in conflict_files)}

Conflict details:
{json.dumps(conflict_details, indent=2)}

Please provide a clear explanation of:
1. Why these conflicts occurred
2. What each branch was trying to do
3. The nature of the conflicts

Be specific and technical, referencing the actual code changes."""
        
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a knowledgeable software engineer explaining technical concepts."},
                    {"role": "user", "content": prompt}
                ],
                temperature=self.temperature
            )
            
            return response.choices[0].message.content
        except Exception as e:
            raise AIAnalysisException(f"Failed to explain conflicts: {e}")
