import React, { useState, useEffect } from 'react';
import {
  FileText,
  Download,
  Printer,
  CheckCircle2,
  AlertTriangle,
  Layers,
  Database,
  BarChart3,
  Cpu,
  ShieldCheck,
  TrendingUp,
  Sparkles
} from 'lucide-react';
import { usePipeline } from '../context/PipelineContext';
import { api } from '../services/api';

export const ReportPage = () => {
  const { runResult } = usePipeline();
  const [report, setReport] = useState(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (runResult) {
      if (runResult.report) {
        setReport(runResult.report);
      } else {
        loadReport();
      }
    }
  }, [runResult]);

  const loadReport = async () => {
    setLoading(true);
    try {
      const data = await api.getReport(runResult.run_id);
      setReport(data);
    } catch (err) {
      console.error("Failed to load report", err);
    } finally {
      setLoading(false);
    }
  };

  const handleDownloadMarkdown = () => {
    if (!runResult) return;
    const url = api.getReportMarkdownUrl(runResult.run_id);
    window.open(url, '_blank');
  };

  const handlePrint = () => {
    window.print();
  };

  if (!runResult) return null;

  const dataset = runResult.dataset || {};
  const analysis = runResult.analysis || {};
  const models = runResult.models || {};
  const bestModel = models.best_model || {};
  const leakage = runResult.leakage || {};
  const eda = runResult.eda || {};
  const cleaning = runResult.cleaning || {};

  return (
    <div className="space-y-6 max-w-4xl mx-auto py-2">
      {/* Top Action Bar */}
      <div className="flex items-center justify-between no-print">
        <div>
          <h1 className="text-xl font-bold text-white tracking-tight flex items-center gap-2">
            <FileText className="w-5 h-5 text-sky-400" />
            Executive Data Science Report
          </h1>
          <p className="text-xs text-slate-400">
            Comprehensive analysis report ready for stakeholder presentation and export.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <button
            onClick={handlePrint}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-900 hover:bg-slate-800 text-xs font-medium text-slate-200 border border-slate-700/80 transition-colors"
          >
            <Printer className="w-3.5 h-3.5" />
            <span>Print</span>
          </button>
          <button
            onClick={handleDownloadMarkdown}
            className="flex items-center gap-1.5 px-3.5 py-1.5 rounded-lg bg-sky-600 hover:bg-sky-500 text-xs font-medium text-white shadow-sm transition-colors"
          >
            <Download className="w-3.5 h-3.5" />
            <span>Export Markdown</span>
          </button>
        </div>
      </div>

      {/* Printable Report Document Sheet */}
      <div className="p-8 sm:p-12 rounded-2xl bg-slate-900/90 border border-slate-800 text-slate-200 space-y-8 print:bg-white print:text-slate-900 print:border-none print:p-0">
        {/* Document Header */}
        <div className="border-b border-slate-800 pb-6 print:border-slate-300">
          <span className="text-[11px] font-mono uppercase tracking-wider text-sky-400 font-semibold block print:text-sky-700">
            Automated Data Science Synthesis
          </span>
          <h2 className="text-2xl sm:text-3xl font-extrabold text-white mt-1 print:text-black">
            {report?.title || `Data Science Analysis: ${dataset.filename}`}
          </h2>
          <div className="flex items-center gap-4 text-xs text-slate-400 mt-2 font-mono print:text-slate-600">
            <span>Generated: {new Date(report?.generated_at || Date.now()).toLocaleDateString()}</span>
            <span>&bull;</span>
            <span>Target: {analysis.target_column}</span>
            <span>&bull;</span>
            <span className="capitalize">Task: {analysis.problem_type}</span>
          </div>
        </div>

        {/* 1. Executive Summary */}
        <section className="space-y-2">
          <h3 className="text-sm font-bold uppercase tracking-wider text-slate-300 print:text-slate-800">
            1. Executive Summary
          </h3>
          <p className="text-xs text-slate-300 leading-relaxed print:text-slate-700">
            {report?.executive_summary || `An end-to-end data science analysis was conducted on dataset '${dataset.filename}' containing ${dataset.num_rows} records. Following data hygiene, exploratory analysis, and holdout evaluation across candidate algorithms, ${bestModel.model_name} achieved the strongest holdout generalization performance.`}
          </p>
        </section>

        {/* 2. Dataset Scope & Data Preparation */}
        <section className="space-y-3">
          <h3 className="text-sm font-bold uppercase tracking-wider text-slate-300 print:text-slate-800">
            2. Dataset Scope &amp; Preparation
          </h3>
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 font-mono text-center">
            <div className="p-3 rounded-xl bg-slate-950/60 border border-slate-800 print:bg-slate-50 print:border-slate-200">
              <span className="text-[10px] font-sans text-slate-400 block print:text-slate-600">Records</span>
              <span className="text-sm font-bold text-white print:text-black">{dataset.num_rows?.toLocaleString()}</span>
            </div>
            <div className="p-3 rounded-xl bg-slate-950/60 border border-slate-800 print:bg-slate-50 print:border-slate-200">
              <span className="text-[10px] font-sans text-slate-400 block print:text-slate-600">Features</span>
              <span className="text-sm font-bold text-white print:text-black">{cleaning.usable_features?.length || dataset.num_cols - 1}</span>
            </div>
            <div className="p-3 rounded-xl bg-slate-950/60 border border-slate-800 print:bg-slate-50 print:border-slate-200">
              <span className="text-[10px] font-sans text-slate-400 block print:text-slate-600">Missing Rate</span>
              <span className="text-sm font-bold text-white print:text-black">{dataset.missing_cells_pct}%</span>
            </div>
            <div className="p-3 rounded-xl bg-slate-950/60 border border-slate-800 print:bg-slate-50 print:border-slate-200">
              <span className="text-[10px] font-sans text-slate-400 block print:text-slate-600">Duplicates</span>
              <span className="text-sm font-bold text-white print:text-black">{dataset.duplicate_rows_count ?? 0}</span>
            </div>
          </div>

          {cleaning.actions_taken && cleaning.actions_taken.length > 0 && (
            <ul className="space-y-1 text-xs text-slate-300 pt-1 print:text-slate-700">
              {cleaning.actions_taken.map((act, idx) => (
                <li key={idx} className="flex items-center gap-2">
                  <div className="w-1 h-1 rounded-full bg-sky-400 print:bg-slate-600" />
                  <span>{act}</span>
                </li>
              ))}
            </ul>
          )}
        </section>

        {/* 3. Exploratory Findings */}
        {eda.findings && eda.findings.length > 0 && (
          <section className="space-y-2">
            <h3 className="text-sm font-bold uppercase tracking-wider text-slate-300 print:text-slate-800">
              3. Key Exploratory Findings
            </h3>
            <ul className="space-y-1.5 text-xs text-slate-300 print:text-slate-700">
              {eda.findings.map((f, idx) => (
                <li key={idx} className="flex items-start gap-2">
                  <div className="w-1.5 h-1.5 rounded-full bg-sky-400 mt-1 flex-shrink-0 print:bg-slate-600" />
                  <span>{f}</span>
                </li>
              ))}
            </ul>
          </section>
        )}

        {/* 4. Model Evaluation & Benchmark Leaderboard */}
        <section className="space-y-3">
          <h3 className="text-sm font-bold uppercase tracking-wider text-slate-300 print:text-slate-800">
            4. Model Benchmarking &amp; Champion Selection
          </h3>
          <p className="text-xs text-slate-300 leading-relaxed print:text-slate-700">
            Candidate algorithms were trained on 80% holdout split and evaluated on 20% unseen test data.
            <strong> {bestModel.model_name}</strong> demonstrated superior holdout performance.
          </p>

          <div className="overflow-x-auto">
            <table className="w-full text-xs text-left border border-slate-800 print:border-slate-300">
              <thead>
                <tr className="bg-slate-950 text-slate-400 uppercase text-[10px] font-semibold print:bg-slate-100 print:text-slate-700">
                  <th className="p-2 border-r border-slate-800 print:border-slate-300">Model</th>
                  <th className="p-2 border-r border-slate-800 print:border-slate-300">Primary Metric</th>
                  <th className="p-2 border-r border-slate-800 print:border-slate-300">{analysis.problem_type === 'classification' ? 'Accuracy' : 'R² Score'}</th>
                  <th className="p-2">Train Time</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800 font-mono print:divide-slate-300">
                {models.models?.map((m) => (
                  <tr key={m.model_name} className={m.is_best ? 'bg-sky-500/10 font-bold print:bg-slate-100' : ''}>
                    <td className="p-2 border-r border-slate-800 print:border-slate-300">
                      {m.model_name} {m.is_best && '★ (Winner)'}
                    </td>
                    <td className="p-2 border-r border-slate-800 text-sky-400 print:text-black print:border-slate-300">
                      {analysis.problem_type === 'classification' ? m.metrics?.macro_f1 : m.metrics?.rmse}
                    </td>
                    <td className="p-2 border-r border-slate-800 print:border-slate-300">
                      {analysis.problem_type === 'classification' ? `${((m.metrics?.accuracy || 0) * 100).toFixed(1)}%` : m.metrics?.r2}
                    </td>
                    <td className="p-2 text-slate-400 print:text-slate-600">
                      {m.train_time_ms ?? 0}ms
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>

        {/* 5. Validation Audit */}
        <section className="space-y-2">
          <h3 className="text-sm font-bold uppercase tracking-wider text-slate-300 print:text-slate-800">
            5. Validation Audit &amp; Sanity Checks
          </h3>
          <p className="text-xs text-slate-300 leading-relaxed print:text-slate-700">
            Audit Status: <strong>{leakage.status}</strong> &bull; {leakage.reason}
          </p>
        </section>

        {/* 6. Strategic Recommendations */}
        <section className="space-y-2">
          <h3 className="text-sm font-bold uppercase tracking-wider text-slate-300 print:text-slate-800">
            6. Strategic Recommendations
          </h3>
          <div className="text-xs text-slate-300 leading-relaxed whitespace-pre-line print:text-slate-700">
            {report?.strategic_recommendations || "• Deploy champion model for batch and real-time inference.\n• Continuously monitor feature distributions for data drift."}
          </div>
        </section>
      </div>
    </div>
  );
};
