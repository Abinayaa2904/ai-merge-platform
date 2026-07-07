import axios from 'axios';
import type {
  Repository,
  RepositoryCreate,
  BranchList,
  ConflictDetectionRequest,
  ConflictDetectionResponse,
  ConflictAnalysis,
  MergeSuggestion,
  ConflictUpdate,
  CommitMergeRequest,
  CommitMergeResponse,
} from '@/types';

const api = axios.create({
  baseURL: '/api/v1',
  headers: {
    'Content-Type': 'application/json',
  },
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    console.error('API Error:', error.response?.data || error.message);
    return Promise.reject(error);
  }
);

export const repositoryApi = {
  create: async (payload: RepositoryCreate): Promise<Repository> => {
    const response = await api.post<Repository>('/repositories', payload);
    return response.data;
  },

  get: async (repoId: string): Promise<Repository> => {
    const response = await api.get<Repository>(`/repositories/${repoId}`);
    return response.data;
  },

  delete: async (repoId: string): Promise<void> => {
    await api.delete(`/repositories/${repoId}`);
  },

  listBranches: async (repoId: string): Promise<BranchList> => {
    const response = await api.get<BranchList>(`/repositories/${repoId}/branches`);
    return response.data;
  },

  checkout: async (repoId: string, branchName: string): Promise<void> => {
    await api.post(`/repositories/${repoId}/checkout`, null, {
      params: { branch_name: branchName },
    });
  },
};

export const conflictApi = {
  detect: async (
    repoId: string,
    payload: ConflictDetectionRequest
  ): Promise<ConflictDetectionResponse> => {
    const response = await api.post<ConflictDetectionResponse>(
      `/repositories/${repoId}/conflicts/detect`,
      payload
    );
    return response.data;
  },

  analyze: async (
    repoId: string,
    filePath: string,
    baseContent: string | null,
    oursContent: string,
    theirsContent: string,
    language?: string
  ): Promise<ConflictAnalysis> => {
    const response = await api.post<ConflictAnalysis>(
      `/repositories/${repoId}/conflicts/analyze/${encodeURIComponent(filePath)}`,
      null,
      {
        params: {
          base_content: baseContent,
          ours_content: oursContent,
          theirs_content: theirsContent,
          language,
        },
      }
    );
    return response.data;
  },

  resolve: async (
    repoId: string,
    filePath: string,
    baseContent: string | null,
    oursContent: string,
    theirsContent: string,
    language?: string
  ): Promise<MergeSuggestion> => {
    const response = await api.post<MergeSuggestion>(
      `/repositories/${repoId}/conflicts/resolve/${encodeURIComponent(filePath)}`,
      null,
      {
        params: {
          base_content: baseContent,
          ours_content: oursContent,
          theirs_content: theirsContent,
          language,
        },
      }
    );
    return response.data;
  },

  apply: async (
    repoId: string,
    filePath: string,
    payload: ConflictUpdate
  ): Promise<void> => {
    await api.post(
      `/repositories/${repoId}/conflicts/apply/${encodeURIComponent(filePath)}`,
      payload
    );
  },

  getDiff: async (
    repoId: string,
    filePath: string,
    sourceBranch: string,
    targetBranch: string
  ) => {
    const response = await api.get(
      `/repositories/${repoId}/conflicts/diff/${encodeURIComponent(filePath)}`,
      {
        params: {
          source_branch: sourceBranch,
          target_branch: targetBranch,
        },
      }
    );
    return response.data;
  },
};

export const mergeApi = {
  commit: async (
    repoId: string,
    payload: CommitMergeRequest
  ): Promise<CommitMergeResponse> => {
    const response = await api.post<CommitMergeResponse>(
      `/repositories/${repoId}/merges/commit`,
      payload
    );
    return response.data;
  },

  abort: async (repoId: string): Promise<void> => {
    await api.post(`/repositories/${repoId}/merges/abort`);
  },
};

export default api;
