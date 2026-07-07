import React from 'react';
import { Toaster } from 'react-hot-toast';
import { AppProvider } from '@/context/AppContext';
import { Header } from '@/components/layout';
import { Dashboard } from '@/components/Dashboard';

export default function App() {
  return (
    <AppProvider>
      <div className="min-h-screen bg-gray-50">
        <Header />
        <main>
          <Dashboard />
        </main>
        <Toaster
          position="top-right"
          toastOptions={{
            duration: 4000,
            style: {
              background: '#363636',
              color: '#fff',
            },
            success: {
              style: {
                background: '#10b981',
              },
            },
            error: {
              style: {
                background: '#ef4444',
              },
            },
          }}
        />
      </div>
    </AppProvider>
  );
}
