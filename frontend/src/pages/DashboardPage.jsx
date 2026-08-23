import React from 'react';
import {
  Trophy,
  ShieldCheck,
  Sparkles,
  BarChart3,
  Cpu,
  ArrowRight,
  AlertTriangle,
  FileSpreadsheet
} from 'lucide-react';
import { usePipeline } from '../context/PipelineContext';
import { StatusBadge } from '../components/StatusBadge';

export const DashboardPage = () => {
  const { runResult, setCurrentTab } = usePipeline();

  if (!runResult) return null;

  const {
    dataset,
    analysis,
    cleaning,
    models,
    leakage,
    eda
  } = runResult;

  const bestModel = models?.best_model || {};
  const baseline = models?.baseline || {};
  const pType = analysis?.problem_type || 'classification';
  const targetCol = analysis?.target_column || 'Target';

  const isSuspicious = bestModel.metrics?.accuracy >= 0.995 || bestModel.metrics?.macro_f1 >= 0.995 || bestModel.metrics?.r2 >= 0.995;

  return (
    <div className="space-y-6 max-w-5xl mx-auto py-2">
      {/* 1. Page Header */}
      <div className="p-6 rounded-2xl bg-slate-900/60 border border-slate-800/80 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <span className="text-[11px] font-medium text-slate-400">
            Analysis Overview
          </span>
          <h1 className="text-2xl font-bold text-white tracking-tight mt-0.5">
            {dataset.filename}
          </h1>
          <p className="text-xs text-slate-300 mt-1 max-w-xl leading-relaxed">
            {pType === 'classification'
              ? `Framed as a classification task targeting '${targetCol}'.`
              : `Framed as a regression task targeting continuous '${targetCol}'.`}
          </p>
        </div>

        <div className="flex items-center gap-2 sm:gap-4 font-mono text-center">
          <div className="px-3.5 py-2 rounded-xl bg-slate-950/80 border border-slate-800">
            <span className="text-[10px] text-slate-400 font-sans block">Rows</span>
            <span className="text-sm font-semibold text-white">{dataset.num_rows.toLocaleString()}</span>
          </div>
          <div className="px-3.5 py-2 rounded-xl bg-slate-950/80 border border-slate-800">
            <span className="text-[10px] text-slate-400 font-sans block">Features</span>
            <span className="text-sm font-semibold text-white">{cleaning.usable_features?.length || dataset.num_cols - 1}</span>
          </div>
          <div className="px-3.5 py-2 rounded-xl bg-slate-950/80 border border-slate-800">
            <span className="text-[10px] text-slate-400 font-sans block">Task</span>
            <span className="text-sm font-semibold text-sky-400 capitalize">{pType}</span>
          </div>
        </div>
      </div>

      {/* 2. Core Grid: Winning Model & Reliability Status */}
      <div className="grid grid-cols-1 md:grid-cols-12 gap-5 items-stretch">
        {/* Best Model Card */}
        <div className="md:col-span-7 p-6 rounded-2xl bg-slate-900/60 border border-slate-800/80 flex flex-col justify-between space-y-4">
          <div>
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold text-sky-400 flex items-center gap-1.5">
                <Trophy className="w-4 h-4 text-amber-400" />
                Winning model
              </span>
              <span className="text-[11px] font-mono text-slate-500">
                {bestModel.train_time_ms ?? 0}ms training
              </span>
            </div>

            <h2 className="text-xl font-bold text-white mt-1.5">
              {bestModel.model_name || 'Model'}
            </h2>

            <div className="grid grid-cols-2 gap-3 mt-3.5 font-mono">
              <div className="p-3 rounded-xl bg-slate-950/70 border border-slate-800/80">
                <span className="text-[10px] font-sans text-slate-400 block">
                  {pType === 'classification' ? 'Macro F1' : 'R² Score'}
                </span>
                <span className="text-xl font-bold text-sky-400">
                  {pType === 'classification' ? bestModel.metrics?.macro_f1 : bestModel.metrics?.r2}
                </span>
              </div>

              <div className="p-3 rounded-xl bg-slate-950/70 border border-slate-800/80">
                <span className="text-[10px] font-sans text-slate-400 block">
                  {pType === 'classification' ? 'Accuracy' : 'RMSE Error'}
                </span>
                <span className="text-xl font-bold text-white">
                  {pType === 'classification' ? `${((bestModel.metrics?.accuracy || 0) * 100).toFixed(1)}%` : bestModel.metrics?.rmse}
                </span>
              </div>
            </div>
          </div>

          {/* Baseline Delta Callout */}
          <div className="p-3 rounded-xl bg-slate-950/40 border border-slate-800/60 text-xs text-slate-300">
            <span className="text-[10px] text-slate-400 font-medium block">Baseline comparison</span>
            <p className="mt-0.5 leading-snug">
              {models.baseline_interpretation || (
                pType === 'classification'
                  ? `Baseline: ${(baseline.score * 100).toFixed(1)}% (+${models.improvement_percentage_points} pp).`
                  : `Baseline RMSE: ${baseline.score}.`
              )}
            </p>
          </div>
        </div>

        {/* Validation & Reliability Status */}
        <div className="md:col-span-5 p-6 rounded-2xl bg-slate-900/60 border border-slate-800/80 flex flex-col justify-between space-y-4">
          <div>
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold text-slate-300 flex items-center gap-1.5">
                <ShieldCheck className="w-4 h-4 text-emerald-400" />
                Reliability &amp; sanity
              </span>
              <StatusBadge status={leakage.status} size="sm" />
            </div>

            <h3 className={`text-sm font-semibold mt-2.5 ${isSuspicious ? 'text-amber-300' : 'text-white'}`}>
              {leakage.headline || (isSuspicious ? 'Very High Performance — Investigation Recommended' : 'Checks Verified')}
            </h3>

            <p className="text-xs text-slate-400 mt-1.5 leading-relaxed">
              {leakage.reason}
            </p>
          </div>

          <button
            onClick={() => setCurrentTab('models')}
            className="w-full py-2 px-3 rounded-xl bg-slate-800/70 hover:bg-slate-800 text-xs text-slate-200 border border-slate-700/60 flex items-center justify-center gap-1.5 transition-colors"
          >
            <span>Review full validation audit</span>
            <ArrowRight className="w-3.5 h-3.5" />
          </button>
        </div>
      </div>

      {/* 3. Key Findings & Next Actions Grid */}
      <div className="grid grid-cols-1 md:grid-cols-12 gap-5">
        {/* Key Findings */}
        <div className="md:col-span-7 p-6 rounded-2xl bg-slate-900/60 border border-slate-800/80 space-y-3">
          <span className="text-xs font-semibold text-slate-300 flex items-center gap-1.5">
            <Sparkles className="w-4 h-4 text-sky-400" />
            Key findings
          </span>

          <ul className="space-y-2.5">
            {eda?.findings?.slice(0, 3).map((f, i) => (
              <li key={i} className="flex items-start gap-2 text-xs text-slate-300 leading-snug">
                <div className="w-1.5 h-1.5 rounded-full bg-sky-400 mt-1.5 flex-shrink-0" />
                <span>{f}</span>
              </li>
            ))}
          </ul>
        </div>

        {/* Quick Next Actions */}
        <div className="md:col-span-5 p-6 rounded-2xl bg-slate-900/60 border border-slate-800/80 flex flex-col justify-between space-y-3">
          <div>
            <span className="text-xs font-semibold text-slate-300 block mb-1">
              Next actions
            </span>
            <p className="text-xs text-slate-400">
              Explore visual distributions, inspect candidate model comparisons, or make real-time predictions.
            </p>
          </div>

          <div className="grid grid-cols-2 gap-2 pt-1">
            <button
              onClick={() => setCurrentTab('explore')}
              className="py-2 px-3 rounded-xl bg-slate-800/80 hover:bg-slate-800 text-xs text-slate-200 border border-slate-700/60 transition-colors flex items-center justify-center gap-1.5"
            >
              <BarChart3 className="w-3.5 h-3.5 text-sky-400" />
              <span>Explore data</span>
            </button>
            <button
              onClick={() => setCurrentTab('predict')}
              className="py-2 px-3 rounded-xl bg-sky-600 hover:bg-sky-500 text-xs text-white font-medium transition-colors flex items-center justify-center gap-1.5 shadow-sm"
            >
              <Sparkles className="w-3.5 h-3.5" />
              <span>Make prediction</span>
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};
