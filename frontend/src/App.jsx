import React from 'react';
import { PipelineProvider, usePipeline } from './context/PipelineContext';
import { Navbar } from './components/Navbar';
import { UploadPage } from './pages/UploadPage';
import { DashboardPage } from './pages/DashboardPage';
import { DatasetPage } from './pages/DatasetPage';
import { EDAPage } from './pages/EDAPage';
import { ModelsPage } from './pages/ModelsPage';
import { AgentActivityPage } from './pages/AgentActivityPage';
import { ReportPage } from './pages/ReportPage';
import { PredictPage } from './pages/PredictPage';

function AppContent() {
  const { currentTab, runResult } = usePipeline();

  const renderActiveTab = () => {
    switch (currentTab) {
      case 'overview':
      case 'dashboard':
        return runResult ? <DashboardPage /> : <UploadPage />;
      case 'dataset':
        return <DatasetPage />;
      case 'explore':
      case 'eda':
        return runResult ? <EDAPage /> : <UploadPage />;
      case 'models':
        return runResult ? <ModelsPage /> : <UploadPage />;
      case 'activity':
        return runResult ? <AgentActivityPage /> : <UploadPage />;
      case 'report':
        return runResult ? <ReportPage /> : <UploadPage />;
      case 'predict':
        return runResult ? <PredictPage /> : <UploadPage />;
      case 'upload':
      default:
        return <UploadPage />;
    }
  };

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col font-sans selection:bg-brand-500 selection:text-white">
      <Navbar />

      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-6">
        {renderActiveTab()}
      </main>

      <footer className="border-t border-slate-900 bg-slate-950/80 py-5 text-center text-xs text-slate-500">
        <div className="max-w-7xl mx-auto px-4 flex flex-col sm:flex-row items-center justify-between gap-2">
          <span>Autonomous Data Science Platform &bull; Dual-Mode ML Engine</span>
          <span className="text-[11px] font-mono text-slate-600">Fast Automation &amp; Agentic Reasoning (llama3.1:8b)</span>
        </div>
      </footer>
    </div>
  );
}

export default function App() {
  return (
    <PipelineProvider>
      <AppContent />
    </PipelineProvider>
  );
}
