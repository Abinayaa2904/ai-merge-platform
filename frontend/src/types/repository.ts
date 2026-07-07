export interface Repository {
  id: string;
  name: string;
  path: string;
  remote_url: string | null;
  created_at: string;
  updated_at: string;
  last_branch: string | null;
  last_target_branch: string | null;
}

export interface Branch {
  name: string;
  is_head: boolean;
  last_commit_sha: string | null;
  last_commit_message: string | null;
  author: string | null;
}

export interface BranchList {
  branches: Branch[];
  current_branch: string;
}

export interface RepositoryCreate {
  remote_url: string;
}
