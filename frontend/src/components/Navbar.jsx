import React from 'react';
import {
  Brain,
  LayoutDashboard,
  Database,
  BarChart3,
  Cpu,
  FileText,
  Sparkles,
  PlusCircle,
  Activity,
  Bot
} from 'lucide-react';
import { usePipeline } from '../context/PipelineContext';

export const Navbar = () => {
  const { currentTab, setCurrentTab, runResult, profile, handleReset, systemStatus } = usePipeline();

  const navItems = [
    { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard, disabled: !runResult },
    { id: 'dataset', label: 'Dataset', icon: Database, disabled: !profile && !runResult },
    { id: 'eda', label: 'EDA', icon: BarChart3, disabled: !runResult },
    { id: 'models', label: 'Models', icon: Cpu, disabled: !runResult },
    { id: 'report', label: 'Report', icon: FileText, disabled: !runResult },
    { id: 'predict', label: 'Predict', icon: Sparkles, disabled: !runResult }
  ];

  const targetName = runResult?.analysis?.target_column || profile?.detected_target;
  const problemType = runResult?.analysis?.problem_type || profile?.detected_problem_type;
  const filename = runResult?.dataset?.filename || profile?.filename;

  return (
    <header className="sticky top-0 z-50 glass-panel border-b border-slate-800/80">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          {/* Brand */}
          <div className="flex items-center gap-3 cursor-pointer" onClick={() => setCurrentTab(runResult ? 'dashboard' : 'upload')}>
            <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-brand-600 to-sky-400 p-0.5 shadow-lg shadow-brand-500/20 flex items-center justify-center">
              <Brain className="w-6 h-6 text-white" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <span className="font-bold text-base tracking-tight text-white">AutoDataScience</span>
                <span className="text-[10px] uppercase font-mono px-1.5 py-0.5 rounded bg-brand-500/20 text-brand-400 border border-brand-500/30">
                  AI Agent
                </span>
              </div>
              <span className="text-[11px] text-slate-400 block -mt-0.5">Autonomous ML Platform</span>
            </div>
          </div>

          {/* Navigation Links */}
          <nav className="hidden md:flex items-center gap-1 bg-slate-900/80 p-1 rounded-xl border border-slate-800">
            {navItems.map((item) => {
              const Icon = item.icon;
              const isActive = currentTab === item.id;
              const isDisabled = item.disabled;

              return (
                <button
                  key={item.id}
                  disabled={isDisabled}
                  onClick={() => setCurrentTab(item.id)}
                  className={`flex items-center gap-2 px-3.5 py-1.5 rounded-lg text-xs font-medium transition-all ${
                    isActive
                      ? 'bg-brand-600 text-white shadow-md shadow-brand-600/30'
                      : isDisabled
                      ? 'text-slate-600 cursor-not-allowed'
                      : 'text-slate-400 hover:text-white hover:bg-slate-800'
                  }`}
                >
                  <Icon className="w-3.5 h-3.5" />
                  <span>{item.label}</span>
                </button>
              );
            })}
          </nav>

          {/* Right Actions & Status */}
          <div className="flex items-center gap-3">
            {/* Active Dataset Pill */}
            {filename && (
              <div className="hidden lg:flex items-center gap-2 px-3 py-1 rounded-lg bg-slate-900 border border-slate-800 text-xs">
                <div className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
                <span className="text-slate-300 font-mono truncate max-w-[130px]">{filename}</span>
                {problemType && (
                  <span className="text-[10px] uppercase font-semibold text-slate-400 bg-slate-800 px-1.5 py-0.5 rounded">
                    {problemType}
                  </span>
                )}
              </div>
            )}

            {/* Ollama Status Pill */}
            <div className="flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-slate-900 border border-slate-800 text-xs text-slate-400" title={systemStatus?.llm?.available ? `Ollama active model: ${systemStatus.llm.active_model}` : "Ollama offline (using deterministic fallback reasoning)"}>
              <Bot className={`w-3.5 h-3.5 ${systemStatus?.llm?.available ? 'text-emerald-400' : 'text-slate-500'}`} />
              <span className="text-[11px] hidden sm:inline">
                {systemStatus?.llm?.available ? (systemStatus.llm.active_model || 'Ollama') : 'Deterministic Engine'}
              </span>
            </div>

            {/* New / Reset Button */}
            {(profile || runResult) && (
              <button
                onClick={handleReset}
                className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs text-slate-200 border border-slate-700 transition-colors"
              >
                <PlusCircle className="w-3.5 h-3.5 text-brand-400" />
                <span>New Dataset</span>
              </button>
            )}
          </div>
        </div>
      </div>
    </header>
  );
};
