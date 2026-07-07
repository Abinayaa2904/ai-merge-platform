import React, { useState, useEffect } from 'react';
import { GitBranch, ArrowRight, Loader2, AlertTriangle, CheckCircle2 } from 'lucide-react';
import { Button, Select, Card, CardHeader, CardContent, Badge } from '@/components/common';
import { repositoryApi, conflictApi } from '@/services/api';
import { useApp } from '@/context/AppContext';
import toast from 'react-hot-toast';
import type { ConflictDetectionResponse } from '@/types';

export function BranchSelector() {
  const {
    repository,
    branches,
    currentBranch,
    targetBranch,
    setCurrentBranch,
    setTargetBranch,
    setConflicts,
    setLoading,
    setError,
    isLoading,
  } = useApp();

  const [isDetecting, setIsDetecting] = useState(false);
  const [conflictResult, setConflictResult] = useState<ConflictDetectionResponse | null>(null);

  const branchOptions = branches.map((b) => ({
    value: b.name,
    label: b.name + (b.is_head ? ' (current)' : ''),
  }));

  const handleDetectConflicts = async () => {
    if (!repository || !currentBranch || !targetBranch) {
      toast.error('Please select both source and target branches');
      return;
    }

    if (currentBranch === targetBranch) {
      toast.error('Source and target branches must be different');
      return;
    }

    setIsDetecting(true);
    setLoading(true);
    setConflictResult(null);
    setConflicts([]);

    try {
      const result = await conflictApi.detect(repository.id, {
        source_branch: currentBranch,
        target_branch: targetBranch,
      });

      setConflictResult(result);
      setConflicts(result.conflicts);

      if (result.total_conflicts === 0) {
        toast.success('No merge conflicts found!');
      } else {
        toast.success(`Found ${result.total_conflicts} conflicting file(s)!`);
      }
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Failed to detect conflicts';
      setError(message);
      toast.error(message);
    } finally {
      setIsDetecting(false);
      setLoading(false);
    }
  };

  if (!repository || branches.length === 0) {
    return null;
  }

  return (
    <Card variant="bordered" padding="md">
      <CardHeader className="flex items-center gap-3 pb-2">
        <GitBranch className="w-5 h-5 text-gray-600" />
        <h3 className="font-semibold">Select Branches to Compare</h3>
      </CardHeader>

      <CardContent className="space-y-4">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 items-center">
          <Select
            label="Source Branch (changes to merge)"
            options={branchOptions}
            value={currentBranch}
            onChange={(e) => setCurrentBranch(e.target.value)}
            placeholder="Select source branch"
          />

          <div className="flex justify-center">
            <ArrowRight className="w-6 h-6 text-gray-400" />
          </div>

          <Select
            label="Target Branch (merge into)"
            options={branchOptions}
            value={targetBranch}
            onChange={(e) => setTargetBranch(e.target.value)}
            placeholder="Select target branch"
          />
        </div>

        <Button
          onClick={handleDetectConflicts}
          isLoading={isDetecting}
          disabled={!currentBranch || !targetBranch || isLoading}
          className="w-full"
        >
          {isDetecting ? (
            <>
              <Loader2 className="w-4 h-4 mr-2 animate-spin" />
              Detecting Conflicts...
            </>
          ) : (
            'Detect Merge Conflicts'
          )}
        </Button>

        {conflictResult && (
          <div className="mt-4 p-4 bg-gray-50 rounded-lg">
            <div className="flex items-center gap-2 mb-2">
              {conflictResult.total_conflicts > 0 ? (
                <>
                  <AlertTriangle className="w-5 h-5 text-amber-500" />
                  <span className="font-medium text-amber-700">
                    {conflictResult.total_conflicts} Conflict(s) Found
                  </span>
                </>
              ) : (
                <>
                  <CheckCircle2 className="w-5 h-5 text-green-500" />
                  <span className="font-medium text-green-700">
                    No Conflicts
                  </span>
                </>
              )}
            </div>
            <p className="text-sm text-gray-600">
              Merging <code className="bg-gray-200 px-1 rounded">{conflictResult.source_branch}</code>
              {' → '}
              <code className="bg-gray-200 px-1 rounded">{conflictResult.target_branch}</code>
            </p>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
