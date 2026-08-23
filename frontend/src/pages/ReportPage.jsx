import React from 'react';
import {
  FileText,
  Download,
  Printer,
  Sparkles,
  Trophy,
  CheckCircle,
  ShieldCheck,
  Calendar,
  Layers,
  ArrowRight
} from 'lucide-react';
import { usePipeline } from '../context/PipelineContext';
import { api } from '../services/api';
import { StatusBadge } from '../components/StatusBadge';

export const ReportPage = () => {
  const { runResult } = usePipeline();

  if (!runResult || !runResult.report) return null;

  const { report, run_id } = runResult;
  const dataset = report.dataset_overview || {};
  const bestModel = report.best_model || {};
  const quality = report.data_quality_and_cleaning || {};
  const validation = report.validation_and_sanity || {};
  const featureEng = report.feature_engineering || {};

  const handleDownloadMarkdown = () => {
    window.open(api.getReportMarkdownUrl(run_id), '_blank');
  };

  const handlePrint = () => {
    window.print();
  };

  return (
    <div className="max-w-4xl mx-auto py-6 space-y-8">
      {/* Top Action Bar */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 pb-4 border-b border-slate-800">
        <div>
          <span className="text-xs font-semibold uppercase tracking-wider text-brand-400">
            Autonomous Data Science Report
          </span>
          <h1 className="text-2xl font-extrabold text-white tracking-tight">
            {report.title}
          </h1>
          <div className="flex items-center gap-2 text-xs text-slate-400 mt-1">
            <Calendar className="w-3.5 h-3.5" />
            <span>Generated: {new Date(report.generated_at).toLocaleString()}</span>
          </div>
        </div>

        <div className="flex items-center gap-3">
          <button
            onClick={handleDownloadMarkdown}
            className="flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-brand-600 hover:bg-brand-500 text-xs font-medium text-white shadow-md shadow-brand-600/25 transition-all"
          >
            <Download className="w-4 h-4" />
            <span>Download Markdown</span>
          </button>
          <button
            onClick={handlePrint}
            className="flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-xs font-medium text-slate-200 border border-slate-700 transition-all"
          >
            <Printer className="w-4 h-4" />
            <span>Print Report</span>
          </button>
        </div>
      </div>

      {/* Formal Structured Report Document Container */}
      <div className="glass-card rounded-2xl p-8 sm:p-12 border border-slate-800 space-y-10 text-slate-200 leading-relaxed font-sans">
        {/* Section 1: Executive Summary */}
        <section className="space-y-3">
          <h2 className="text-base font-bold uppercase tracking-wider text-brand-400 pb-2 border-b border-slate-800/80 flex items-center gap-2">
            <Sparkles className="w-4 h-4" />
            1. Executive Summary
          </h2>
          <p className="text-sm text-slate-300 leading-relaxed bg-slate-900/50 p-4 rounded-xl border border-slate-800/60">
            {report.executive_summary}
          </p>
        </section>

        {/* Section 2: Dataset Overview */}
        <section className="space-y-3">
          <h2 className="text-base font-bold uppercase tracking-wider text-brand-400 pb-2 border-b border-slate-800/80 flex items-center gap-2">
            <Layers className="w-4 h-4" />
            2. Dataset Overview &amp; Problem Framing
          </h2>
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
            <div className="p-3 rounded-lg bg-slate-900/80 border border-slate-800">
              <span className="text-slate-400 block font-semibold text-[10px] uppercase">Records</span>
              <span className="text-sm font-bold text-white font-mono">{dataset.num_rows?.toLocaleString()}</span>
            </div>
            <div className="p-3 rounded-lg bg-slate-900/80 border border-slate-800">
              <span className="text-slate-400 block font-semibold text-[10px] uppercase">Attributes</span>
              <span className="text-sm font-bold text-white font-mono">{dataset.num_cols}</span>
            </div>
            <div className="p-3 rounded-lg bg-slate-900/80 border border-slate-800">
              <span className="text-slate-400 block font-semibold text-[10px] uppercase">Missing Cells</span>
              <span className="text-sm font-bold text-white font-mono">{dataset.missing_cells_pct}%</span>
            </div>
            <div className="p-3 rounded-lg bg-slate-900/80 border border-slate-800">
              <span className="text-slate-400 block font-semibold text-[10px] uppercase">Target Variable</span>
              <span className="text-sm font-bold text-brand-300 truncate block font-mono">{dataset.detected_target}</span>
            </div>
          </div>
        </section>

        {/* Section 3: Data Quality & Cleaning */}
        <section className="space-y-3">
          <h2 className="text-base font-bold uppercase tracking-wider text-brand-400 pb-2 border-b border-slate-800/80 flex items-center gap-2">
            <CheckCircle className="w-4 h-4 text-emerald-400" />
            3. Data Quality &amp; Hygiene Sanitization
          </h2>
          <ul className="space-y-2 text-xs">
            {quality.actions_taken?.map((act, idx) => (
              <li key={idx} className="flex items-start gap-2.5 bg-slate-900/40 p-2.5 rounded-lg border border-slate-800/60">
                <div className="w-1.5 h-1.5 rounded-full bg-emerald-400 mt-1.5 flex-shrink-0" />
                <span>{act}</span>
              </li>
            ))}
          </ul>
        </section>

        {/* Section 4: EDA Findings */}
        <section className="space-y-3">
          <h2 className="text-base font-bold uppercase tracking-wider text-brand-400 pb-2 border-b border-slate-800/80">
            4. Key Exploratory Findings
          </h2>
          <div className="space-y-2 text-xs">
            {report.eda_findings?.map((finding, idx) => (
              <div key={idx} className="p-3 rounded-lg bg-slate-900/40 border border-slate-800/60 flex items-start gap-2">
                <span className="font-mono text-brand-400 font-bold">{idx + 1}.</span>
                <span>{finding}</span>
              </div>
            ))}
          </div>
        </section>

        {/* Section 5: Feature Engineering */}
        <section className="space-y-3">
          <h2 className="text-base font-bold uppercase tracking-wider text-brand-400 pb-2 border-b border-slate-800/80">
            5. Feature Engineering Transformations
          </h2>
          <p className="text-xs text-slate-300">
            {featureEng.summary || 'No additional feature transformations required.'}
          </p>
          {featureEng.details && featureEng.details.length > 0 && (
            <div className="space-y-2">
              {featureEng.details.map((t, i) => (
                <div key={i} className="p-3 rounded-lg bg-slate-900/60 border border-slate-800 text-xs space-y-1">
                  <div className="font-semibold text-white">{t.action}</div>
                  <div className="text-[11px] text-slate-400 italic">{t.justification}</div>
                </div>
              ))}
            </div>
          )}
        </section>

        {/* Section 6: Model Champion & Benchmark */}
        <section className="space-y-3">
          <h2 className="text-base font-bold uppercase tracking-wider text-brand-400 pb-2 border-b border-slate-800/80 flex items-center gap-2">
            <Trophy className="w-4 h-4 text-amber-400" />
            6. Champion Model Performance
          </h2>
          <div className="p-5 rounded-xl bg-slate-900/80 border border-amber-500/30 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div>
              <span className="text-[10px] uppercase font-bold text-amber-400">Selected Algorithm</span>
              <h3 className="text-xl font-bold text-white">{bestModel.model_name}</h3>
            </div>
            <div className="flex items-center gap-3 font-mono text-xs">
              {Object.entries(bestModel.metrics || {}).map(([key, val]) => (
                <div key={key} className="px-3 py-1.5 rounded-lg bg-slate-950 border border-slate-800 text-center">
                  <span className="text-[9px] uppercase text-slate-500 block">{key.replace('_', ' ')}</span>
                  <span className="font-bold text-white">{typeof val === 'number' ? val.toFixed(4) : val}</span>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* Section 7: Explainability & Top Feature Attribution */}
        <section className="space-y-3">
          <h2 className="text-base font-bold uppercase tracking-wider text-brand-400 pb-2 border-b border-slate-800/80">
            7. Top Predictive Drivers &amp; Attribution
          </h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            {report.explainability?.top_features?.map((feat, i) => (
              <div key={i} className="p-3 rounded-lg bg-slate-900/60 border border-slate-800 flex items-center justify-between text-xs font-mono">
                <span className="text-slate-200">{i + 1}. {feat.feature}</span>
                <span className="text-brand-400 font-bold">{feat.importance}% weight</span>
              </div>
            ))}
          </div>
        </section>

        {/* Section 8: Leakage & Validation Audit */}
        <section className="space-y-3">
          <h2 className="text-base font-bold uppercase tracking-wider text-brand-400 pb-2 border-b border-slate-800/80 flex items-center gap-2">
            <ShieldCheck className="w-4 h-4 text-emerald-400" />
            8. Data Leakage &amp; Sanity Verification
          </h2>
          <div className="p-4 rounded-xl bg-slate-900/60 border border-slate-800 space-y-2 text-xs">
            <div className="flex items-center justify-between">
              <span className="font-semibold text-white">Validation Status:</span>
              <StatusBadge status={validation.status} size="sm" />
            </div>
            <p className="text-slate-300">{validation.reason}</p>
          </div>
        </section>

        {/* Section 9: Strategic Recommendations */}
        <section className="space-y-3">
          <h2 className="text-base font-bold uppercase tracking-wider text-brand-400 pb-2 border-b border-slate-800/80">
            9. Strategic Recommendations &amp; Deployment
          </h2>
          <div className="text-xs text-slate-300 whitespace-pre-line leading-relaxed bg-slate-900/50 p-4 rounded-xl border border-slate-800/60">
            {report.strategic_recommendations}
          </div>
        </section>
      </div>
    </div>
  );
};
