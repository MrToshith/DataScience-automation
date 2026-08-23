import React from 'react';
import {
  Brain,
  LayoutDashboard,
  Database,
  BarChart3,
  Cpu,
  FileText,
  Sparkles,
  Plus
} from 'lucide-react';
import { usePipeline } from '../context/PipelineContext';

export const Navbar = () => {
  const { currentTab, setCurrentTab, runResult, profile, handleReset } = usePipeline();

  const navItems = [
    { id: 'overview', label: 'Overview', icon: LayoutDashboard, disabled: !runResult },
    { id: 'dataset', label: 'Dataset', icon: Database, disabled: !profile && !runResult },
    { id: 'explore', label: 'Explore', icon: BarChart3, disabled: !runResult },
    { id: 'models', label: 'Models', icon: Cpu, disabled: !runResult },
    { id: 'report', label: 'Report', icon: FileText, disabled: !runResult },
    { id: 'predict', label: 'Predict', icon: Sparkles, disabled: !runResult }
  ];

  return (
    <header className="sticky top-0 z-50 bg-slate-950/90 backdrop-blur-md border-b border-slate-800/80">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-14">
          {/* Brand */}
          <div
            className="flex items-center gap-2.5 cursor-pointer"
            onClick={() => setCurrentTab(runResult ? 'overview' : 'upload')}
          >
            <div className="w-8 h-8 rounded-lg bg-sky-500 flex items-center justify-center text-white shadow-sm shadow-sky-500/20">
              <Brain className="w-4.5 h-4.5" />
            </div>
            <span className="font-bold text-sm tracking-tight text-white">AutoDataScience</span>
          </div>

          {/* Navigation Links */}
          <nav className="hidden md:flex items-center gap-1 bg-slate-900/80 p-1 rounded-xl border border-slate-800/80">
            {navItems.map((item) => {
              const Icon = item.icon;
              const isActive = currentTab === item.id;
              const isDisabled = item.disabled;

              return (
                <button
                  key={item.id}
                  disabled={isDisabled}
                  onClick={() => setCurrentTab(item.id)}
                  className={`flex items-center gap-1.5 px-3.5 py-1.5 rounded-lg text-xs font-medium transition-all ${
                    isActive
                      ? 'bg-sky-600 text-white shadow-sm shadow-sky-600/30'
                      : isDisabled
                      ? 'text-slate-600 cursor-not-allowed opacity-40'
                      : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/70'
                  }`}
                >
                  <Icon className="w-3.5 h-3.5" />
                  <span>{item.label}</span>
                </button>
              );
            })}
          </nav>

          {/* Right Action: New Analysis */}
          <div className="flex items-center gap-3">
            {(profile || runResult) && (
              <button
                onClick={handleReset}
                className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-900 hover:bg-slate-800 text-xs font-medium text-slate-200 border border-slate-700/80 transition-colors"
              >
                <Plus className="w-3.5 h-3.5 text-sky-400" />
                <span>New analysis</span>
              </button>
            )}
          </div>
        </div>
      </div>
    </header>
  );
};
