import React, { useState } from 'react';
import {
  Database,
  CheckCircle2,
  AlertCircle,
  Table,
  Filter,
  FileCheck,
  ChevronDown,
  ChevronUp
} from 'lucide-react';
import { usePipeline } from '../context/PipelineContext';

export const DatasetPage = () => {
  const { profile, runResult } = usePipeline();
  const [showRawPreview, setShowRawPreview] = useState(false);
  const [filterType, setFilterType] = useState('ALL');

  const dataset = runResult?.dataset || profile;
  const cleaning = runResult?.cleaning || {};
  const targetCol = runResult?.analysis?.target_column || profile?.detected_target;

  if (!dataset) return null;

  const columns = dataset.columns || [];
  const droppedCols = setOf(cleaning.dropped_columns || []);

  function setOf(arr) {
    return new Set(arr);
  }

  const filteredColumns = filterType === 'ALL'
    ? columns
    : columns.filter(c => c.inferred_type === filterType);

  const uniqueTypes = ['ALL', ...new Set(columns.map(c => c.inferred_type))];

  return (
    <div className="space-y-6 max-w-5xl mx-auto py-2">
      {/* Header */}
      <div>
        <h1 className="text-xl sm:text-2xl font-bold text-white tracking-tight flex items-center gap-2">
          <Database className="w-5 h-5 text-sky-400" />
          Dataset Profile &amp; Data Hygiene
        </h1>
        <p className="text-xs text-slate-400 mt-0.5">
          Detailed schema inspection, missingness audit, and automated data preparation summary.
        </p>
      </div>

      {/* Summary Strip */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
        <div className="p-4 rounded-xl bg-slate-900/60 border border-slate-800/80">
          <span className="text-[11px] text-slate-400 font-medium block">Total records</span>
          <span className="text-lg font-bold text-white mt-0.5 block font-mono">
            {dataset.num_rows.toLocaleString()}
          </span>
        </div>

        <div className="p-4 rounded-xl bg-slate-900/60 border border-slate-800/80">
          <span className="text-[11px] text-slate-400 font-medium block">Total columns</span>
          <span className="text-lg font-bold text-white mt-0.5 block font-mono">
            {dataset.num_cols}
          </span>
        </div>

        <div className="p-4 rounded-xl bg-slate-900/60 border border-slate-800/80">
          <span className="text-[11px] text-slate-400 font-medium block">Missing cells</span>
          <span className="text-lg font-bold text-white mt-0.5 block font-mono">
            {dataset.missing_cells_pct}%
          </span>
        </div>

        <div className="p-4 rounded-xl bg-slate-900/60 border border-slate-800/80">
          <span className="text-[11px] text-slate-400 font-medium block">Duplicate records</span>
          <span className="text-lg font-bold text-white mt-0.5 block font-mono">
            {dataset.duplicate_rows_count ?? 0}
          </span>
        </div>
      </div>

      {/* Cleaning Actions */}
      {cleaning.actions_taken && cleaning.actions_taken.length > 0 && (
        <div className="p-5 rounded-2xl bg-slate-900/60 border border-slate-800/80 space-y-3">
          <span className="text-xs font-semibold text-slate-200 flex items-center gap-1.5">
            <FileCheck className="w-4 h-4 text-emerald-400" />
            Automated preparation actions
          </span>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
            {cleaning.actions_taken.map((act, i) => (
              <div key={i} className="flex items-start gap-2 text-xs text-slate-300 p-2 rounded-lg bg-slate-950/60 border border-slate-800/60">
                <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400 flex-shrink-0 mt-0.5" />
                <span>{act}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Column Schema Table */}
      <div className="p-5 rounded-2xl bg-slate-900/60 border border-slate-800/80 space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
          <span className="text-xs font-semibold text-slate-200 flex items-center gap-1.5">
            <Table className="w-4 h-4 text-sky-400" />
            Column Schema &amp; Roles ({columns.length} columns)
          </span>

          {/* Type Filter */}
          <div className="flex items-center gap-1 overflow-x-auto">
            {uniqueTypes.map(t => (
              <button
                key={t}
                onClick={() => setFilterType(t)}
                className={`px-2.5 py-1 rounded-lg text-[11px] font-medium transition-colors ${
                  filterType === t
                    ? 'bg-sky-600 text-white'
                    : 'bg-slate-950 text-slate-400 hover:text-white border border-slate-800'
                }`}
              >
                {t}
              </button>
            ))}
          </div>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-xs text-left">
            <thead>
              <tr className="border-b border-slate-800 text-slate-400 uppercase text-[10px] font-semibold tracking-wider">
                <th className="pb-2.5 px-3">Column Name</th>
                <th className="pb-2.5 px-3">Role</th>
                <th className="pb-2.5 px-3">Inferred Type</th>
                <th className="pb-2.5 px-3">Data Type</th>
                <th className="pb-2.5 px-3">Missing Rate</th>
                <th className="pb-2.5 px-3">Unique Values</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 font-mono">
              {filteredColumns.map((col) => {
                const isTarget = col.name === targetCol;
                const isDropped = droppedCols.has(col.name);

                return (
                  <tr key={col.name} className="hover:bg-slate-950/40 transition-colors">
                    <td className="py-2.5 px-3 font-semibold text-white">
                      {col.name}
                    </td>

                    <td className="py-2.5 px-3 font-sans">
                      {isTarget ? (
                        <span className="px-2 py-0.5 rounded-full bg-sky-500/20 text-sky-300 border border-sky-500/30 text-[10px] font-medium">
                          Target
                        </span>
                      ) : isDropped ? (
                        <span className="px-2 py-0.5 rounded-full bg-slate-800 text-slate-500 border border-slate-700 text-[10px] font-medium">
                          Excluded
                        </span>
                      ) : (
                        <span className="px-2 py-0.5 rounded-full bg-emerald-500/10 text-emerald-300 border border-emerald-500/20 text-[10px] font-medium">
                          Included feature
                        </span>
                      )}
                    </td>

                    <td className="py-2.5 px-3 text-slate-300 capitalize font-sans">
                      {col.inferred_type}
                    </td>

                    <td className="py-2.5 px-3 text-slate-400">
                      {col.dtype}
                    </td>

                    <td className="py-2.5 px-3">
                      {col.missing_pct > 0 ? (
                        <span className="text-amber-400 font-semibold">{col.missing_pct}%</span>
                      ) : (
                        <span className="text-slate-500">0%</span>
                      )}
                    </td>

                    <td className="py-2.5 px-3 text-slate-300">
                      {col.unique_count.toLocaleString()}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>

      {/* Collapsible Sample Preview */}
      {dataset.sample_data && dataset.sample_data.length > 0 && (
        <div className="p-5 rounded-2xl bg-slate-900/60 border border-slate-800/80 space-y-3">
          <div
            className="flex items-center justify-between cursor-pointer"
            onClick={() => setShowRawPreview(!showRawPreview)}
          >
            <span className="text-xs font-semibold text-slate-200 flex items-center gap-1.5">
              <Table className="w-4 h-4 text-slate-400" />
              Raw data preview (first 5 rows)
            </span>
            <button className="text-xs text-slate-400 hover:text-white flex items-center gap-1">
              <span>{showRawPreview ? 'Hide preview' : 'Show preview'}</span>
              {showRawPreview ? <ChevronUp className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5" />}
            </button>
          </div>

          {showRawPreview && (
            <div className="overflow-x-auto pt-2">
              <table className="w-full text-xs text-left border border-slate-800">
                <thead>
                  <tr className="bg-slate-950 text-slate-400 uppercase text-[10px] font-semibold tracking-wider">
                    {Object.keys(dataset.sample_data[0] || {}).map((header) => (
                      <th key={header} className="p-2 border-r border-slate-800 truncate max-w-[120px]">
                        {header}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800 font-mono">
                  {dataset.sample_data.slice(0, 5).map((row, idx) => (
                    <tr key={idx} className="hover:bg-slate-950/40">
                      {Object.values(row).map((val, cellIdx) => (
                        <td key={cellIdx} className="p-2 border-r border-slate-800/60 text-slate-300 truncate max-w-[140px]">
                          {val === null || val === undefined ? '-' : String(val)}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}
    </div>
  );
};
