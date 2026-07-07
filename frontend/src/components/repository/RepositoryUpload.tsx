import React, { useState } from 'react';
import { GitBranch, Upload, Loader2, AlertCircle } from 'lucide-react';
import { Button, Input, Card, CardHeader, CardContent } from '@/components/common';
import { repositoryApi } from '@/services/api';
import { useApp } from '@/context/AppContext';
import toast from 'react-hot-toast';

export function RepositoryUpload() {
  const { setRepository, setBranches, setLoading, setError, isLoading, error } = useApp();
  const [remoteUrl, setRemoteUrl] = useState('');
  const [isUploading, setIsUploading] = useState(false);
  const [validationError, setValidationError] = useState('');

  const validateUrl = (url: string): boolean => {
    const patterns = [
      /^https:\/\/github\.com\/.+\/.+\.git$/,
      /^git@github\.com:.+\/.+\.git$/,
      /^https:\/\/gitlab\.com\/.+\/.+\.git$/,
      /^git@gitlab\.com:.+\/.+\.git$/,
      /^https:\/\/.+\.git$/,
    ];
    return patterns.some((pattern) => pattern.test(url));
  };

  const handleUpload = async () => {
    setValidationError('');
    setError(null);

    if (!remoteUrl.trim()) {
      setValidationError('Please enter a repository URL');
      return;
    }

    if (!validateUrl(remoteUrl)) {
      setValidationError('Please enter a valid Git repository URL');
      return;
    }

    setIsUploading(true);

    try {
      const repo = await repositoryApi.create({ remote_url: remoteUrl });
      setRepository(repo);

      const branchList = await repositoryApi.listBranches(repo.id);
      setBranches(branchList.branches);

      toast.success(`Repository "${repo.name}" uploaded successfully!`);
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Failed to upload repository';
      setError(message);
      toast.error(message);
    } finally {
      setIsUploading(false);
    }
  };

  return (
    <div className="max-w-2xl mx-auto">
      <Card variant="bordered" padding="lg">
        <CardHeader className="flex items-center gap-3">
          <div className="w-12 h-12 bg-blue-100 rounded-lg flex items-center justify-center">
            <GitBranch className="w-6 h-6 text-blue-600" />
          </div>
          <div>
            <h2 className="text-xl font-semibold">Upload Repository</h2>
            <p className="text-sm text-gray-500">
              Clone a Git repository to analyze merge conflicts
            </p>
          </div>
        </CardHeader>

        <CardContent className="space-y-4">
          <Input
            label="Repository URL"
            placeholder="https://github.com/username/repository.git"
            value={remoteUrl}
            onChange={(e) => {
              setRemoteUrl(e.target.value);
              setValidationError('');
            }}
            error={validationError}
            hint="Supports GitHub, GitLab, and other Git hosting services"
          />

          {error && (
            <div className="flex items-start gap-2 p-3 bg-red-50 border border-red-200 rounded-lg">
              <AlertCircle className="w-5 h-5 text-red-600 flex-shrink-0 mt-0.5" />
              <p className="text-sm text-red-700">{error}</p>
            </div>
          )}

          <div className="flex items-center gap-3 pt-2">
            <Button
              onClick={handleUpload}
              isLoading={isUploading}
              disabled={isLoading}
              className="flex-1"
            >
              <Upload className="w-4 h-4 mr-2" />
              {isUploading ? 'Cloning...' : 'Clone Repository'}
            </Button>
          </div>

          <div className="border-t border-gray-200 pt-4 mt-4">
            <p className="text-xs text-gray-500">
              <strong>Supported formats:</strong>
            </p>
            <ul className="text-xs text-gray-500 mt-2 space-y-1">
              <li>• HTTPS: https://github.com/user/repo.git</li>
              <li>• SSH: git@github.com:user/repo.git</li>
              <li>• GitLab, Bitbucket, and other Git hosting services</li>
            </ul>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
