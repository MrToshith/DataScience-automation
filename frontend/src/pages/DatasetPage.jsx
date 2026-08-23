import React from 'react';
import {
  Database,
  FileCheck2,
  Trash2,
  Layers,
  Sparkles,
  CheckCircle,
  HelpCircle,
  Table as TableIcon
} from 'lucide-react';
import { usePipeline } from '../context/PipelineContext';
import { MetricCard } from '../components/MetricCard';

export const DatasetPage = () => {
  const { runResult, profile } = usePipeline();

  const dataset = runResult?.dataset || profile;
  const cleaning = runResult?.cleaning;
  const analysis = runResult?.analysis;

  if (!dataset) return null;

  const targetCol = analysis?.target_column || dataset.detected_target;
  const pType = analysis?.problem_type || dataset.detected_problem_type;
  const columns = dataset.columns || [];
  const sampleData = dataset.sample_data || [];

  return (
    <div className="space-y-8 max-w-7xl mx-auto py-4">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-white tracking-tight flex items-center gap-2.5">
            <Database className="w-6 h-6 text-brand-400" />
            Dataset Schema &amp; Data Hygiene
          </h1>
          <p className="text-xs sm:text-sm text-slate-400 mt-1">
            Structural inspection, column typing, sanitization actions, and training feature schema.
          </p>
        </div>
      </div>

      {/* KPI Metrics */}
      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-4">
        <MetricCard
          title="Total Records"
          value={dataset.num_rows?.toLocaleString() || '0'}
          subtitle="Rows in dataset"
          icon={Layers}
        />
        <MetricCard
          title="Total Columns"
          value={dataset.num_cols || '0'}
          subtitle="Raw attributes"
          icon={TableIcon}
        />
        <MetricCard
          title="Missing Cells"
          value={`${dataset.missing_cells_pct || 0}%`}
          subtitle={`${dataset.total_missing_cells || 0} total nulls`}
          icon={FileCheck2}
        />
        <MetricCard
          title="Duplicates"
          value={dataset.duplicate_rows_count || 0}
          subtitle="Duplicate rows"
          icon={Trash2}
        />
        <MetricCard
          title="Target Variable"
          value={targetCol || 'N/A'}
          subtitle={pType ? `${pType.toUpperCase()} Target` : 'Target column'}
          icon={Sparkles}
        />
      </div>

      {/* Data Cleaning Actions Taken */}
      {cleaning && (
        <div className="glass-card rounded-2xl p-6 border border-slate-800 space-y-4">
          <h3 className="text-sm font-bold uppercase tracking-wider text-slate-300 flex items-center gap-2">
            <CheckCircle className="w-4 h-4 text-emerald-400" />
            What the Cleaning Agent Changed
          </h3>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="space-y-2">
              <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider block">
                Sanitization Actions Executed
              </span>
              <ul className="space-y-2">
                {cleaning.actions_taken?.map((act, i) => (
                  <li key={i} className="text-xs text-slate-300 flex items-start gap-2 bg-slate-900/60 p-2.5 rounded-lg border border-slate-800/80">
                    <div className="w-1.5 h-1.5 rounded-full bg-emerald-400 mt-1.5 flex-shrink-0" />
                    <span>{act}</span>
                  </li>
                ))}
              </ul>
            </div>

            <div className="space-y-2">
              <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider block">
                Dropped Non-Predictive Columns
              </span>
              {cleaning.dropped_columns && cleaning.dropped_columns.length > 0 ? (
                <div className="space-y-2">
                  {cleaning.dropped_columns.map((col, i) => (
                    <div key={i} className="p-2.5 rounded-lg bg-rose-500/10 border border-rose-500/20 text-xs">
                      <span className="font-semibold text-rose-300 font-mono">{col.column}</span>
                      <p className="text-[11px] text-slate-300 mt-0.5">{col.reason}</p>
                    </div>
                  ))}
                </div>
              ) : (
                <div className="p-3 rounded-lg bg-slate-900/60 border border-slate-800 text-xs text-slate-400">
                  No columns required dropping. All attributes retained for modeling.
                </div>
              )}
            </div>
          </div>
        </div>
      )}

      {/* Column Schema Table */}
      <div className="glass-card rounded-2xl p-6 border border-slate-800 space-y-4">
        <h3 className="text-sm font-bold uppercase tracking-wider text-slate-300">
          Column Specifications &amp; Inferred Types
        </h3>

        <div className="overflow-x-auto">
          <table className="w-full text-xs text-left">
            <thead>
              <tr className="border-b border-slate-800 text-slate-400 uppercase font-semibold text-[10px] tracking-wider">
                <th className="pb-3 px-3">Column Name</th>
                <th className="pb-3 px-3">Inferred Type</th>
                <th className="pb-3 px-3">Missing %</th>
                <th className="pb-3 px-3">Unique Values</th>
                <th className="pb-3 px-3">Role</th>
                <th className="pb-3 px-3">Sample Values</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60">
              {columns.map((col) => {
                const isTarget = col.name === targetCol;
                const isDropped = cleaning?.dropped_columns?.some((d) => d.column === col.name);

                return (
                  <tr key={col.name} className="hover:bg-slate-900/40 transition-colors font-mono">
                    <td className="py-3 px-3 font-semibold text-white">
                      {col.name}
                    </td>
                    <td className="py-3 px-3 font-sans">
                      <span className="px-2 py-0.5 rounded bg-slate-800 text-slate-300 text-[11px]">
                        {col.inferred_type}
                      </span>
                    </td>
                    <td className="py-3 px-3">
                      <span className={col.missing_pct > 0 ? 'text-amber-400' : 'text-slate-400'}>
                        {col.missing_pct}% ({col.missing_count})
                      </span>
                    </td>
                    <td className="py-3 px-3 text-slate-300">
                      {col.unique_count}
                    </td>
                    <td className="py-3 px-3 font-sans">
                      {isTarget ? (
                        <span className="px-2 py-0.5 rounded-full bg-brand-500/20 text-brand-400 border border-brand-500/30 text-[11px] font-semibold">
                          Target
                        </span>
                      ) : isDropped ? (
                        <span className="px-2 py-0.5 rounded-full bg-rose-500/20 text-rose-400 border border-rose-500/30 text-[11px]">
                          Dropped
                        </span>
                      ) : (
                        <span className="px-2 py-0.5 rounded-full bg-slate-800 text-slate-400 text-[11px]">
                          Feature
                        </span>
                      )}
                    </td>
                    <td className="py-3 px-3 text-slate-400 truncate max-w-xs font-sans text-[11px]">
                      {col.sample_values?.slice(0, 3).join(', ')}...
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>

      {/* Raw Data Sample Viewer */}
      {sampleData && sampleData.length > 0 && (
        <div className="glass-card rounded-2xl p-6 border border-slate-800 space-y-4">
          <h3 className="text-sm font-bold uppercase tracking-wider text-slate-300">
            Raw Data Preview (First 10 Rows)
          </h3>

          <div className="overflow-x-auto">
            <table className="w-full text-xs text-left font-mono">
              <thead>
                <tr className="border-b border-slate-800 text-slate-400 uppercase text-[10px]">
                  {Object.keys(sampleData[0] || {}).map((header) => (
                    <th key={header} className="pb-2.5 px-3 whitespace-nowrap">
                      {header}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/40 text-slate-300">
                {sampleData.map((row, rIdx) => (
                  <tr key={rIdx} className="hover:bg-slate-900/40">
                    {Object.values(row).map((val, cIdx) => (
                      <td key={cIdx} className="py-2 px-3 whitespace-nowrap">
                        {val === null || val === undefined ? <span className="text-slate-600">null</span> : String(val)}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
};
