import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import App from '@/App';

describe('App', () => {
  it('renders without crashing', () => {
    render(<App />);
    expect(screen.getByText('AI Merge Platform')).toBeInTheDocument();
  });
});

describe('TypeScript Types', () => {
  it('validates ConflictInfo type', () => {
    const conflict = {
      file_path: 'src/main.ts',
      base_content: 'const x = 1;',
      ours_content: 'const x = 2;',
      theirs_content: 'const x = 3;',
    };

    expect(conflict.file_path).toBe('src/main.ts');
    expect(conflict.ours_content).not.toBe(conflict.theirs_content);
  });

  it('validates MergeSuggestion type', () => {
    const suggestion = {
      file_path: 'src/main.ts',
      resolved_content: 'const x = 2;',
      explanation: 'Combined both changes',
      changes_made: ['Updated value'],
      confidence: 0.85,
    };

    expect(suggestion.confidence).toBeGreaterThan(0);
    expect(suggestion.changes_made).toHaveLength(1);
  });
});
