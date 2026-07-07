import React from 'react';
import { useApp } from '@/context/AppContext';
import { RepositoryUpload, BranchSelector } from '@/components/repository';
import { ConflictFileList, ConflictViewer } from '@/components/conflict';
import { MergeEditor } from '@/components/merge';
import { LoadingOverlay } from '@/components/common';
import { FileCode, GitBranch, GitMerge, ArrowRight } from 'lucide-react';

export function Dashboard() {
  const {
    repository,
    conflicts,
    selectedConflict,
    mergeSuggestion,
    isLoading,
    isAnalyzing,
    isResolving,
  } = useApp();

  const showLoading = isLoading || isAnalyzing || isResolving;
  const loadingMessage = isAnalyzing
    ? 'Analyzing conflict...'
    : isResolving
    ? 'Generating merge suggestion...'
    : isLoading
    ? 'Loading...'
    : undefined;

  return (
    <div className="min-h-screen bg-gray-50">
      {showLoading && <LoadingOverlay message={loadingMessage} />}

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {!repository ? (
          <RepositoryUpload />
        ) : (
          <div className="space-y-6">
            {/* Repository Info Header */}
            <div className="bg-white rounded-lg border border-gray-200 p-4">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-4">
                  <div className="w-12 h-12 bg-blue-100 rounded-lg flex items-center justify-center">
                    <GitMerge className="w-6 h-6 text-blue-600" />
                  </div>
                  <div>
                    <h2 className="text-lg font-semibold">{repository.name}</h2>
                    <p className="text-sm text-gray-500">{repository.remote_url}</p>
                  </div>
                </div>
                <div className="text-sm text-gray-500">
                  Last updated: {new Date(repository.updated_at).toLocaleString()}
                </div>
              </div>
            </div>

            {/* Branch Selector */}
            <BranchSelector />

            {/* Main Content */}
            {conflicts.length > 0 && (
              <div className="mt-8">
                <h2 className="text-xl font-semibold mb-4 flex items-center gap-2">
                  <ArrowRight className="w-5 h-5 text-gray-400" />
                  Resolve Conflicts
                </h2>

                <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                  {/* File List */}
                  <div className="lg:col-span-1">
                    <ConflictFileList />
                  </div>

                  {/* Conflict Viewer & Editor */}
                  <div className="lg:col-span-2 space-y-4">
                    <ConflictViewer />

                    {mergeSuggestion && selectedConflict && (
                      <MergeEditor />
                    )}
                  </div>
                </div>
              </div>
            )}

            {/* No Conflicts State */}
            {conflicts.length === 0 && repository && (
              <div className="mt-8 text-center py-12 bg-white rounded-lg border border-gray-200">
                <FileCode className="w-12 h-12 mx-auto text-gray-300 mb-4" />
                <h3 className="text-lg font-medium text-gray-900 mb-2">
                  No Conflicts to Display
                </h3>
                <p className="text-gray-500">
                  Select branches above to detect and analyze merge conflicts.
                </p>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
