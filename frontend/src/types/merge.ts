export interface CommitMergeRequest {
  source_branch: string;
  target_branch: string;
  author_name: string;
  author_email: string;
  push: boolean;
}

export interface CommitMergeResponse {
  success: boolean;
  commit_sha: string | null;
  error: string | null;
}

export interface MergeProgress {
  total_conflicts: number;
  resolved_conflicts: number;
  current_file: string | null;
  status: 'analyzing' | 'generating' | 'completed' | 'failed';
  message: string | null;
}
