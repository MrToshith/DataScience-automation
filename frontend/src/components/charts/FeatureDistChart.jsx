import React from 'react';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid
} from 'recharts';

export const FeatureDistChart = ({ featureData }) => {
  if (!featureData || !featureData.bins) {
    return <div className="text-slate-500 text-xs py-4 text-center">No numeric distribution available</div>;
  }

  const { feature, bins, mean, median, skewness } = featureData;

  return (
    <div className="glass-card rounded-xl p-4 space-y-3">
      <div className="flex items-center justify-between">
        <span className="text-xs font-semibold text-white truncate max-w-[150px]" title={feature}>
          {feature}
        </span>
        <div className="flex items-center gap-2 text-[10px] font-mono text-slate-400">
          <span>&mu;: <strong className="text-slate-200">{mean}</strong></span>
          <span>M: <strong className="text-slate-200">{median}</strong></span>
          <span>Skew: <strong className={Math.abs(skewness) > 1.5 ? 'text-amber-400' : 'text-slate-200'}>{skewness}</strong></span>
        </div>
      </div>

      <div className="w-full h-36">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={bins} margin={{ top: 5, right: 5, left: -25, bottom: 15 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" vertical={false} />
            <XAxis
              dataKey="bin_label"
              stroke="#64748b"
              fontSize={9}
              angle={-20}
              textAnchor="end"
              tickLine={false}
              axisLine={{ stroke: '#334155' }}
            />
            <YAxis
              stroke="#64748b"
              fontSize={9}
              tickLine={false}
              axisLine={{ stroke: '#334155' }}
            />
            <Tooltip
              contentStyle={{
                backgroundColor: '#0f172a',
                borderColor: '#334155',
                borderRadius: '6px',
                fontSize: '11px',
                color: '#f8fafc'
              }}
              formatter={(val) => [`${val} samples`, 'Count']}
            />
            <Bar dataKey="count" fill="#38bdf8" radius={[3, 3, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
};
