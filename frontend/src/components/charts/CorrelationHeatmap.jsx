import React, { useState } from 'react';

export const CorrelationHeatmap = ({ data, topPairs = [] }) => {
  const [hoveredCell, setHoveredCell] = useState(null);

  if (!data || !data.columns || data.columns.length === 0) {
    return <div className="text-slate-500 text-xs py-8 text-center">Insufficient numeric features for correlation matrix</div>;
  }

  const columns = data.columns;
  const matrix = data.matrix || [];

  const getColor = (val) => {
    if (val === 1.0) return 'bg-brand-600 text-white font-bold';
    if (val > 0.7) return 'bg-brand-500/80 text-white';
    if (val > 0.4) return 'bg-brand-500/50 text-slate-100';
    if (val > 0.1) return 'bg-brand-500/20 text-slate-300';
    if (val > -0.1) return 'bg-slate-800/40 text-slate-400';
    if (val > -0.4) return 'bg-rose-500/20 text-slate-300';
    if (val > -0.7) return 'bg-rose-500/50 text-slate-100';
    return 'bg-rose-500/80 text-white';
  };

  return (
    <div className="space-y-4">
      <div className="overflow-x-auto pb-2">
        <div className="inline-block min-w-full align-middle">
          <table className="border-collapse text-xs font-mono">
            <thead>
              <tr>
                <th className="p-1.5 text-left text-slate-500 font-sans text-[10px]"></th>
                {columns.map((col) => (
                  <th key={col} className="p-1.5 text-center text-slate-400 font-medium max-w-[80px] truncate text-[10px]" title={col}>
                    {col.length > 10 ? `${col.slice(0, 8)}..` : col}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {matrix.map((row) => (
                <tr key={row.feature}>
                  <td className="p-1.5 text-slate-400 font-sans font-medium text-[11px] whitespace-nowrap max-w-[120px] truncate" title={row.feature}>
                    {row.feature}
                  </td>
                  {columns.map((col) => {
                    const val = row[col] ?? 0;
                    return (
                      <td
                        key={col}
                        onMouseEnter={() => setHoveredCell({ row: row.feature, col, val })}
                        onMouseLeave={() => setHoveredCell(null)}
                        className={`p-1.5 text-center transition-colors cursor-pointer border border-slate-900/60 rounded ${getColor(val)}`}
                        title={`${row.feature} × ${col}: r = ${val}`}
                      >
                        {val.toFixed(2)}
                      </td>
                    );
                  })}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {hoveredCell && (
        <div className="text-xs p-2 rounded bg-slate-900 border border-slate-800 text-slate-300 flex items-center justify-between">
          <span>
            Correlation: <strong className="text-brand-400">{hoveredCell.row}</strong> &times; <strong className="text-brand-400">{hoveredCell.col}</strong>
          </span>
          <span className="font-mono font-bold text-white">r = {hoveredCell.val.toFixed(3)}</span>
        </div>
      )}

      {topPairs && topPairs.length > 0 && (
        <div className="pt-2 border-t border-slate-800">
          <span className="text-[11px] font-semibold uppercase text-slate-400 tracking-wider block mb-2">
            Top Correlated Feature Pairs
          </span>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
            {topPairs.slice(0, 4).map((pair, i) => (
              <div key={i} className="flex items-center justify-between p-2 rounded bg-slate-900/60 border border-slate-800 text-xs">
                <span className="text-slate-300 truncate max-w-[180px]">
                  {pair.feature_1} &harr; {pair.feature_2}
                </span>
                <span className={`font-mono font-semibold ${pair.correlation > 0 ? 'text-brand-400' : 'text-rose-400'}`}>
                  {pair.correlation > 0 ? '+' : ''}{pair.correlation}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};
