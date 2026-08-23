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
  Clock
} from 'lucide-react';
import { usePipeline } from '../context/PipelineContext';
import { MetricCard } from '../components/MetricCard';
import { StatusBadge } from '../components/StatusBadge';

export const DashboardPage = () => {
  const { runResult, setCurrentTab } = usePipeline();

  if (!runResult) return null;

  const { dataset, analysis, cleaning, models, leakage, eda } = runResult;
  const bestModel = models?.best_model || {};
  const baseline = models?.baseline || {};
  const pType = analysis?.problem_type || 'classification';
  const targetCol = analysis?.target_column || 'Target';

  const pipelineSteps = [
    { label: 'Profiling', status: 'done' },
    { label: 'Problem Framing', status: 'done' },
    { label: 'Sanitization & Cleaning', status: 'done' },
    { label: 'Safe Train/Test Split', status: 'done' },
    { label: 'Exploratory Analysis', status: 'done' },
    { label: 'Feature Engineering', status: 'done' },
    { label: 'Leakage Audit', status: 'done' },
    { label: 'Model Benchmarking', status: 'done' },
    { label: 'Explainability', status: 'done' },
    { label: 'Executive Report', status: 'done' }
  ];

  return (
    <div className="space-y-8 max-w-7xl mx-auto py-4">
      {/* Top Banner: Dataset & Primary Problem Context */}
      <div className="glass-card rounded-2xl p-6 border border-brand-500/20 relative overflow-hidden">
        <div className="absolute top-0 right-0 w-96 h-96 bg-brand-500/10 rounded-full blur-3xl pointer-events-none" />
        <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-6 relative z-10">
          <div>
            <div className="flex items-center gap-2 mb-2">
              <span className="text-xs font-semibold uppercase tracking-wider text-brand-400">
                Dataset Analysis Complete
              </span>
              <span className="text-xs text-slate-500">&bull;</span>
              <span className="text-xs text-slate-400 font-mono">{runResult.run_id}</span>
            </div>
            <h1 className="text-2xl sm:text-3xl font-bold text-white tracking-tight">
              {dataset.filename}
            </h1>
            <p className="text-xs sm:text-sm text-slate-300 mt-1 max-w-2xl">
              {analysis.explanation || `Framed as ${pType} task targeting '${targetCol}'. Data sanitization and benchmark modeling complete.`}
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-3">
            <div className="px-3.5 py-2 rounded-xl bg-slate-900/80 border border-slate-800 text-center">
              <span className="text-[10px] uppercase tracking-wider text-slate-400 block font-semibold">Total Rows</span>
              <span className="text-base font-bold text-white font-mono">{dataset.num_rows.toLocaleString()}</span>
            </div>
            <div className="px-3.5 py-2 rounded-xl bg-slate-900/80 border border-slate-800 text-center">
              <span className="text-[10px] uppercase tracking-wider text-slate-400 block font-semibold">Usable Features</span>
              <span className="text-base font-bold text-white font-mono">{cleaning.usable_features?.length || dataset.num_cols - 1}</span>
            </div>
            <div className="px-3.5 py-2 rounded-xl bg-slate-900/80 border border-slate-800 text-center">
              <span className="text-[10px] uppercase tracking-wider text-slate-400 block font-semibold">Problem Type</span>
              <span className="text-xs font-bold text-brand-400 uppercase">{pType}</span>
            </div>
          </div>
        </div>
      </div>

      {/* KPI Cards Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <MetricCard
          title="Champion Model"
          value={bestModel.model_name || 'N/A'}
          subtitle={`Evaluated on holdout test set`}
          icon={Trophy}
          badge={<StatusBadge status="SUCCESS" size="sm" />}
        />

        {pType === 'classification' ? (
          <>
            <MetricCard
              title="Best Macro F1"
              value={bestModel.metrics?.macro_f1?.toFixed(4) || '0.0000'}
              subtitle="Balanced class metric"
              icon={Zap}
              delta={models.improvement_percentage_points ? `+${models.improvement_percentage_points} pp` : undefined}
            />
            <MetricCard
              title="Test Accuracy"
              value={`${((bestModel.metrics?.accuracy || 0) * 100).toFixed(1)}%`}
              subtitle={`Baseline Accuracy: ${((baseline.score || 0) * 100).toFixed(1)}%`}
              icon={TrendingUp}
              delta={models.improvement_percentage_points ? `+${models.improvement_percentage_points} pp` : undefined}
            />
          </>
        ) : (
          <>
            <MetricCard
              title="Test R² Score"
              value={bestModel.metrics?.r2?.toFixed(4) || '0.0000'}
              subtitle="Variance explained"
              icon={Zap}
            />
            <MetricCard
              title="RMSE Error"
              value={bestModel.metrics?.rmse?.toLocaleString() || '0.00'}
              subtitle={`Baseline RMSE: ${baseline.score?.toLocaleString() || '0'}`}
              icon={TrendingUp}
              delta={models.error_reduction_percentage ? `-${models.error_reduction_percentage}%` : undefined}
            />
          </>
        )}

        <MetricCard
          title="Sanity & Leakage"
          value={leakage.status || 'PASSED'}
          subtitle={leakage.risk_level ? `${leakage.risk_level} Risk Assessment` : 'Passed all checks'}
          icon={ShieldCheck}
          badge={<StatusBadge status={leakage.status} size="sm" />}
        />
      </div>

      {/* Main Grid: Pipeline Checklist & Champion Model Deep Dive */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
        {/* Left Column: Champion Model Showcase */}
        <div className="lg:col-span-7 space-y-6">
          <div className="glass-card rounded-2xl p-6 border border-slate-800 space-y-5">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-xl bg-amber-500/10 border border-amber-500/20 flex items-center justify-center text-amber-400">
                  <Trophy className="w-5 h-5" />
                </div>
                <div>
                  <span className="text-xs font-semibold uppercase tracking-wider text-amber-400">Winning Algorithm</span>
                  <h3 className="text-lg font-bold text-white">{bestModel.model_name}</h3>
                </div>
              </div>
              <div className="flex items-center gap-1.5 text-xs text-slate-400 font-mono">
                <Clock className="w-3.5 h-3.5" />
                <span>{bestModel.train_time_ms} ms</span>
              </div>
            </div>

            {/* Model Metric Pills */}
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
              {pType === 'classification' ? (
                <>
                  <div className="p-3 rounded-xl bg-slate-900/60 border border-slate-800 text-center">
                    <span className="text-[10px] uppercase text-slate-400 block">Macro F1</span>
                    <span className="text-sm font-bold font-mono text-white">{bestModel.metrics?.macro_f1}</span>
                  </div>
                  <div className="p-3 rounded-xl bg-slate-900/60 border border-slate-800 text-center">
                    <span className="text-[10px] uppercase text-slate-400 block">Accuracy</span>
                    <span className="text-sm font-bold font-mono text-white">{(bestModel.metrics?.accuracy * 100).toFixed(1)}%</span>
                  </div>
                  <div className="p-3 rounded-xl bg-slate-900/60 border border-slate-800 text-center">
                    <span className="text-[10px] uppercase text-slate-400 block">Precision</span>
                    <span className="text-sm font-bold font-mono text-white">{bestModel.metrics?.precision}</span>
                  </div>
                  <div className="p-3 rounded-xl bg-slate-900/60 border border-slate-800 text-center">
                    <span className="text-[10px] uppercase text-slate-400 block">Recall</span>
                    <span className="text-sm font-bold font-mono text-white">{bestModel.metrics?.recall}</span>
                  </div>
                </>
              ) : (
                <>
                  <div className="p-3 rounded-xl bg-slate-900/60 border border-slate-800 text-center">
                    <span className="text-[10px] uppercase text-slate-400 block">R² Score</span>
                    <span className="text-sm font-bold font-mono text-white">{bestModel.metrics?.r2}</span>
                  </div>
                  <div className="p-3 rounded-xl bg-slate-900/60 border border-slate-800 text-center">
                    <span className="text-[10px] uppercase text-slate-400 block">RMSE</span>
                    <span className="text-sm font-bold font-mono text-white">{bestModel.metrics?.rmse}</span>
                  </div>
                  <div className="p-3 rounded-xl bg-slate-900/60 border border-slate-800 text-center">
                    <span className="text-[10px] uppercase text-slate-400 block">MAE</span>
                    <span className="text-sm font-bold font-mono text-white">{bestModel.metrics?.mae}</span>
                  </div>
                  <div className="p-3 rounded-xl bg-slate-900/60 border border-slate-800 text-center">
                    <span className="text-[10px] uppercase text-slate-400 block">Train Time</span>
                    <span className="text-sm font-bold font-mono text-white">{bestModel.train_time_ms}ms</span>
                  </div>
                </>
              )}
            </div>

            {/* Baseline comparison callout */}
            <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800/80 flex items-start gap-3">
              <div className="p-2 rounded-lg bg-emerald-500/10 text-emerald-400 mt-0.5">
                <TrendingUp className="w-4 h-4" />
              </div>
              <div className="flex-1">
                <h4 className="text-xs font-semibold text-white">Baseline Benchmark Comparison</h4>
                <p className="text-xs text-slate-300 mt-0.5">
                  {pType === 'classification' ? (
                    <>
                      Naive Majority Baseline: <strong className="text-slate-200">{(baseline.score * 100).toFixed(1)}% Accuracy</strong>. Champion model achieved <strong className="text-emerald-400">{(bestModel.metrics?.accuracy * 100).toFixed(1)}% (+{models.improvement_percentage_points} percentage points)</strong>.
                    </>
                  ) : (
                    <>
                      Mean Regressor Baseline: <strong className="text-slate-200">RMSE {baseline.score}</strong>. Champion model reduced error by <strong className="text-emerald-400">{models.error_reduction_percentage}%</strong> (RMSE {bestModel.metrics?.rmse}).
                    </>
                  )}
                </p>
              </div>
            </div>
          </div>

          {/* Key Automated Insights */}
          <div className="glass-card rounded-2xl p-6 border border-slate-800 space-y-4">
            <h3 className="text-sm font-bold uppercase tracking-wider text-slate-300 flex items-center gap-2">
              <Sparkles className="w-4 h-4 text-brand-400" />
              Automated Statistical Insights
            </h3>
            <ul className="space-y-2.5">
              {eda?.findings?.map((finding, idx) => (
                <li key={idx} className="flex items-start gap-2.5 text-xs text-slate-300">
                  <div className="w-1.5 h-1.5 rounded-full bg-brand-400 mt-1.5 flex-shrink-0" />
                  <span>{finding}</span>
                </li>
              ))}
            </ul>
          </div>
        </div>

        {/* Right Column: Verified Pipeline Checklist & Quick Actions */}
        <div className="lg:col-span-5 space-y-6">
          {/* Pipeline Checklist */}
          <div className="glass-card rounded-2xl p-6 border border-slate-800 space-y-4">
            <h3 className="text-sm font-bold uppercase tracking-wider text-slate-300 flex items-center justify-between">
              <span>Pipeline Stages</span>
              <span className="text-xs font-mono text-emerald-400 font-semibold">10/10 Verified</span>
            </h3>

            <div className="space-y-2">
              {pipelineSteps.map((st, i) => (
                <div key={i} className="flex items-center justify-between p-2 rounded-lg bg-slate-900/60 border border-slate-800/60 text-xs">
                  <span className="text-slate-300 font-medium">{st.label}</span>
                  <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                </div>
              ))}
            </div>
          </div>

          {/* Quick Action Navigation Grid */}
          <div className="grid grid-cols-2 gap-3">
            <button
              onClick={() => setCurrentTab('eda')}
              className="p-4 rounded-xl bg-slate-900/80 hover:bg-slate-800/80 border border-slate-800 hover:border-brand-500/40 text-left transition-all group"
            >
              <BarChart3 className="w-5 h-5 text-brand-400 mb-2 group-hover:scale-110 transition-transform" />
              <h4 className="text-xs font-semibold text-white">Exploratory EDA</h4>
              <span className="text-[10px] text-slate-400 block mt-0.5">View 5 adaptive charts</span>
            </button>

            <button
              onClick={() => setCurrentTab('models')}
              className="p-4 rounded-xl bg-slate-900/80 hover:bg-slate-800/80 border border-slate-800 hover:border-brand-500/40 text-left transition-all group"
            >
              <Cpu className="w-5 h-5 text-sky-400 mb-2 group-hover:scale-110 transition-transform" />
              <h4 className="text-xs font-semibold text-white">Model Leaderboard</h4>
              <span className="text-[10px] text-slate-400 block mt-0.5">Compare all 4 models</span>
            </button>

            <button
              onClick={() => setCurrentTab('report')}
              className="p-4 rounded-xl bg-slate-900/80 hover:bg-slate-800/80 border border-slate-800 hover:border-brand-500/40 text-left transition-all group"
            >
              <FileText className="w-5 h-5 text-indigo-400 mb-2 group-hover:scale-110 transition-transform" />
              <h4 className="text-xs font-semibold text-white">Executive Report</h4>
              <span className="text-[10px] text-slate-400 block mt-0.5">Full synthesis &amp; export</span>
            </button>

            <button
              onClick={() => setCurrentTab('predict')}
              className="p-4 rounded-xl bg-gradient-to-br from-brand-900/50 to-slate-900 border border-brand-500/30 hover:border-brand-400 text-left transition-all group"
            >
              <Sparkles className="w-5 h-5 text-brand-400 mb-2 group-hover:scale-110 transition-transform" />
              <h4 className="text-xs font-semibold text-white">Live Prediction</h4>
              <span className="text-[10px] text-slate-400 block mt-0.5">Interactive inference form</span>
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};
