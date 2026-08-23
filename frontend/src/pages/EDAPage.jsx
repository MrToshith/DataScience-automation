import React from 'react';
import {
  BarChart3,
  TrendingUp,
  Activity,
  Layers,
  Sparkles,
  Info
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
  const targetCol = analysis?.target_column || 'Target';
  const pType = analysis?.problem_type || 'classification';
  const numericDists = eda.numeric_distributions || [];
  const findings = eda.findings || [];

  return (
    <div className="space-y-6 max-w-5xl mx-auto py-2">
      {/* Header */}
      <div>
        <h1 className="text-xl sm:text-2xl font-bold text-white tracking-tight flex items-center gap-2">
          <BarChart3 className="w-5 h-5 text-sky-400" />
          Exploratory Data Analysis
        </h1>
        <p className="text-xs text-slate-400 mt-0.5">
          Evidence-led visualizations highlighting distributions, target relationships, and correlation patterns.
        </p>
      </div>

      {/* Key Findings Summary */}
      {findings.length > 0 && (
        <div className="p-5 rounded-2xl bg-slate-900/60 border border-slate-800/80 space-y-2.5">
          <span className="text-xs font-semibold text-sky-400 flex items-center gap-1.5">
            <Sparkles className="w-3.5 h-3.5" />
            Statistical observations
          </span>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
            {findings.map((f, i) => (
              <div key={i} className="flex items-start gap-2 text-xs text-slate-300 p-2.5 rounded-xl bg-slate-950/60 border border-slate-800/60 leading-snug">
                <div className="w-1.5 h-1.5 rounded-full bg-sky-400 mt-1.5 flex-shrink-0" />
                <span>{f}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* 2-Column Chart Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        {/* 1. Target Distribution */}
        {eda.target_distribution && (
          <div className="p-5 rounded-2xl bg-slate-900/60 border border-slate-800/80 space-y-3">
            <div>
              <h3 className="text-xs font-semibold text-white">
                Target variable distribution ({targetCol})
              </h3>
              <p className="text-[11px] text-slate-400 mt-0.5">
                {pType === 'classification' ? 'Class balance across distinct outcome categories.' : 'Continuous value distribution shape and range.'}
              </p>
            </div>
            <TargetDistChart data={eda.target_distribution} />
          </div>
        )}

        {/* 2. Feature vs Target Relationship */}
        {eda.feature_vs_target && (
          <div className="p-5 rounded-2xl bg-slate-900/60 border border-slate-800/80 space-y-3">
            <div>
              <h3 className="text-xs font-semibold text-white">
                Strongest feature vs target relationships
              </h3>
              <p className="text-[11px] text-slate-400 mt-0.5">
                {pType === 'classification' ? 'Mean feature values across each class category.' : 'Sampled scatter relationship against continuous target.'}
              </p>
            </div>
            <FeatureVsTargetChart data={eda.feature_vs_target} problemType={pType} />
          </div>
        )}

        {/* 3. Correlation Matrix Heatmap */}
        {eda.correlation_matrix && eda.correlation_matrix.columns?.length > 1 && (
          <div className="p-5 rounded-2xl bg-slate-900/60 border border-slate-800/80 space-y-3 lg:col-span-2">
            <div className="flex items-center justify-between">
              <div>
                <h3 className="text-xs font-semibold text-white">
                  Pearson correlation matrix
                </h3>
                <p className="text-[11px] text-slate-400 mt-0.5">
                  Pairwise linear associations across task-relevant numerical attributes.
                </p>
              </div>
            </div>
            <CorrelationHeatmap data={eda.correlation_matrix} />
          </div>
        )}

        {/* 4. Relevant Numeric Feature Distributions */}
        {numericDists.slice(0, 2).map((dist) => (
          <div key={dist.feature} className="p-5 rounded-2xl bg-slate-900/60 border border-slate-800/80 space-y-3">
            <div className="flex items-center justify-between">
              <div>
                <h3 className="text-xs font-semibold text-white">
                  Distribution: {dist.feature}
                </h3>
                <p className="text-[11px] text-slate-400 mt-0.5">
                  Mean: {dist.mean} &bull; Median: {dist.median} &bull; Skew: {dist.skewness}
                </p>
              </div>
            </div>
            <FeatureDistChart data={dist} />
          </div>
        ))}
      </div>
    </div>
  );
};
