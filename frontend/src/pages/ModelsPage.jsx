import React, { useState } from 'react';
import {
  Cpu,
  Trophy,
  ShieldCheck,
  AlertTriangle,
  Table,
  BarChart3,
  CheckCircle2,
  XCircle,
  HelpCircle,
  ChevronDown,
  ChevronUp,
  Info
} from 'lucide-react';
import { usePipeline } from '../context/PipelineContext';
import { StatusBadge } from '../components/StatusBadge';
import { FeatureImportanceChart } from '../components/charts/FeatureImportanceChart';
import { ConfusionMatrixChart } from '../components/charts/ConfusionMatrixChart';

export const ModelsPage = () => {
  const { runResult } = usePipeline();
  const [showChecklist, setShowChecklist] = useState(false);

  if (!runResult || !runResult.models) return null;

  const { models, leakage, analysis } = runResult;
  const bestModel = models.best_model || {};
  const baseline = models.baseline || {};
  const allModels = models.models || [];
  const pType = analysis?.problem_type || 'classification';
  const targetCol = analysis?.target_column || 'Target';

  const isSuspicious = bestModel.metrics?.accuracy >= 0.995 || bestModel.metrics?.macro_f1 >= 0.995 || bestModel.metrics?.r2 >= 0.995;

  return (
    <div className="space-y-6 max-w-5xl mx-auto py-2">
      {/* Header */}
      <div>
        <h1 className="text-xl sm:text-2xl font-bold text-white tracking-tight flex items-center gap-2">
          <Cpu className="w-5 h-5 text-sky-400" />
          Model Benchmarking &amp; Validation
        </h1>
        <p className="text-xs text-slate-400 mt-0.5">
          Comparative evaluation of candidate algorithms on isolated holdout data with sanity checks.
        </p>
      </div>

      {/* 1. Champion Summary Card */}
      <div className="p-6 rounded-2xl bg-slate-900/60 border border-slate-800/80 flex flex-col md:flex-row md:items-center justify-between gap-5">
        <div>
          <div className="flex items-center gap-2 mb-1.5">
            <span className="text-xs font-semibold text-amber-400 flex items-center gap-1.5">
              <Trophy className="w-4 h-4" />
              Champion model
            </span>
            <span className="text-slate-600">&bull;</span>
            <span className="text-xs text-slate-400 font-mono">Holdout evaluated</span>
          </div>

          <h2 className="text-2xl font-extrabold text-white">
            {bestModel.model_name || 'Winning Model'}
          </h2>

          <p className="text-xs text-slate-300 mt-1 max-w-xl leading-relaxed">
            {bestModel.selection_reason || `Outperformed all candidate algorithms on holdout test evaluation.`}
          </p>

          <div className="mt-3 text-xs text-slate-400">
            {models.baseline_interpretation || (
              pType === 'classification'
                ? `Baseline majority class accuracy is ${(baseline.score * 100).toFixed(1)}% (+${models.improvement_percentage_points} pp improvement).`
                : `Baseline mean predictor RMSE is ${baseline.score}.`
            )}
          </div>
        </div>

        <div className="flex items-center gap-3 font-mono">
          <div className="px-4 py-3 rounded-xl bg-slate-950/80 border border-slate-800 text-center">
            <span className="text-[10px] font-sans text-slate-400 block">
              {pType === 'classification' ? 'Macro F1' : 'R² Score'}
            </span>
            <span className="text-xl font-bold text-sky-400">
              {pType === 'classification' ? bestModel.metrics?.macro_f1 : bestModel.metrics?.r2}
            </span>
          </div>

          <div className="px-4 py-3 rounded-xl bg-slate-950/80 border border-slate-800 text-center">
            <span className="text-[10px] font-sans text-slate-400 block">
              {pType === 'classification' ? 'Accuracy' : 'RMSE'}
            </span>
            <span className="text-xl font-bold text-white">
              {pType === 'classification' ? `${((bestModel.metrics?.accuracy || 0) * 100).toFixed(1)}%` : bestModel.metrics?.rmse}
            </span>
          </div>
        </div>
      </div>

      {/* 2. Reliability Notice (prominent if suspicious or warnings) */}
      {isSuspicious ? (
        <div className="p-5 rounded-2xl bg-amber-500/10 border border-amber-500/30 space-y-2">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold text-amber-300 flex items-center gap-1.5">
              <AlertTriangle className="w-4 h-4 text-amber-400" />
              Very High Performance — Investigation Recommended
            </span>
            <StatusBadge status="WARNING" size="sm" />
          </div>
          <p className="text-xs text-amber-200/90 leading-relaxed">
            This result is unusually strong ({((bestModel.metrics?.accuracy || 0) * 100).toFixed(1)}% accuracy / {bestModel.metrics?.macro_f1} F1). The pipeline verified no direct target column contamination, but the result should be reviewed for possible surrogate proxy variables or dataset-specific effects.
          </p>
        </div>
      ) : leakage.status !== 'PASSED' ? (
        <div className="p-5 rounded-2xl bg-amber-500/10 border border-amber-500/30 space-y-2">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold text-amber-300 flex items-center gap-1.5">
              <AlertTriangle className="w-4 h-4 text-amber-400" />
              {leakage.headline || 'Validation Notice'}
            </span>
            <StatusBadge status={leakage.status} size="sm" />
          </div>
          <p className="text-xs text-amber-200/90 leading-relaxed">
            {leakage.reason}
          </p>
        </div>
      ) : (
        <div className="p-4 rounded-xl bg-slate-900/60 border border-slate-800/80 flex items-center justify-between text-xs text-slate-300">
          <div className="flex items-center gap-2">
            <ShieldCheck className="w-4 h-4 text-emerald-400" />
            <span>Holdout split integrity, target isolation, and feature bounds verified.</span>
          </div>
          <StatusBadge status="PASSED" size="sm" />
        </div>
      )}

      {/* 3. Model Benchmark Comparison Leaderboard */}
      <div className="p-5 rounded-2xl bg-slate-900/60 border border-slate-800/80 space-y-3">
        <span className="text-xs font-semibold text-slate-200 flex items-center gap-1.5">
          <Table className="w-4 h-4 text-sky-400" />
          Holdout Evaluation Leaderboard
        </span>

        <div className="overflow-x-auto">
          <table className="w-full text-xs text-left">
            <thead>
              <tr className="border-b border-slate-800 text-slate-400 uppercase text-[10px] font-semibold tracking-wider">
                <th className="pb-2.5 px-3">Algorithm</th>
                <th className="pb-2.5 px-3">Primary Metric</th>
                <th className="pb-2.5 px-3">{pType === 'classification' ? 'Accuracy' : 'R² Score'}</th>
                <th className="pb-2.5 px-3">{pType === 'classification' ? 'Precision (Macro)' : 'MAE'}</th>
                <th className="pb-2.5 px-3">{pType === 'classification' ? 'Recall (Macro)' : 'MSE'}</th>
                <th className="pb-2.5 px-3">Training Time</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 font-mono">
              {allModels.map((m) => {
                const isWinner = m.is_best || m.model_name === bestModel.model_name;

                return (
                  <tr
                    key={m.model_name}
                    className={`transition-colors ${isWinner ? 'bg-sky-500/10 font-semibold' : 'hover:bg-slate-950/40'}`}
                  >
                    <td className="py-3 px-3 flex items-center gap-2 text-white">
                      {isWinner && <Trophy className="w-3.5 h-3.5 text-amber-400 flex-shrink-0" />}
                      <span>{m.model_name}</span>
                      {isWinner && (
                        <span className="px-1.5 py-0.5 rounded bg-sky-500/20 text-sky-300 text-[9px] font-sans font-medium">
                          Winner
                        </span>
                      )}
                    </td>

                    <td className="py-3 px-3 text-sky-400 font-bold">
                      {pType === 'classification' ? m.metrics?.macro_f1 : m.metrics?.rmse}
                    </td>

                    <td className="py-3 px-3 text-slate-300">
                      {pType === 'classification' ? `${((m.metrics?.accuracy || 0) * 100).toFixed(1)}%` : m.metrics?.r2}
                    </td>

                    <td className="py-3 px-3 text-slate-400">
                      {pType === 'classification' ? m.metrics?.macro_precision : m.metrics?.mae}
                    </td>

                    <td className="py-3 px-3 text-slate-400">
                      {pType === 'classification' ? m.metrics?.macro_recall : m.metrics?.mse}
                    </td>

                    <td className="py-3 px-3 text-slate-500 font-sans text-[11px]">
                      {m.train_time_ms ?? 0}ms
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>

      {/* 4. Supporting Diagnostic Evidence (Feature Importance & Confusion Matrix / Residuals) */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        {/* Feature Importance */}
        {models.feature_importance && models.feature_importance.length > 0 && (
          <div className="p-5 rounded-2xl bg-slate-900/60 border border-slate-800/80 space-y-3">
            <div>
              <h3 className="text-xs font-semibold text-white">
                Global Feature Importance
              </h3>
              <p className="text-[11px] text-slate-400 mt-0.5">
                Relative predictive weight of input features in the winning algorithm. (Global statistical importance, not causal attribution).
              </p>
            </div>
            <FeatureImportanceChart data={models.feature_importance} />
          </div>
        )}

        {/* Confusion Matrix (Classification) */}
        {pType === 'classification' && bestModel.confusion_matrix && (
          <div className="p-5 rounded-2xl bg-slate-900/60 border border-slate-800/80 space-y-3">
            <div>
              <h3 className="text-xs font-semibold text-white">
                Holdout Confusion Matrix
              </h3>
              <p className="text-[11px] text-slate-400 mt-0.5">
                Observed vs predicted class frequencies on holdout test set.
              </p>
            </div>
            <ConfusionMatrixChart
              data={bestModel.confusion_matrix}
              classes={bestModel.classes || []}
            />
          </div>
        )}

        {/* Residuals (Regression) */}
        {pType === 'regression' && bestModel.residuals && (
          <div className="p-5 rounded-2xl bg-slate-900/60 border border-slate-800/80 space-y-3">
            <div>
              <h3 className="text-xs font-semibold text-white">
                Residual Distribution Summary
              </h3>
              <p className="text-[11px] text-slate-400 mt-0.5">
                Holdout prediction error distribution statistics.
              </p>
            </div>
            <div className="grid grid-cols-2 sm:grid-cols-3 gap-3 font-mono pt-2">
              <div className="p-3 rounded-xl bg-slate-950/80 border border-slate-800">
                <span className="text-[10px] text-slate-400 font-sans block">Mean Error</span>
                <span className="text-sm font-semibold text-white">{bestModel.residuals.mean_residual}</span>
              </div>
              <div className="p-3 rounded-xl bg-slate-950/80 border border-slate-800">
                <span className="text-[10px] text-slate-400 font-sans block">Std Error</span>
                <span className="text-sm font-semibold text-white">{bestModel.residuals.std_residual}</span>
              </div>
              <div className="p-3 rounded-xl bg-slate-950/80 border border-slate-800">
                <span className="text-[10px] text-slate-400 font-sans block">Max Error</span>
                <span className="text-sm font-semibold text-white">{bestModel.residuals.max_error}</span>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* 5. Collapsible Validation Checklist */}
      {leakage.checks && leakage.checks.length > 0 && (
        <div className="p-5 rounded-2xl bg-slate-900/60 border border-slate-800/80 space-y-3">
          <div
            className="flex items-center justify-between cursor-pointer"
            onClick={() => setShowChecklist(!showChecklist)}
          >
            <span className="text-xs font-semibold text-slate-200 flex items-center gap-1.5">
              <ShieldCheck className="w-4 h-4 text-sky-400" />
              Automated Data Science Validation Checklist ({leakage.checks.length} checks)
            </span>
            <button className="text-xs text-slate-400 hover:text-white flex items-center gap-1">
              <span>{showChecklist ? 'Hide checklist' : 'Show checklist'}</span>
              {showChecklist ? <ChevronUp className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5" />}
            </button>
          </div>

          {showChecklist && (
            <div className="space-y-2 pt-2">
              {leakage.checks.map((chk, i) => (
                <div
                  key={i}
                  className={`p-3 rounded-xl border text-xs flex items-start justify-between gap-3 ${
                    chk.passed
                      ? 'bg-slate-950/60 border-slate-800/80 text-slate-300'
                      : 'bg-amber-500/10 border-amber-500/30 text-amber-200'
                  }`}
                >
                  <div className="flex items-start gap-2.5">
                    {chk.passed ? (
                      <CheckCircle2 className="w-4 h-4 text-emerald-400 flex-shrink-0 mt-0.5" />
                    ) : (
                      <AlertTriangle className="w-4 h-4 text-amber-400 flex-shrink-0 mt-0.5" />
                    )}
                    <div>
                      <h4 className="font-semibold text-white">{chk.name}</h4>
                      <p className="text-[11px] text-slate-400 mt-0.5">{chk.detail}</p>
                    </div>
                  </div>
                  <span
                    className={`px-2 py-0.5 rounded text-[10px] font-mono font-medium ${
                      chk.passed ? 'text-emerald-400 bg-emerald-500/10' : 'text-amber-400 bg-amber-500/10'
                    }`}
                  >
                    {chk.passed ? 'PASSED' : 'FLAGGED'}
                  </span>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
};
