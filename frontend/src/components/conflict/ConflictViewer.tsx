import React from 'react';
import { FileCode, Loader2, AlertCircle, Lightbulb, GitMerge } from 'lucide-react';
import { Button, Card, CardHeader, CardContent, Badge } from '@/components/common';
import { useApp } from '@/context/AppContext';
import { conflictApi } from '@/services/api';
import toast from 'react-hot-toast';

export function ConflictViewer() {
  const {
    repository,
    selectedConflict,
    currentBranch,
    targetBranch,
    conflictAnalysis,
    mergeSuggestion,
    setConflictAnalysis,
    setMergeSuggestion,
    isAnalyzing,
    isResolving,
    setAnalyzing,
    setResolving,
    setError,
  } = useApp();

  const handleAnalyze = async () => {
    if (!repository || !selectedConflict) return;

    setAnalyzing(true);
    setConflictAnalysis(null);

    try {
      const analysis = await conflictApi.analyze(
        repository.id,
        selectedConflict.file_path,
        selectedConflict.base_content,
        selectedConflict.ours_content,
        selectedConflict.theirs_content
      );

      setConflictAnalysis(analysis);
      toast.success('Conflict analysis complete!');
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Analysis failed';
      setError(message);
      toast.error(message);
    } finally {
      setAnalyzing(false);
    }
  };

  const handleResolve = async () => {
    if (!repository || !selectedConflict) return;

    setResolving(true);
    setMergeSuggestion(null);

    try {
      const suggestion = await conflictApi.resolve(
        repository.id,
        selectedConflict.file_path,
        selectedConflict.base_content,
        selectedConflict.ours_content,
        selectedConflict.theirs_content
      );

      setMergeSuggestion(suggestion);
      toast.success('Merge suggestion generated!');
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Resolution failed';
      setError(message);
      toast.error(message);
    } finally {
      setResolving(false);
    }
  };

  if (!selectedConflict) {
    return (
      <Card variant="bordered" padding="lg">
        <div className="text-center py-12 text-gray-500">
          <FileCode className="w-12 h-12 mx-auto mb-4 text-gray-300" />
          <p>Select a conflicting file to view details</p>
        </div>
      </Card>
    );
  }

  return (
    <div className="space-y-4">
      <Card variant="bordered" padding="md">
        <CardHeader className="flex items-center justify-between pb-2">
          <div className="flex items-center gap-3">
            <FileCode className="w-5 h-5 text-gray-600" />
            <h3 className="font-semibold truncate">{selectedConflict.file_path}</h3>
          </div>
          <Badge variant="info">{getLanguage(selectedConflict.file_path)}</Badge>
        </CardHeader>

        <CardContent className="space-y-4">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
            <VersionPanel
              title={`Our Version (${currentBranch})`}
              content={selectedConflict.ours_content}
              language={getLanguage(selectedConflict.file_path)}
              color="blue"
            />
            <VersionPanel
              title={`Their Version (${targetBranch})`}
              content={selectedConflict.theirs_content}
              language={getLanguage(selectedConflict.file_path)}
              color="green"
            />
          </div>

          {selectedConflict.base_content && (
            <VersionPanel
              title="Base (Common Ancestor)"
              content={selectedConflict.base_content}
              language={getLanguage(selectedConflict.file_path)}
              color="gray"
              collapsed
            />
          )}

          <div className="flex items-center gap-3 pt-4 border-t border-gray-200">
            <Button
              onClick={handleAnalyze}
              isLoading={isAnalyzing}
              disabled={isResolving}
              variant="secondary"
            >
              <Lightbulb className="w-4 h-4 mr-2" />
              {isAnalyzing ? 'Analyzing...' : 'Analyze with AI'}
            </Button>

            <Button
              onClick={handleResolve}
              isLoading={isResolving}
              disabled={isAnalyzing}
            >
              <GitMerge className="w-4 h-4 mr-2" />
              {isResolving ? 'Generating...' : 'Generate Merge'}
            </Button>
          </div>
        </CardContent>
      </Card>

      {conflictAnalysis && <AnalysisPanel analysis={conflictAnalysis} />}

      {mergeSuggestion && <SuggestionPanel suggestion={mergeSuggestion} />}
    </div>
  );
}

interface VersionPanelProps {
  title: string;
  content: string;
  language: string;
  color: 'blue' | 'green' | 'gray';
  collapsed?: boolean;
}

function VersionPanel({ title, content, language, color, collapsed }: VersionPanelProps) {
  const [isExpanded, setIsExpanded] = React.useState(!collapsed);

  const borderColors = {
    blue: 'border-l-blue-500',
    green: 'border-l-green-500',
    gray: 'border-l-gray-500',
  };

  const headers = {
    blue: 'bg-blue-50 text-blue-800',
    green: 'bg-green-50 text-green-800',
    gray: 'bg-gray-100 text-gray-800',
  };

  return (
    <div className={`border border-gray-200 rounded-lg overflow-hidden border-l-4 ${borderColors[color]}`}>
      <button
        onClick={() => setIsExpanded(!isExpanded)}
        className="w-full px-3 py-2 text-left font-medium text-sm flex items-center justify-between"
      >
        <span className={headers[color]}>{title}</span>
        <span className="text-gray-400">{isExpanded ? '−' : '+'}</span>
      </button>

      {isExpanded && (
        <div className="p-3 bg-gray-900">
          <pre className="text-xs text-gray-100 overflow-x-auto whitespace-pre-wrap">
            {content || '(empty)'}
          </pre>
        </div>
      )}
    </div>
  );
}

interface AnalysisPanelProps {
  analysis: {
    explanation: string;
    why_conflict: string;
    semantic_difference: string;
    suggested_resolution: string;
    confidence: number;
  };
}

function AnalysisPanel({ analysis }: AnalysisPanelProps) {
  return (
    <Card variant="bordered" padding="md">
      <CardHeader className="flex items-center gap-2 pb-2">
        <Lightbulb className="w-5 h-5 text-amber-500" />
        <h3 className="font-semibold">AI Analysis</h3>
        <Badge variant={analysis.confidence > 0.7 ? 'success' : 'warning'}>
          {Math.round(analysis.confidence * 100)}% confidence
        </Badge>
      </CardHeader>

      <CardContent className="space-y-4">
        <div>
          <h4 className="text-sm font-medium text-gray-700 mb-1">Explanation</h4>
          <p className="text-sm text-gray-600">{analysis.explanation}</p>
        </div>

        <div>
          <h4 className="text-sm font-medium text-gray-700 mb-1">Why Conflict</h4>
          <p className="text-sm text-gray-600">{analysis.why_conflict}</p>
        </div>

        <div>
          <h4 className="text-sm font-medium text-gray-700 mb-1">Semantic Difference</h4>
          <p className="text-sm text-gray-600">{analysis.semantic_difference}</p>
        </div>

        <div className="p-3 bg-blue-50 rounded-lg">
          <h4 className="text-sm font-medium text-blue-800 mb-1">Suggested Resolution</h4>
          <p className="text-sm text-blue-700">{analysis.suggested_resolution}</p>
        </div>
      </CardContent>
    </Card>
  );
}

interface SuggestionPanelProps {
  suggestion: {
    resolved_content: string;
    explanation: string;
    changes_made: string[];
    confidence: number;
  };
}

function SuggestionPanel({ suggestion }: SuggestionPanelProps) {
  return (
    <Card variant="elevated" padding="md">
      <CardHeader className="flex items-center gap-2 pb-2">
        <GitMerge className="w-5 h-5 text-green-500" />
        <h3 className="font-semibold">Generated Merge</h3>
        <Badge variant={suggestion.confidence > 0.7 ? 'success' : 'warning'}>
          {Math.round(suggestion.confidence * 100)}% confidence
        </Badge>
      </CardHeader>

      <CardContent className="space-y-4">
        <div>
          <h4 className="text-sm font-medium text-gray-700 mb-1">Changes Made</h4>
          <ul className="list-disc list-inside text-sm text-gray-600">
            {suggestion.changes_made.map((change, i) => (
              <li key={i}>{change}</li>
            ))}
          </ul>
        </div>

        <div>
          <h4 className="text-sm font-medium text-gray-700 mb-1">Merged Content</h4>
          <div className="p-3 bg-gray-900 rounded-lg overflow-x-auto">
            <pre className="text-xs text-gray-100 whitespace-pre-wrap">
              {suggestion.resolved_content}
            </pre>
          </div>
        </div>

        <div className="p-3 bg-green-50 rounded-lg">
          <h4 className="text-sm font-medium text-green-800 mb-1">Explanation</h4>
          <p className="text-sm text-green-700">{suggestion.explanation}</p>
        </div>
      </CardContent>
    </Card>
  );
}

function getLanguage(filePath: string): string {
  const ext = filePath.split('.').pop()?.toLowerCase();
  const languages: Record<string, string> = {
    ts: 'TypeScript',
    tsx: 'TypeScript React',
    js: 'JavaScript',
    jsx: 'JavaScript React',
    py: 'Python',
    java: 'Java',
    go: 'Go',
    rs: 'Rust',
    rb: 'Ruby',
    php: 'PHP',
    cs: 'C#',
    cpp: 'C++',
    c: 'C',
    json: 'JSON',
    yaml: 'YAML',
    yml: 'YAML',
    md: 'Markdown',
    html: 'HTML',
    css: 'CSS',
    scss: 'SCSS',
    sql: 'SQL',
  };
  return languages[ext || ''] || 'Plain Text';
}
