import React from 'react';

export const ConfusionMatrixChart = ({ data }) => {
  if (!data || !data.matrix || !data.labels) {
    return <div className="text-slate-500 text-xs py-8 text-center">No confusion matrix data available</div>;
  }

  const { labels, matrix } = data;
  
  // Calculate total samples
  let totalSamples = 0;
  matrix.forEach(row => row.forEach(val => totalSamples += val));

  return (
    <div className="space-y-3">
      <div className="flex items-center justify-between text-xs text-slate-400">
        <span>Actual (Rows) &times; Predicted (Columns)</span>
        <span className="font-mono">{totalSamples} test samples</span>
      </div>

      <div className="overflow-x-auto">
        <table className="border-collapse text-xs font-mono w-full">
          <thead>
            <tr>
              <th className="p-2 text-left text-slate-500 font-sans text-[10px]">Actual \ Pred</th>
              {labels.map((lbl) => (
                <th key={lbl} className="p-2 text-center text-slate-300 font-medium text-[11px] bg-slate-900/60 rounded">
                  {lbl}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {matrix.map((row, rowIdx) => {
              const actualLabel = labels[rowIdx];
              const rowSum = row.reduce((a, b) => a + b, 0);

              return (
                <tr key={actualLabel}>
                  <td className="p-2 text-slate-300 font-sans font-medium text-[11px] bg-slate-900/40 rounded">
                    {actualLabel}
                  </td>
                  {row.map((val, colIdx) => {
                    const isDiagonal = rowIdx === colIdx;
                    const pctOfRow = rowSum > 0 ? ((val / rowSum) * 100).toFixed(1) : '0.0';

                    let cellStyle = 'bg-slate-900/40 text-slate-400';
                    if (isDiagonal) {
                      cellStyle = val > 0 ? 'bg-brand-500/30 text-brand-300 font-bold border border-brand-500/40' : 'bg-slate-900/40 text-slate-400';
                    } else if (val > 0) {
                      cellStyle = 'bg-rose-500/20 text-rose-300';
                    }

                    return (
                      <td
                        key={colIdx}
                        className={`p-2.5 text-center rounded m-0.5 transition-colors ${cellStyle}`}
                        title={`Actual: ${actualLabel}, Predicted: ${labels[colIdx]} (${val} samples, ${pctOfRow}%)`}
                      >
                        <div className="font-bold">{val}</div>
                        <div className="text-[9px] opacity-75">{pctOfRow}%</div>
                      </td>
                    );
                  })}
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
};
