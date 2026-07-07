export interface ConflictInfo {
  file_path: string;
  base_content: string | null;
  ours_content: string;
  theirs_content: string;
}

export interface ConflictDetectionRequest {
  source_branch: string;
  target_branch: string;
}

export interface ConflictDetectionResponse {
  source_branch: string;
  target_branch: string;
  conflicts: ConflictInfo[];
  total_conflicts: number;
}

export interface ConflictAnalysis {
  file_path: string;
  explanation: string;
  why_conflict: string;
  semantic_difference: string;
  suggested_resolution: string;
  confidence: number;
}

export interface MergeSuggestion {
  file_path: string;
  resolved_content: string;
  explanation: string;
  changes_made: string[];
  confidence: number;
}

export interface Conflict {
  id: string;
  repository_id: string;
  file_path: string;
  source_branch: string;
  target_branch: string;
  base_content: string | null;
  ours_content: string | null;
  theirs_content: string | null;
  ai_analysis: string | null;
  ai_merge_suggestion: string | null;
  conflict_reason: string | null;
  resolved_content: string | null;
  is_resolved: boolean;
  created_at: string;
  updated_at: string;
}

export interface ConflictUpdate {
  resolved_content: string;
}
