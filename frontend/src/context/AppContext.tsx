import React, { createContext, useContext, useState, useCallback, type ReactNode } from 'react';
import type {
  Repository,
  Branch,
  ConflictInfo,
  ConflictAnalysis,
  MergeSuggestion,
} from '@/types';

interface AppState {
  repository: Repository | null;
  branches: Branch[];
  currentBranch: string;
  targetBranch: string;
  conflicts: ConflictInfo[];
  selectedConflict: ConflictInfo | null;
  conflictAnalysis: ConflictAnalysis | null;
  mergeSuggestion: MergeSuggestion | null;
  isLoading: boolean;
  isAnalyzing: boolean;
  isResolving: boolean;
  error: string | null;
}

interface AppContextType extends AppState {
  setRepository: (repo: Repository | null) => void;
  setBranches: (branches: Branch[]) => void;
  setCurrentBranch: (branch: string) => void;
  setTargetBranch: (branch: string) => void;
  setConflicts: (conflicts: ConflictInfo[]) => void;
  selectConflict: (conflict: ConflictInfo | null) => void;
  setConflictAnalysis: (analysis: ConflictAnalysis | null) => void;
  setMergeSuggestion: (suggestion: MergeSuggestion | null) => void;
  setLoading: (loading: boolean) => void;
  setAnalyzing: (analyzing: boolean) => void;
  setResolving: (resolving: boolean) => void;
  setError: (error: string | null) => void;
  reset: () => void;
}

const initialState: AppState = {
  repository: null,
  branches: [],
  currentBranch: '',
  targetBranch: '',
  conflicts: [],
  selectedConflict: null,
  conflictAnalysis: null,
  mergeSuggestion: null,
  isLoading: false,
  isAnalyzing: false,
  isResolving: false,
  error: null,
};

const AppContext = createContext<AppContextType | null>(null);

export function AppProvider({ children }: { children: ReactNode }) {
  const [state, setState] = useState<AppState>(initialState);

  const setRepository = useCallback((repo: Repository | null) => {
    setState((prev) => ({ ...prev, repository: repo }));
  }, []);

  const setBranches = useCallback((branches: Branch[]) => {
    setState((prev) => ({ ...prev, branches }));
  }, []);

  const setCurrentBranch = useCallback((branch: string) => {
    setState((prev) => ({ ...prev, currentBranch: branch }));
  }, []);

  const setTargetBranch = useCallback((branch: string) => {
    setState((prev) => ({ ...prev, targetBranch: branch }));
  }, []);

  const setConflicts = useCallback((conflicts: ConflictInfo[]) => {
    setState((prev) => ({ ...prev, conflicts }));
  }, []);

  const selectConflict = useCallback((conflict: ConflictInfo | null) => {
    setState((prev) => ({
      ...prev,
      selectedConflict: conflict,
      conflictAnalysis: null,
      mergeSuggestion: null,
    }));
  }, []);

  const setConflictAnalysis = useCallback((analysis: ConflictAnalysis | null) => {
    setState((prev) => ({ ...prev, conflictAnalysis: analysis }));
  }, []);

  const setMergeSuggestion = useCallback((suggestion: MergeSuggestion | null) => {
    setState((prev) => ({ ...prev, mergeSuggestion: suggestion }));
  }, []);

  const setLoading = useCallback((loading: boolean) => {
    setState((prev) => ({ ...prev, isLoading: loading }));
  }, []);

  const setAnalyzing = useCallback((analyzing: boolean) => {
    setState((prev) => ({ ...prev, isAnalyzing: analyzing }));
  }, []);

  const setResolving = useCallback((resolving: boolean) => {
    setState((prev) => ({ ...prev, isResolving: resolving }));
  }, []);

  const setError = useCallback((error: string | null) => {
    setState((prev) => ({ ...prev, error }));
  }, []);

  const reset = useCallback(() => {
    setState(initialState);
  }, []);

  const value: AppContextType = {
    ...state,
    setRepository,
    setBranches,
    setCurrentBranch,
    setTargetBranch,
    setConflicts,
    selectConflict,
    setConflictAnalysis,
    setMergeSuggestion,
    setLoading,
    setAnalyzing,
    setResolving,
    setError,
    reset,
  };

  return <AppContext.Provider value={value}>{children}</AppContext.Provider>;
}

export function useApp() {
  const context = useContext(AppContext);
  if (!context) {
    throw new Error('useApp must be used within an AppProvider');
  }
  return context;
}
