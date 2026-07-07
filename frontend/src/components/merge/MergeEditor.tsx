import React, { useState, useCallback } from 'react';
import Editor from '@monaco-editor/react';
import { Save, RotateCcw, CheckCircle, Loader2 } from 'lucide-react';
import { Button, Card, CardHeader, CardContent, Badge } from '@/components/common';
import { useApp } from '@/context/AppContext';
import { conflictApi, mergeApi } from '@/services/api';
import toast from 'react-hot-toast';

export function MergeEditor() {
  const {
    repository,
    selectedConflict,
    mergeSuggestion,
    currentBranch,
    targetBranch,
    setMergeSuggestion,
  } = useApp();

  const [editedContent, setEditedContent] = useState('');
  const [isSaving, setIsSaving] = useState(false);
  const [isCommiting, setIsCommiting] = useState(false);
  const [hasChanges, setHasChanges] = useState(false);
  const [showCommitForm, setShowCommitForm] = useState(false);
  const [authorName, setAuthorName] = useState('');
  const [authorEmail, setAuthorEmail] = useState('');

  // Initialize edited content when suggestion changes
  React.useEffect(() => {
    if (mergeSuggestion) {
      setEditedContent(mergeSuggestion.resolved_content);
      setHasChanges(false);
    }
  }, [mergeSuggestion]);

  const handleEditorChange = useCallback((value: string | undefined) => {
    setEditedContent(value || '');
    setHasChanges(value !== mergeSuggestion?.resolved_content);
  }, [mergeSuggestion]);

  const handleReset = () => {
    if (mergeSuggestion) {
      setEditedContent(mergeSuggestion.resolved_content);
      setHasChanges(false);
      toast.success('Content reset to AI suggestion');
    }
  };

  const handleSave = async () => {
    if (!repository || !selectedConflict) return;

    setIsSaving(true);

    try {
      await conflictApi.apply(repository.id, selectedConflict.file_path, {
        resolved_content: editedContent,
      });
      toast.success('Resolved content saved and staged!');
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Failed to save';
      toast.error(message);
    } finally {
      setIsSaving(false);
    }
  };

  const handleCommit = async () => {
    if (!repository || !authorName.trim() || !authorEmail.trim()) {
      toast.error('Please provide author name and email');
      return;
    }

    setIsCommiting(true);

    try {
      // First save the current content
      if (hasChanges) {
        await conflictApi.apply(repository.id, selectedConflict!.file_path, {
          resolved_content: editedContent,
        });
      }

      const result = await mergeApi.commit(repository.id, {
        source_branch: currentBranch,
        target_branch: targetBranch,
        author_name: authorName,
        author_email: authorEmail,
        push: true,
      });

      if (result.success) {
        toast.success(`Merge committed! SHA: ${result.commit_sha?.slice(0, 7)}`);
        setShowCommitForm(false);
        setAuthorName('');
        setAuthorEmail('');
      } else {
        toast.error(`Commit failed: ${result.error}`);
      }
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Commit failed';
      toast.error(message);
    } finally {
      setIsCommiting(false);
    }
  };

  if (!selectedConflict) {
    return null;
  }

  if (!mergeSuggestion) {
    return (
      <Card variant="bordered" padding="lg">
        <div className="text-center py-12 text-gray-500">
          <p>Generate a merge suggestion first to edit the resolved content</p>
        </div>
      </Card>
    );
  }

  return (
    <div className="space-y-4">
      <Card variant="bordered" padding="md">
        <CardHeader className="flex items-center justify-between pb-2">
          <div className="flex items-center gap-3">
            <h3 className="font-semibold">Edit Resolved Content</h3>
            {hasChanges && (
              <Badge variant="warning">Modified</Badge>
            )}
          </div>
          <div className="flex items-center gap-2">
            <Button
              onClick={handleReset}
              variant="ghost"
              size="sm"
              disabled={!hasChanges}
            >
              <RotateCcw className="w-4 h-4 mr-1" />
              Reset
            </Button>
            <Button
              onClick={handleSave}
              variant="secondary"
              size="sm"
              disabled={!hasChanges}
              isLoading={isSaving}
            >
              <Save className="w-4 h-4 mr-1" />
              Save
            </Button>
          </div>
        </CardHeader>

        <CardContent>
          <div className="border border-gray-200 rounded-lg overflow-hidden h-96">
            <Editor
              height="100%"
              defaultLanguage={getLanguage(selectedConflict.file_path)}
              value={editedContent}
              onChange={handleEditorChange}
              theme="vs-dark"
              options={{
                minimap: { enabled: false },
                fontSize: 13,
                lineNumbers: 'on',
                scrollBeyondLastLine: false,
                automaticLayout: true,
                tabSize: 2,
                wordWrap: 'on',
              }}
            />
          </div>
        </CardContent>
      </Card>

      <Card variant="bordered" padding="md">
        <CardHeader className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <CheckCircle className="w-5 h-5 text-green-500" />
            <h3 className="font-semibold">Commit Merge</h3>
          </div>
          {!showCommitForm && (
            <Button onClick={() => setShowCommitForm(true)} size="sm">
              Commit Changes
            </Button>
          )}
        </CardHeader>

        {showCommitForm && (
          <CardContent className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Author Name
                </label>
                <input
                  type="text"
                  value={authorName}
                  onChange={(e) => setAuthorName(e.target.value)}
                  placeholder="John Doe"
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Author Email
                </label>
                <input
                  type="email"
                  value={authorEmail}
                  onChange={(e) => setAuthorEmail(e.target.value)}
                  placeholder="john@example.com"
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>
            </div>

            <div className="p-3 bg-gray-50 rounded-lg text-sm">
              <p className="text-gray-600">
                This will create a merge commit on <strong>{targetBranch}</strong> merging changes from <strong>{currentBranch}</strong>.
              </p>
            </div>

            <div className="flex items-center gap-3">
              <Button
                onClick={handleCommit}
                isLoading={isCommiting}
                disabled={!authorName.trim() || !authorEmail.trim()}
              >
                <CheckCircle className="w-4 h-4 mr-2" />
                {isCommiting ? 'Committing...' : 'Commit & Push'}
              </Button>
              <Button
                onClick={() => setShowCommitForm(false)}
                variant="ghost"
              >
                Cancel
              </Button>
            </div>
          </CardContent>
        )}
      </Card>
    </div>
  );
}

function getLanguage(filePath: string): string {
  const ext = filePath.split('.').pop()?.toLowerCase();
  const languages: Record<string, string> = {
    ts: 'typescript',
    tsx: 'typescript',
    js: 'javascript',
    jsx: 'javascript',
    py: 'python',
    java: 'java',
    go: 'go',
    rs: 'rust',
    rb: 'ruby',
    php: 'php',
    cs: 'csharp',
    cpp: 'cpp',
    c: 'c',
    json: 'json',
    yaml: 'yaml',
    yml: 'yaml',
    md: 'markdown',
    html: 'html',
    css: 'css',
    scss: 'scss',
    sql: 'sql',
  };
  return languages[ext || ''] || 'plaintext';
}
