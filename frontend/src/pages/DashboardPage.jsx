import React from 'react';
import {
  Trophy,
  CheckCircle2,
  AlertTriangle,
  Sparkles,
  TrendingUp,
  Cpu,
  BarChart3,
  FileText,
  ArrowRight,
  ShieldCheck,
  Zap,
  Clock,
  Activity,
  Layers,
  Database
} from 'lucide-react';
import { usePipeline } from '../context/PipelineContext';
import { StatusBadge } from '../components/StatusBadge';
import { AgentActivityStream } from '../components/AgentActivityStream';

export const DashboardPage = () => {
  const { runResult, setCurrentTab } = usePipeline();

  if (!runResult) return null;

  const {
    dataset,
    analysis,
    cleaning,
    models,
    leakage,
    eda,
    run_mode,
    agent_model,
    pipeline_stages,
    activity,
    agent_timeline,
    ablation_history,
    timings
  } = runResult;

  const bestModel = models?.best_model || {};
  const baseline = models?.baseline || {};
  const pType = analysis?.problem_type || 'classification';
  const targetCol = analysis?.target_column || 'Target';
  const isAgentic = run_mode === 'agentic';

  const isSuspicious = bestModel.metrics?.accuracy >= 0.995 || bestModel.metrics?.macro_f1 >= 0.995 || bestModel.metrics?.r2 >= 0.995;

  return (
    <div className="space-y-6 max-w-7xl mx-auto py-2">
      {/* 1. Top Section: Dataset Context & Execution Mode */}
      <div className="glass-card rounded-2xl p-5 border border-slate-800 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <span className="text-[10px] font-mono uppercase tracking-wider text-slate-400 font-semibold">
              Autonomous Run Summary
            </span>
            <span className="text-slate-600">&bull;</span>
            <span
              className={`text-[9px] uppercase font-mono px-2 py-0.5 rounded font-bold border ${
                isAgentic
                  ? 'bg-indigo-500/15 text-indigo-300 border-indigo-500/30'
                  : 'bg-brand-500/15 text-brand-300 border-brand-500/30'
              }`}
            >
              {isAgentic ? `✦ Agentic Reasoning (${agent_model || 'llama3.1:8b'})` : '⚡ Fast Automation'}
            </span>
          </div>
          <h1 className="text-xl sm:text-2xl font-bold text-white tracking-tight">
            {dataset.filename}
          </h1>
          <p className="text-xs text-slate-300 mt-0.5 max-w-2xl leading-relaxed">
            {analysis.explanation || `Framed as ${pType} task targeting '${targetCol}'.`}
          </p>
        </div>

        <div className="flex items-center gap-2 sm:gap-3 text-center font-mono">
          <div className="px-3 py-1.5 rounded-xl bg-slate-900/80 border border-slate-800">
            <span className="text-[9px] uppercase text-slate-400 block font-sans">Rows</span>
            <span className="text-xs sm:text-sm font-bold text-white">{dataset.num_rows.toLocaleString()}</span>
          </div>
          <div className="px-3 py-1.5 rounded-xl bg-slate-900/80 border border-slate-800">
            <span className="text-[9px] uppercase text-slate-400 block font-sans">Features</span>
            <span className="text-xs sm:text-sm font-bold text-white">{cleaning.usable_features?.length || dataset.num_cols - 1}</span>
          </div>
          <div className="px-3 py-1.5 rounded-xl bg-slate-900/80 border border-slate-800">
            <span className="text-[9px] uppercase text-slate-400 block font-sans">Target</span>
            <span className="text-xs sm:text-sm font-bold text-brand-300 truncate max-w-[100px] block">{targetCol}</span>
          </div>
          <div className="px-3 py-1.5 rounded-xl bg-slate-900/80 border border-slate-800">
            <span className="text-[9px] uppercase text-slate-400 block font-sans">Type</span>
            <span className="text-xs sm:text-sm font-bold text-brand-400 uppercase">{pType.slice(0, 5)}</span>
          </div>
        </div>
      </div>

      {/* Ablation Alert Banner (if agent performed ablation) */}
      {ablation_history && (
        <div className="glass-card rounded-xl p-4 border border-indigo-500/40 bg-indigo-500/10 flex flex-col sm:flex-row sm:items-center justify-between gap-3 text-xs">
          <div className="flex items-center gap-2.5">
            <Sparkles className="w-4 h-4 text-indigo-400 flex-shrink-0" />
            <div>
              <span className="font-semibold text-white">Target Proxy Ablated by AI Agent:</span>
              <span className="text-slate-300 ml-1">
                Candidate models retrained without <code className="text-amber-300 bg-slate-950 px-1.5 py-0.5 rounded font-mono">{ablation_history.ablated_feature}</code>. Post-ablation winner: <strong>{ablation_history.post_ablation_model}</strong> ({ablation_history.post_ablation_score}).
              </span>
            </div>
          </div>
          <button
            onClick={() => setCurrentTab('activity')}
            className="px-3 py-1 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white font-medium text-[11px] whitespace-nowrap transition-colors"
          >
            View Decision Trail
          </button>
        </div>
      )}

      {/* 2. Core 3-Column Answer Grid: Champion Model, Validation Status, Key Discoveries */}
      <div className="grid grid-cols-1 md:grid-cols-12 gap-5 items-stretch">
        {/* Card 1: Champion Model (What model won?) */}
        <div className="md:col-span-5 glass-card rounded-2xl p-5 border border-slate-800 flex flex-col justify-between space-y-4">
          <div>
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider text-amber-400">
                <Trophy className="w-3.5 h-3.5" />
                <span>Winning Model</span>
              </div>
              <span className="text-[10px] font-mono text-slate-500">
                {bestModel.train_time_ms ?? 0}ms train
              </span>
            </div>

            <h2 className="text-xl font-extrabold text-white mt-1">
              {bestModel.model_name || 'N/A'}
            </h2>

            <div className="grid grid-cols-2 gap-2.5 mt-3 font-mono">
              <div className="p-2.5 rounded-xl bg-slate-900/80 border border-slate-800">
                <span className="text-[9px] uppercase font-sans text-slate-400 block font-medium">
                  {pType === 'classification' ? 'Macro F1' : 'R² Score'}
                </span>
                <span className="text-lg font-extrabold text-brand-400">
                  {pType === 'classification' ? bestModel.metrics?.macro_f1 : bestModel.metrics?.r2}
                </span>
              </div>

              <div className="p-2.5 rounded-xl bg-slate-900/80 border border-slate-800">
                <span className="text-[9px] uppercase font-sans text-slate-400 block font-medium">
                  {pType === 'classification' ? 'Accuracy' : 'RMSE'}
                </span>
                <span className="text-lg font-extrabold text-white">
                  {pType === 'classification' ? `${((bestModel.metrics?.accuracy || 0) * 100).toFixed(1)}%` : bestModel.metrics?.rmse}
                </span>
              </div>
            </div>
          </div>

          {/* Baseline Delta Callout */}
          <div className="p-3 rounded-xl bg-slate-900/60 border border-slate-800 text-xs text-slate-300">
            <span className="text-[10px] uppercase font-semibold text-slate-400 block">Baseline Comparison</span>
            <p className="mt-0.5 leading-snug">
              {models.baseline_interpretation || (
                pType === 'classification'
                  ? `Baseline: ${(baseline.score * 100).toFixed(1)}% (+${models.improvement_percentage_points} pp).`
                  : `Baseline RMSE: ${baseline.score}.`
              )}
            </p>
          </div>
        </div>

        {/* Card 2: Validation & Trust (Can I trust the result?) */}
        <div className="md:col-span-3 glass-card rounded-2xl p-5 border border-slate-800 flex flex-col justify-between space-y-4">
          <div>
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider text-slate-300">
                <ShieldCheck className="w-3.5 h-3.5 text-emerald-400" />
                <span>Sanity &amp; Leakage</span>
              </div>
              <StatusBadge status={leakage.status} size="sm" />
            </div>

            <h3 className={`text-sm font-bold mt-2 ${isSuspicious ? 'text-amber-300' : 'text-white'}`}>
              {leakage.headline || (isSuspicious ? 'Very High Performance — Investigation Recommended' : 'Checks Verified')}
            </h3>

            <p className="text-[11px] text-slate-400 mt-1.5 leading-relaxed">
              {leakage.reason}
            </p>
          </div>

          <button
            onClick={() => setCurrentTab('models')}
            className="w-full py-2 px-3 rounded-lg bg-slate-800/80 hover:bg-slate-700/80 border border-slate-700 text-xs text-slate-200 flex items-center justify-center gap-1.5 transition-colors"
          >
            <span>View Benchmark &amp; Audit</span>
            <ArrowRight className="w-3.5 h-3.5" />
          </button>
        </div>

        {/* Card 3: Important Findings (What did the system discover?) */}
        <div className="md:col-span-4 glass-card rounded-2xl p-5 border border-slate-800 flex flex-col justify-between space-y-3">
          <div>
            <div className="flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider text-slate-300 mb-2">
              <Sparkles className="w-3.5 h-3.5 text-brand-400" />
              <span>Key Discoveries</span>
            </div>

            <ul className="space-y-2">
              {eda?.findings?.slice(0, 3).map((f, i) => (
                <li key={i} className="flex items-start gap-2 text-xs text-slate-300 leading-snug">
                  <div className="w-1.5 h-1.5 rounded-full bg-brand-400 mt-1.5 flex-shrink-0" />
                  <span>{f}</span>
                </li>
              ))}
            </ul>
          </div>

          {/* Quick Workspace Jump Links */}
          <div className="grid grid-cols-2 gap-2 pt-2 border-t border-slate-800/80">
            <button
              onClick={() => setCurrentTab('explore')}
              className="py-1.5 px-2 rounded-lg bg-slate-900 hover:bg-slate-800 text-[11px] text-slate-300 border border-slate-800 text-center transition-colors flex items-center justify-center gap-1"
            >
              <BarChart3 className="w-3 h-3 text-brand-400" />
              <span>Explore Data</span>
            </button>
            <button
              onClick={() => setCurrentTab(isAgentic ? 'activity' : 'predict')}
              className="py-1.5 px-2 rounded-lg bg-brand-600 hover:bg-brand-500 text-[11px] text-white font-medium text-center transition-colors flex items-center justify-center gap-1"
            >
              {isAgentic ? <Activity className="w-3 h-3" /> : <Sparkles className="w-3 h-3" />}
              <span>{isAgentic ? 'Agent Activity' : 'Live Predict'}</span>
            </button>
          </div>
        </div>
      </div>

      {/* 3. Compact Activity Stream */}
      <AgentActivityStream
        runMode={run_mode}
        agentTimeline={activity || agent_timeline}
        pipelineStages={pipeline_stages}
        timings={timings}
        agentModel={agent_model}
      />
    </div>
  );
};
