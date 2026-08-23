import React from 'react';
import {
  BarChart3,
  Sparkles,
  PieChart,
  Grid,
  Activity,
  Flame
} from 'lucide-react';
import { usePipeline } from '../context/PipelineContext';
import { TargetDistChart } from '../components/charts/TargetDistChart';
import { CorrelationHeatmap } from '../components/charts/CorrelationHeatmap';
import { FeatureDistChart } from '../components/charts/FeatureDistChart';
import { FeatureVsTargetChart } from '../components/charts/FeatureVsTargetChart';

export const EDAPage = () => {
  const { runResult } = usePipeline();

  if (!runResult || !runResult.eda) return null;

  const { eda, analysis } = runResult;
  const pType = analysis?.problem_type || 'classification';
  const targetCol = analysis?.target_column || 'Target';

  return (
    <div className="space-y-8 max-w-7xl mx-auto py-4">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-white tracking-tight flex items-center gap-2.5">
            <BarChart3 className="w-6 h-6 text-brand-400" />
            Exploratory Data Analysis
          </h1>
          <p className="text-xs sm:text-sm text-slate-400 mt-1">
            Automated visual exploration of target distributions, collinearity matrices, and feature interactions.
          </p>
        </div>
      </div>

      {/* Statistical Findings Banner */}
      {eda.findings && eda.findings.length > 0 && (
        <div className="glass-card rounded-2xl p-6 border border-brand-500/30 space-y-3">
          <h3 className="text-sm font-bold uppercase tracking-wider text-brand-300 flex items-center gap-2">
            <Sparkles className="w-4 h-4 text-brand-400" />
            EDA Agent Key Observations
          </h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            {eda.findings.map((f, idx) => (
              <div key={idx} className="flex items-start gap-2.5 p-3 rounded-xl bg-slate-900/60 border border-slate-800 text-xs text-slate-200">
                <div className="w-2 h-2 rounded-full bg-brand-400 mt-1.5 flex-shrink-0" />
                <span>{f}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Row 1: Target Distribution & Feature vs Target */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Target Distribution */}
        <div className="glass-card rounded-2xl p-6 border border-slate-800 space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <PieChart className="w-4 h-4 text-brand-400" />
              <h3 className="text-sm font-bold uppercase tracking-wider text-white">
                Target Distribution ({targetCol})
              </h3>
            </div>
            <span className="text-[10px] uppercase font-mono px-2 py-0.5 rounded bg-brand-500/20 text-brand-300">
              {pType}
            </span>
          </div>
          <TargetDistChart data={eda.target_distribution} problemType={pType} />
        </div>

        {/* Feature vs Target Relationship */}
        <div className="glass-card rounded-2xl p-6 border border-slate-800 space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Activity className="w-4 h-4 text-sky-400" />
              <h3 className="text-sm font-bold uppercase tracking-wider text-white">
                Feature vs Target Relationship
              </h3>
            </div>
            <span className="text-[10px] text-slate-400">Class Stratification</span>
          </div>
          <FeatureVsTargetChart data={eda.feature_vs_target} problemType={pType} />
        </div>
      </div>

      {/* Row 2: Correlation Heatmap Matrix */}
      <div className="glass-card rounded-2xl p-6 border border-slate-800 space-y-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Flame className="w-4 h-4 text-amber-400" />
            <h3 className="text-sm font-bold uppercase tracking-wider text-white">
              Correlation Matrix &amp; Collinearity
            </h3>
          </div>
          <span className="text-xs text-slate-400 font-mono">Pearson Correlation (r)</span>
        </div>
        <CorrelationHeatmap data={eda.correlation_matrix} topPairs={eda.top_correlations} />
      </div>

      {/* Row 3: Numeric Feature Distributions */}
      {eda.numeric_distributions && eda.numeric_distributions.length > 0 && (
        <div className="space-y-4">
          <div className="flex items-center gap-2">
            <Grid className="w-4 h-4 text-brand-400" />
            <h3 className="text-sm font-bold uppercase tracking-wider text-slate-300">
              Feature Shape &amp; Skewness Distributions
            </h3>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            {eda.numeric_distributions.map((featData, i) => (
              <FeatureDistChart key={i} featureData={featData} />
            ))}
          </div>
        </div>
      )}
    </div>
  );
};
