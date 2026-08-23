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
  Zap,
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
  const runMode = runResult?.run_mode || 'fast';
  const agentModel = runResult?.agent_model || systemStatus?.llm?.active_model || 'llama3.1:8b';

  return (
    <header className="sticky top-0 z-50 glass-panel border-b border-slate-800/80">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-14">
          {/* Brand */}
          <div className="flex items-center gap-2.5 cursor-pointer" onClick={() => setCurrentTab(runResult ? 'dashboard' : 'upload')}>
            <div className="w-8 h-8 rounded-lg bg-gradient-to-tr from-brand-600 to-sky-400 p-0.5 shadow-md shadow-brand-500/20 flex items-center justify-center">
              <Brain className="w-4.5 h-4.5 text-white" />
            </div>
            <div className="flex items-center gap-2">
              <span className="font-bold text-sm tracking-tight text-white">AutoDataScience</span>
              {runResult && (
                <span
                  className={`text-[9px] uppercase font-mono px-2 py-0.5 rounded font-bold border ${
                    runMode === 'agentic'
                      ? 'bg-indigo-500/15 text-indigo-300 border-indigo-500/30'
                      : 'bg-brand-500/15 text-brand-300 border-brand-500/30'
                  }`}
                >
                  {runMode === 'agentic' ? '✦ Agentic' : '⚡ Fast'}
                </span>
              )}
            </div>
          </div>

          {/* Navigation Links */}
          <nav className="hidden md:flex items-center gap-1 bg-slate-900/60 p-1 rounded-xl border border-slate-800/80">
            {navItems.map((item) => {
              const Icon = item.icon;
              const isActive = currentTab === item.id;
              const isDisabled = item.disabled;

              return (
                <button
                  key={item.id}
                  disabled={isDisabled}
                  onClick={() => setCurrentTab(item.id)}
                  className={`flex items-center gap-1.5 px-3 py-1 rounded-lg text-xs font-medium transition-all ${
                    isActive
                      ? 'bg-brand-600 text-white shadow-sm shadow-brand-600/30'
                      : isDisabled
                      ? 'text-slate-600 cursor-not-allowed opacity-50'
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
          <div className="flex items-center gap-2.5">
            {/* Active Dataset Pill */}
            {filename && (
              <div className="hidden lg:flex items-center gap-2 px-2.5 py-1 rounded-lg bg-slate-900/80 border border-slate-800 text-xs">
                <div className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse" />
                <span className="text-slate-300 font-mono truncate max-w-[120px]">{filename}</span>
                {problemType && (
                  <span className="text-[9px] uppercase font-semibold text-slate-400 bg-slate-800 px-1.5 py-0.5 rounded">
                    {problemType}
                  </span>
                )}
              </div>
            )}

            {/* Model Pill */}
            <div
              className="flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-slate-900/80 border border-slate-800 text-[11px] text-slate-400 font-mono"
              title={`Active Agent Model: ${agentModel}`}
            >
              <Bot className="w-3.5 h-3.5 text-brand-400" />
              <span>{agentModel}</span>
            </div>

            {/* New / Reset Button */}
            {(profile || runResult) && (
              <button
                onClick={handleReset}
                className="flex items-center gap-1 px-2.5 py-1 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs text-slate-200 border border-slate-700 transition-colors"
              >
                <PlusCircle className="w-3 h-3 text-brand-400" />
                <span>New</span>
              </button>
            )}
          </div>
        </div>
      </div>
    </header>
  );
};
