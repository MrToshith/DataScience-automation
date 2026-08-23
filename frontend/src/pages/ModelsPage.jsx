import React from 'react';
import {
  Cpu,
  Trophy,
  ShieldCheck,
  Zap,
  TrendingUp,
  Clock,
  Activity,
  CheckCircle2,
  AlertTriangle,
  FileSpreadsheet,
  AlertCircle
} from 'lucide-react';
import { usePipeline } from '../context/PipelineContext';
import { FeatureImportanceChart } from '../components/charts/FeatureImportanceChart';
import { ConfusionMatrixChart } from '../components/charts/ConfusionMatrixChart';
import { StatusBadge } from '../components/StatusBadge';

export const ModelsPage = () => {
  const { runResult } = usePipeline();

  if (!runResult || !runResult.models) return null;

  const { models, leakage, explainability, analysis } = runResult;
  const bestModel = models.best_model || {};
  const baseline = models.baseline || {};
  const candidateModels = models.models || [];
  const pType = analysis?.problem_type || 'classification';
  const featureImportances = explainability?.top_features || models.feature_importance || [];
  const isSuspicious = bestModel.metrics?.accuracy >= 0.999 || bestModel.metrics?.macro_f1 >= 0.999 || bestModel.metrics?.r2 >= 0.999;

  return (
    <div className="space-y-6 max-w-7xl mx-auto py-2">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-xl sm:text-2xl font-bold text-white tracking-tight flex items-center gap-2.5">
            <Cpu className="w-5 h-5 text-brand-400" />
            Model Selection &amp; Benchmark Leaderboard
          </h1>
          <p className="text-xs text-slate-400 mt-0.5">
            Standardized training of candidate algorithms on identical training partitions and evaluation on untouched holdout data.
          </p>
        </div>
      </div>

      {/* Champion Banner */}
      <div className="glass-card rounded-2xl p-5 border border-amber-500/30 bg-gradient-to-r from-amber-500/10 via-slate-900/80 to-slate-900/80">
        <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
          <div className="flex items-start gap-3.5">
            <div className="w-12 h-12 rounded-xl bg-amber-500/20 border border-amber-500/30 flex items-center justify-center text-amber-400 flex-shrink-0">
              <Trophy className="w-6 h-6" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <span className="text-[10px] font-bold uppercase tracking-wider text-amber-400">Winning Algorithm</span>
                <StatusBadge status="SUCCESS" size="sm" />
              </div>
              <h2 className="text-xl font-extrabold text-white mt-0.5">{bestModel.model_name}</h2>
              <p className="text-xs text-slate-300 mt-1 max-w-xl leading-relaxed">
                {models.agent_reasoning || `Selected as the optimal model balancing generalization score and variance stability.`}
              </p>
            </div>
          </div>

          <div className="flex items-center gap-3 font-mono">
            <div className="px-4 py-2.5 rounded-xl bg-slate-950/80 border border-slate-800 text-center">
              <span className="text-[9px] uppercase font-semibold text-slate-400 block font-sans">
                {pType === 'classification' ? 'Macro F1' : 'R² Score'}
              </span>
              <span className="text-xl font-extrabold text-brand-400">
                {pType === 'classification' ? bestModel.metrics?.macro_f1 : bestModel.metrics?.r2}
              </span>
            </div>

            <div className="px-4 py-2.5 rounded-xl bg-slate-950/80 border border-slate-800 text-center">
              <span className="text-[9px] uppercase font-semibold text-slate-400 block font-sans">
                {pType === 'classification' ? 'Accuracy' : 'RMSE'}
              </span>
              <span className="text-xl font-extrabold text-white">
                {pType === 'classification' ? `${((bestModel.metrics?.accuracy || 0) * 100).toFixed(1)}%` : bestModel.metrics?.rmse}
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* Model Benchmark Leaderboard Table */}
      <div className="glass-card rounded-2xl p-5 border border-slate-800 space-y-3">
        <div className="flex items-center justify-between">
          <h3 className="text-xs font-bold uppercase tracking-wider text-slate-300 flex items-center gap-1.5">
            <Zap className="w-3.5 h-3.5 text-brand-400" />
            Candidate Algorithm Comparison
          </h3>
          <span className="text-xs font-mono text-slate-400">{candidateModels.length} models benchmarked</span>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-xs text-left">
            <thead>
              <tr className="border-b border-slate-800 text-slate-400 uppercase font-semibold text-[10px] tracking-wider">
                <th className="pb-2.5 px-3">Algorithm</th>
                {pType === 'classification' ? (
                  <>
                    <th className="pb-2.5 px-3">Macro F1</th>
                    <th className="pb-2.5 px-3">Accuracy</th>
                    <th className="pb-2.5 px-3">Precision</th>
                    <th className="pb-2.5 px-3">Recall</th>
                    <th className="pb-2.5 px-3">ROC-AUC</th>
                  </>
                ) : (
                  <>
                    <th className="pb-2.5 px-3">R² Score</th>
                    <th className="pb-2.5 px-3">RMSE Error</th>
                    <th className="pb-2.5 px-3">MAE Error</th>
                  </>
                )}
                <th className="pb-2.5 px-3">Training Time</th>
                <th className="pb-2.5 px-3">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 font-mono">
              {candidateModels.map((m) => {
                const isWinner = m.model_name === bestModel.model_name;

                return (
                  <tr
                    key={m.model_name}
                    className={`transition-colors ${
                      isWinner ? 'bg-brand-500/10 font-semibold text-white' : 'hover:bg-slate-900/40 text-slate-300'
                    }`}
                  >
                    <td className="py-3 px-3 font-sans font-medium flex items-center gap-2">
                      {isWinner && <Trophy className="w-3.5 h-3.5 text-amber-400 flex-shrink-0" />}
                      <span className={isWinner ? 'text-brand-300 font-bold' : 'text-slate-200'}>
                        {m.model_name}
                      </span>
                    </td>

                    {pType === 'classification' ? (
                      <>
                        <td className="py-3 px-3 font-bold text-brand-400">{m.metrics?.macro_f1}</td>
                        <td className="py-3 px-3">{(m.metrics?.accuracy * 100).toFixed(1)}%</td>
                        <td className="py-3 px-3 text-slate-400">{m.metrics?.precision}</td>
                        <td className="py-3 px-3 text-slate-400">{m.metrics?.recall}</td>
                        <td className="py-3 px-3 text-slate-400">{m.metrics?.roc_auc ?? 'N/A'}</td>
                      </>
                    ) : (
                      <>
                        <td className="py-3 px-3 font-bold text-brand-400">{m.metrics?.r2}</td>
                        <td className="py-3 px-3">{m.metrics?.rmse}</td>
                        <td className="py-3 px-3 text-slate-400">{m.metrics?.mae}</td>
                      </>
                    )}

                    <td className="py-3 px-3 text-slate-400">{m.train_time_ms}ms</td>
                    <td className="py-3 px-3 font-sans">
                      {isWinner ? (
                        <span className="px-2 py-0.5 rounded-full bg-amber-500/20 text-amber-300 border border-amber-500/30 text-[10px] font-bold">
                          Winner
                        </span>
                      ) : (
                        <span className="px-2 py-0.5 rounded-full bg-slate-800 text-slate-400 text-[10px]">
                          Evaluated
                        </span>
                      )}
                    </td>
                  </tr>
                );
              })}

              {/* Baseline Row */}
              <tr className="bg-slate-900/60 text-slate-400 italic">
                <td className="py-3 px-3 font-sans font-medium">
                  {baseline.strategy || 'Naive Majority Baseline'}
                </td>
                {pType === 'classification' ? (
                  <>
                    <td className="py-3 px-3">{baseline.macro_f1 ?? 'N/A'}</td>
                    <td className="py-3 px-3">{((baseline.score || 0) * 100).toFixed(1)}%</td>
                    <td className="py-3 px-3">-</td>
                    <td className="py-3 px-3">-</td>
                    <td className="py-3 px-3">-</td>
                  </>
                ) : (
                  <>
                    <td className="py-3 px-3">{baseline.r2 ?? 0}</td>
                    <td className="py-3 px-3">{baseline.score}</td>
                    <td className="py-3 px-3">{baseline.mae}</td>
                  </>
                )}
                <td className="py-3 px-3">0ms</td>
                <td className="py-3 px-3 font-sans">
                  <span className="px-2 py-0.5 rounded-full bg-slate-800 text-slate-500 text-[10px]">
                    Baseline
                  </span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      {/* Row: Feature Importance & Leakage/Sanity Audit */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
        {/* Feature Importance Chart */}
        <div className="lg:col-span-7 glass-card rounded-2xl p-5 border border-slate-800 space-y-3">
          <div className="flex items-center justify-between">
            <h3 className="text-xs font-bold uppercase tracking-wider text-slate-300 flex items-center gap-1.5">
              <Activity className="w-3.5 h-3.5 text-brand-400" />
              Feature Importance &amp; Predictive Weights
            </h3>
            <span className="text-[10px] text-slate-400">Relative Weight</span>
          </div>
          <FeatureImportanceChart data={featureImportances} />
        </div>

        {/* Leakage & Model Sanity Audit */}
        <div className="lg:col-span-5 space-y-5">
          <div className="glass-card rounded-2xl p-5 border border-slate-800 space-y-3">
            <div className="flex items-center justify-between">
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-300 flex items-center gap-1.5">
                <ShieldCheck className="w-3.5 h-3.5 text-emerald-400" />
                Data Leakage &amp; Sanity Audit
              </h3>
              <StatusBadge status={leakage.status} size="sm" />
            </div>

            <div className={`p-3 rounded-xl border text-xs ${
              isSuspicious ? 'bg-amber-500/10 border-amber-500/30 text-amber-300' : 'bg-slate-900/80 border-slate-800 text-slate-300'
            }`}>
              <div className="font-semibold text-white mb-0.5">{leakage.headline}</div>
              <p className="text-[11px] text-slate-300 leading-snug">{leakage.reason}</p>
            </div>

            <div className="space-y-2">
              {leakage.checks?.map((chk, idx) => (
                <div key={idx} className="p-2.5 rounded-lg bg-slate-900/60 border border-slate-800 text-xs">
                  <div className="flex items-center justify-between mb-0.5">
                    <span className="font-semibold text-slate-200">{chk.name}</span>
                    {chk.passed ? (
                      <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" />
                    ) : (
                      <AlertTriangle className="w-3.5 h-3.5 text-amber-400" />
                    )}
                  </div>
                  <p className="text-[10px] text-slate-400">{chk.details}</p>
                </div>
              ))}
            </div>
          </div>

          {/* Confusion Matrix (if classification) */}
          {pType === 'classification' && bestModel.confusion_matrix && (
            <div className="glass-card rounded-2xl p-5 border border-slate-800 space-y-3">
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-300 flex items-center gap-1.5">
                <FileSpreadsheet className="w-3.5 h-3.5 text-brand-400" />
                Confusion Matrix ({bestModel.model_name})
              </h3>
              <ConfusionMatrixChart data={bestModel.confusion_matrix} />
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
