import React from 'react';
import { FileCode, AlertTriangle, CheckCircle } from 'lucide-react';
import { Card, Badge } from '@/components/common';
import { useApp } from '@/context/AppContext';
import clsx from 'clsx';

export function ConflictFileList() {
  const { conflicts, selectedConflict, selectConflict } = useApp();

  if (conflicts.length === 0) {
    return null;
  }

  return (
    <Card variant="bordered" padding="none">
      <div className="p-4 border-b border-gray-200">
        <h3 className="font-semibold flex items-center gap-2">
          <AlertTriangle className="w-5 h-5 text-amber-500" />
          Conflicting Files
          <Badge variant="warning" size="md">
            {conflicts.length}
          </Badge>
        </h3>
      </div>

      <div className="divide-y divide-gray-100">
        {conflicts.map((conflict, index) => {
          const isSelected = selectedConflict?.file_path === conflict.file_path;

          return (
            <button
              key={conflict.file_path}
              onClick={() => selectConflict(conflict)}
              className={clsx(
                'w-full p-4 text-left transition-colors',
                'hover:bg-gray-50',
                'focus:outline-none focus:ring-2 focus:ring-inset focus:ring-blue-500',
                {
                  'bg-blue-50': isSelected,
                  'border-l-4 border-blue-500': isSelected,
                }
              )}
            >
              <div className="flex items-center gap-3">
                <FileCode className="w-5 h-5 text-gray-400" />
                <div className="flex-1 min-w-0">
                  <p className="font-medium text-gray-900 truncate">
                    {conflict.file_path}
                  </p>
                  <p className="text-xs text-gray-500">
                    {getFileExtension(conflict.file_path)} file
                  </p>
                </div>
                {isSelected && (
                  <CheckCircle className="w-5 h-5 text-blue-500" />
                )}
              </div>
            </button>
          );
        })}
      </div>
    </Card>
  );
}

function getFileExtension(filePath: string): string {
  const parts = filePath.split('.');
  if (parts.length > 1) {
    return parts[parts.length - 1].toUpperCase();
  }
  return 'Unknown';
}
