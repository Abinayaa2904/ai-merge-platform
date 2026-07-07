import React from 'react';
import { GitMerge, Github, Menu, X } from 'lucide-react';
import { useApp } from '@/context/AppContext';

export function Header() {
  const { repository } = useApp();
  const [mobileMenuOpen, setMobileMenuOpen] = React.useState(false);

  return (
    <header className="bg-white border-b border-gray-200 sticky top-0 z-40">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center h-16">
          <div className="flex items-center gap-3">
            <div className="flex items-center justify-center w-10 h-10 bg-blue-600 rounded-lg">
              <GitMerge className="w-6 h-6 text-white" />
            </div>
            <div>
              <h1 className="text-xl font-bold text-gray-900">
                AI Merge Platform
              </h1>
              {repository && (
                <p className="text-xs text-gray-500">{repository.name}</p>
              )}
            </div>
          </div>

          <div className="hidden md:flex items-center gap-4">
            <nav className="flex items-center gap-6">
              <a
                href="#"
                className="text-sm font-medium text-gray-700 hover:text-blue-600 transition-colors"
              >
                Documentation
              </a>
              <a
                href="#"
                className="text-sm font-medium text-gray-700 hover:text-blue-600 transition-colors"
              >
                Support
              </a>
            </nav>
            <a
              href="https://github.com"
              target="_blank"
              rel="noopener noreferrer"
              className="text-gray-500 hover:text-gray-900 transition-colors"
            >
              <Github className="w-5 h-5" />
            </a>
          </div>

          <button
            className="md:hidden p-2 text-gray-500 hover:text-gray-900"
            onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
          >
            {mobileMenuOpen ? (
              <X className="w-6 h-6" />
            ) : (
              <Menu className="w-6 h-6" />
            )}
          </button>
        </div>
      </div>

      {mobileMenuOpen && (
        <div className="md:hidden border-t border-gray-200 bg-white">
          <div className="px-4 py-4 space-y-3">
            <a
              href="#"
              className="block text-sm font-medium text-gray-700 hover:text-blue-600"
            >
              Documentation
            </a>
            <a
              href="#"
              className="block text-sm font-medium text-gray-700 hover:text-blue-600"
            >
              Support
            </a>
          </div>
        </div>
      )}
    </header>
  );
}
