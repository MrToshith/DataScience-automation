import React from 'react';
import { CheckCircle, Circle, Loader2 } from 'lucide-react';

const STAGES = [
  { id: 0, title: 'Dataset Profiling', desc: 'Parsing schema, missing values, and column statistics' },
  { id: 1, title: 'Problem Framing', desc: 'Analyst Agent detects target and frames problem' },
  { id: 2, title: 'Data Cleaning', desc: 'Cleaning Agent drops IDs, handles duplicates & missing data' },
  { id: 3, title: 'Safe Data Split', desc: 'Stratified train/test isolation to prevent leakage' },
  { id: 4, title: 'Exploratory Analysis', desc: 'EDA Agent generates distributions & correlations' },
  { id: 5, title: 'Feature Engineering', desc: 'Feature Agent applies justified mathematical transformations' },
  { id: 6, title: 'Model Benchmarking', desc: 'Model Agent trains candidate algorithms & dummy baseline' },
  { id: 7, title: 'Leakage & Sanity Audit', desc: 'Leakage Agent inspects metrics and proxy contamination' },
  { id: 8, title: 'Explainability & Attribution', desc: 'Computing feature importances and factor weights' },
  { id: 9, title: 'Report Synthesis', desc: 'Report Agent crafts strategic executive summary' }
];

export const ProgressStepper = ({ currentStepIndex = 0 }) => {
  return (
    <div className="glass-card rounded-2xl p-6 max-w-2xl mx-auto border border-brand-500/30 shadow-2xl">
      <div className="text-center mb-6">
        <div className="inline-flex p-3 rounded-full bg-brand-500/10 text-brand-400 mb-3 border border-brand-500/20">
          <Loader2 className="w-6 h-6 animate-spin text-brand-400" />
        </div>
        <h3 className="text-xl font-bold text-white">Autonomous Agent Pipeline in Progress</h3>
        <p className="text-xs text-slate-400 mt-1">Executing deterministic data science steps with AI reasoning</p>
      </div>

      <div className="space-y-3">
        {STAGES.map((stage, idx) => {
          const isDone = idx < currentStepIndex;
          const isCurrent = idx === currentStepIndex;
          const isPending = idx > currentStepIndex;

          return (
            <div
              key={stage.id}
              className={`flex items-center gap-3 p-2.5 rounded-lg transition-all duration-300 ${
                isCurrent
                  ? 'bg-brand-500/15 border border-brand-500/40 text-white'
                  : isDone
                  ? 'bg-slate-900/60 text-slate-300'
                  : 'text-slate-500 opacity-60'
              }`}
            >
              <div className="flex-shrink-0">
                {isDone ? (
                  <CheckCircle className="w-5 h-5 text-emerald-400" />
                ) : isCurrent ? (
                  <Loader2 className="w-5 h-5 text-brand-400 animate-spin" />
                ) : (
                  <Circle className="w-5 h-5 text-slate-600" />
                )}
              </div>

              <div className="flex-1 min-w-0">
                <div className="flex items-center justify-between">
                  <span className={`text-sm font-medium ${isCurrent ? 'text-brand-300' : isDone ? 'text-slate-200' : 'text-slate-400'}`}>
                    {stage.title}
                  </span>
                  {isDone && <span className="text-[10px] uppercase font-mono text-emerald-400 tracking-wider">Done</span>}
                  {isCurrent && <span className="text-[10px] uppercase font-mono text-brand-400 tracking-wider animate-pulse">Running</span>}
                </div>
                <p className="text-xs text-slate-400 truncate">{stage.desc}</p>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
