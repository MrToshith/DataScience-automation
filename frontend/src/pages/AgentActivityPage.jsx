import React, { useState } from 'react';
import {
  Sparkles,
  Bot,
  CheckCircle2,
  AlertTriangle,
  Clock,
  Zap,
  Activity,
  Layers,
  ArrowRight,
  ShieldCheck,
  TrendingDown
} from 'lucide-react';
import { usePipeline } from '../context/PipelineContext';

export const AgentActivityPage = () => {
  const { runResult } = usePipeline();
  const [filterStage, setFilterStage] = useState('ALL');

  if (!runResult) return null;

  const { run_mode, agent_model, total_duration_seconds, activity, agent_timeline, ablation_history, pipeline_stages, leakage } = runResult;
  const events = activity || agent_timeline || [];
  const isAgentic = run_mode === 'agentic';

  const stagesList = ['ALL', ...new Set(events.map(e => e.stage).filter(Boolean))];

  const filteredEvents = filterStage === 'ALL'
    ? events
    : events.filter(e => e.stage === filterStage);

  return (
    <div className="space-y-6 max-w-5xl mx-auto py-2">
      {/* Header */}
      <div className="glass-card rounded-2xl p-5 border border-slate-800 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <span
              className={`text-[9px] uppercase font-mono px-2 py-0.5 rounded font-bold border ${
                isAgentic
                  ? 'bg-indigo-500/15 text-indigo-300 border-indigo-500/30'
                  : 'bg-brand-500/15 text-brand-300 border-brand-500/30'
              }`}
            >
              {isAgentic ? `✦ Agentic Reasoning (${agent_model || 'llama3.1:8b'})` : '⚡ Fast Automation'}
            </span>
            <span className="text-slate-600">&bull;</span>
            <span className="text-xs text-slate-400 font-mono">{events.length} workflow events</span>
          </div>
          <h1 className="text-xl sm:text-2xl font-bold text-white tracking-tight flex items-center gap-2">
            <Activity className="w-5 h-5 text-brand-400" />
            Agent Decision &amp; Execution Trail
          </h1>
          <p className="text-xs text-slate-400 mt-0.5">
            {isAgentic
              ? 'Complete chronological record of AI agent decisions, statistical observations, and tool actions.'
              : 'Sequential execution timeline of deterministic data science services.'}
          </p>
        </div>

        <div className="flex items-center gap-3 font-mono text-center">
          <div className="px-3 py-2 rounded-xl bg-slate-900/80 border border-slate-800">
            <span className="text-[9px] uppercase font-sans text-slate-400 block">Total Time</span>
            <span className="text-sm font-bold text-white">{total_duration_seconds}s</span>
          </div>
          <div className="px-3 py-2 rounded-xl bg-slate-900/80 border border-slate-800">
            <span className="text-[9px] uppercase font-sans text-slate-400 block">Stages</span>
            <span className="text-sm font-bold text-brand-400">{pipeline_stages?.length || 9}</span>
          </div>
        </div>
      </div>

      {/* Feature Ablation Investigation Highlight (if performed) */}
      {ablation_history && (
        <div className="glass-card rounded-2xl p-5 border border-indigo-500/40 bg-gradient-to-r from-indigo-500/10 via-slate-900/80 to-slate-900/80 space-y-3">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-indigo-300">
              <Sparkles className="w-4 h-4 text-indigo-400" />
              <span>Target Proxy Ablation Experiment</span>
            </div>
            <span className="px-2 py-0.5 rounded-full bg-indigo-500/20 text-indigo-300 border border-indigo-500/30 text-[10px] font-mono">
              Action: ablate_suspicious_feature
            </span>
          </div>

          <p className="text-xs text-slate-300 leading-relaxed">
            The AI agent detected suspicious feature dominance or near-perfect performance and dynamically triggered an ablation experiment by excluding <code className="text-amber-300 bg-slate-950 px-1.5 py-0.5 rounded font-mono font-semibold">{ablation_history.ablated_feature}</code> from training.
          </p>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 pt-1 text-xs font-mono">
            <div className="p-3 rounded-xl bg-slate-950/80 border border-slate-800">
              <span className="text-[10px] text-slate-400 uppercase font-sans block">Ablated Variable</span>
              <span className="text-sm font-bold text-white mt-0.5 block">{ablation_history.ablated_feature}</span>
            </div>
            <div className="p-3 rounded-xl bg-slate-950/80 border border-slate-800">
              <span className="text-[10px] text-slate-400 uppercase font-sans block">Post-Ablation Model &amp; Score</span>
              <span className="text-sm font-bold text-emerald-400 mt-0.5 block">
                {ablation_history.post_ablation_model} ({ablation_history.post_ablation_score})
              </span>
            </div>
          </div>
        </div>
      )}

      {/* Stage Filter Buttons */}
      {stagesList.length > 2 && (
        <div className="flex items-center gap-1.5 overflow-x-auto pb-1">
          {stagesList.map((st) => (
            <button
              key={st}
              onClick={() => setFilterStage(st)}
              className={`px-3 py-1 rounded-lg text-xs font-medium whitespace-nowrap transition-all ${
                filterStage === st
                  ? 'bg-brand-600 text-white shadow-sm'
                  : 'bg-slate-900/60 text-slate-400 hover:text-white border border-slate-800'
              }`}
            >
              {st}
            </button>
          ))}
        </div>
      )}

      {/* Activity Timeline Cards */}
      <div className="space-y-3">
        {filteredEvents.map((evt, idx) => {
          const isDecision = evt.type === 'DECISION';
          const isWarning = evt.type === 'WARNING';

          return (
            <div
              key={evt.id || idx}
              className={`glass-card rounded-xl p-4 border transition-all ${
                isWarning
                  ? 'border-amber-500/40 bg-amber-500/5'
                  : isDecision
                  ? 'border-indigo-500/30 bg-indigo-500/5'
                  : 'border-slate-800/80 bg-slate-900/40'
              }`}
            >
              <div className="flex items-start justify-between gap-3">
                <div className="flex items-center gap-2">
                  <span className="font-mono text-[10px] text-slate-400 bg-slate-950 px-2 py-0.5 rounded border border-slate-800">
                    {evt.timestamp || '00:00'}
                  </span>
                  <span className="text-xs font-semibold text-white">
                    {evt.stage || 'Workflow'}
                  </span>
                  {evt.action && (
                    <span className="text-[10px] font-mono text-brand-300 bg-brand-500/10 border border-brand-500/20 px-2 py-0.5 rounded">
                      {evt.action}
                    </span>
                  )}
                </div>

                {evt.duration_seconds !== undefined && (
                  <span className="text-[10px] font-mono text-slate-400 flex items-center gap-1">
                    <Clock className="w-3 h-3" />
                    {evt.duration_seconds}s
                  </span>
                )}
              </div>

              {/* Rationale / Decision */}
              {evt.decision_summary && (
                <div className="mt-2 text-xs text-indigo-200 bg-indigo-950/30 p-2 rounded-lg border border-indigo-500/20">
                  <span className="text-[10px] uppercase font-bold text-indigo-400 block font-mono">
                    Agent Decision Rationale
                  </span>
                  <p className="mt-0.5 leading-snug">{evt.decision_summary}</p>
                </div>
              )}

              {/* Tool Findings */}
              {evt.tool_finding && (
                <div className="mt-2 text-xs text-slate-300 leading-snug">
                  <span className="text-[10px] uppercase font-semibold text-slate-400 block font-mono">
                    Statistical Finding / Tool Output
                  </span>
                  <p className="mt-0.5 text-slate-200">{evt.tool_finding}</p>
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
};
