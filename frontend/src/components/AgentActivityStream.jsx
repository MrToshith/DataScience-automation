import React, { useState } from 'react';
import {
  CheckCircle2,
  Circle,
  Loader2,
  Sparkles,
  Zap,
  Clock,
  ChevronDown,
  ChevronUp,
  Brain,
  Bot
} from 'lucide-react';

const HUMAN_STAGES = [
  { id: 'understand', short: 'Understand', title: 'Understanding the Dataset', desc: 'Inspects records, columns, and data hygiene.' },
  { id: 'frame', short: 'Frame', title: 'Understanding the Prediction Task', desc: 'Identifies target variable and frames the task.' },
  { id: 'prepare', short: 'Prepare', title: 'Preparing the Data & Cleaning', desc: 'Prunes IDs, handles duplicates, and establishes test split.' },
  { id: 'explore', short: 'Explore', title: 'Exploring Patterns & Correlations', desc: 'Calculates correlations and distribution shapes.' },
  { id: 'engineer', short: 'Engineer', title: 'Improving the Features', desc: 'Applies justified mathematical transformations.' },
  { id: 'train', short: 'Train', title: 'Training Candidate Models', desc: 'Benchmarks candidate algorithms against baseline.' },
  { id: 'validate', short: 'Validate', title: 'Checking for Leakage & Sanity', desc: 'Audits for proxy variables and performance anomalies.' },
  { id: 'explain', short: 'Explain', title: 'Understanding the Winner', desc: 'Extracts global feature weights and factor attribution.' },
  { id: 'report', short: 'Report', title: 'Building the Final Report', desc: 'Synthesizes executive findings and recommendations.' }
];

export const AgentActivityStream = ({
  runMode = 'fast',
  agentTimeline = [],
  pipelineStages = [],
  timings = {},
  isLiveRunning = false,
  activeStepIndex = 0,
  agentModel = 'llama3.1:8b'
}) => {
  const [isExpanded, setIsExpanded] = useState(false);

  const isAgentic = runMode === 'agentic';

  return (
    <div className="glass-card rounded-2xl p-5 border border-slate-800 space-y-4">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          {isAgentic ? (
            <div className="p-1.5 rounded-lg bg-indigo-500/10 text-indigo-400 border border-indigo-500/20">
              <Sparkles className="w-4 h-4" />
            </div>
          ) : (
            <div className="p-1.5 rounded-lg bg-brand-500/10 text-brand-400 border border-brand-500/20">
              <Zap className="w-4 h-4" />
            </div>
          )}
          <div>
            <h3 className="text-xs font-bold uppercase tracking-wider text-white flex items-center gap-2">
              <span>{isAgentic ? 'Agentic Reasoning Stream' : 'Pipeline Execution Activity'}</span>
              <span className="text-[10px] font-mono text-slate-400 normal-case">
                ({isAgentic ? `AI Agent • ${agentModel}` : 'Deterministic Engine'})
              </span>
            </h3>
          </div>
        </div>

        {agentTimeline.length > 3 && (
          <button
            onClick={() => setIsExpanded(!isExpanded)}
            className="text-[11px] text-slate-400 hover:text-white flex items-center gap-1 transition-colors"
          >
            <span>{isExpanded ? 'Collapse' : `View All (${agentTimeline.length})`}</span>
            {isExpanded ? <ChevronUp className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5" />}
          </button>
        )}
      </div>

      {/* Live running stepper view */}
      {isLiveRunning ? (
        <div className="space-y-2.5">
          <div className="flex items-center gap-2 text-xs text-brand-400 animate-pulse pb-2 border-b border-slate-800/80">
            <Loader2 className="w-3.5 h-3.5 animate-spin" />
            <span>
              {isAgentic
                ? `AI Agent (${agentModel}) is dynamically reasoning and selecting actions...`
                : 'Executing deterministic data science pipeline...'}
            </span>
          </div>

          <div className="grid grid-cols-3 sm:grid-cols-5 md:grid-cols-9 gap-1.5 pt-1">
            {HUMAN_STAGES.map((stage, idx) => {
              const isDone = idx < activeStepIndex;
              const isCurrent = idx === activeStepIndex;

              return (
                <div
                  key={stage.id}
                  className={`p-2 rounded-lg text-center transition-all ${
                    isCurrent
                      ? 'bg-brand-500/20 border border-brand-500/50 text-white font-bold'
                      : isDone
                      ? 'bg-slate-900/60 border border-slate-800 text-slate-300'
                      : 'bg-slate-950/40 border border-slate-900 text-slate-600'
                  }`}
                  title={stage.title}
                >
                  <div className="text-[10px] font-mono uppercase tracking-wider block">
                    {stage.short}
                  </div>
                  <div className="mt-1 flex justify-center">
                    {isDone ? (
                      <CheckCircle2 className="w-3 h-3 text-emerald-400" />
                    ) : isCurrent ? (
                      <Loader2 className="w-3 h-3 text-brand-400 animate-spin" />
                    ) : (
                      <Circle className="w-3 h-3 text-slate-700" />
                    )}
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      ) : isAgentic && agentTimeline.length > 0 ? (
        /* Agentic Event Stream */
        <div className="space-y-2">
          {(isExpanded ? agentTimeline : agentTimeline.slice(-4)).map((item, idx) => (
            <div
              key={idx}
              className="flex items-start gap-3 p-2.5 rounded-xl bg-slate-900/60 border border-slate-800/60 text-xs"
            >
              <span className="font-mono text-[10px] text-slate-500 pt-0.5 whitespace-nowrap">
                {item.timestamp || '00:00'}
              </span>
              <div className="flex-1 min-w-0">
                <div className="flex items-center justify-between gap-2">
                  <span className="font-semibold text-slate-200">
                    {item.action ? item.action.replace('_', ' ') : item.stage}
                  </span>
                  {item.duration_seconds !== undefined && (
                    <span className="text-[10px] font-mono text-slate-500">
                      {item.duration_seconds}s
                    </span>
                  )}
                </div>
                <p className="text-[11px] text-slate-300 mt-0.5">
                  {item.reason || item.event}
                </p>
              </div>
            </div>
          ))}
        </div>
      ) : (
        /* Fast Automation Compact Stage Grid */
        <div className="space-y-2">
          <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-5 gap-2">
            {pipelineStages.map((st) => (
              <div
                key={st.id}
                className="p-2.5 rounded-xl bg-slate-900/60 border border-slate-800/80 space-y-1"
                title={st.title}
              >
                <div className="flex items-center justify-between">
                  <span className="text-[11px] font-semibold text-slate-200 font-sans">
                    {st.name}
                  </span>
                  <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400 flex-shrink-0" />
                </div>
                <div className="flex items-center justify-between text-[10px] font-mono text-slate-400">
                  <span>{st.duration_seconds ?? 0}s</span>
                  <span className="text-emerald-400/80">Done</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};
