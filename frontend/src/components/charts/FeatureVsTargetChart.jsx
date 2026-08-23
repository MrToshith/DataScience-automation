import React from 'react';
import {
  BarChart,
  Bar,
  ScatterChart,
  Scatter,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
  Cell
} from 'recharts';

const COLORS = ['#38bdf8', '#818cf8', '#34d399', '#f472b6', '#fbbf24'];

export const FeatureVsTargetChart = ({ data, problemType }) => {
  if (!data) return <div className="text-slate-500 text-xs py-8 text-center">No relationship data available</div>;

  if (problemType === 'classification') {
    const numData = data.numeric_vs_class || [];
    if (numData.length === 0) return <div className="text-slate-500 text-xs py-8 text-center">No numerical attributes to compare</div>;

    const firstFeat = numData[0];

    return (
      <div className="space-y-2">
        <div className="text-xs font-semibold text-slate-300 flex items-center justify-between">
          <span>Feature: <strong className="text-brand-400">{firstFeat.feature}</strong> (Mean value by Class)</span>
        </div>
        <div className="w-full h-56">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={firstFeat.class_data} margin={{ top: 10, right: 10, left: -15, bottom: 20 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" vertical={false} />
              <XAxis
                dataKey="class"
                stroke="#64748b"
                fontSize={11}
                tickLine={false}
                axisLine={{ stroke: '#334155' }}
              />
              <YAxis
                stroke="#64748b"
                fontSize={11}
                tickLine={false}
                axisLine={{ stroke: '#334155' }}
              />
              <Tooltip
                contentStyle={{
                  backgroundColor: '#0f172a',
                  borderColor: '#334155',
                  borderRadius: '8px',
                  fontSize: '12px',
                  color: '#f8fafc'
                }}
                formatter={(val, name, item) => [`Mean: ${val} (Median: ${item.payload.median})`, firstFeat.feature]}
              />
              <Bar dataKey="mean" radius={[6, 6, 0, 0]}>
                {firstFeat.class_data.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
    );
  }

  // Regression: Scatter plot
  const scatter = data.scatter;
  if (!scatter || !scatter.points) {
    return <div className="text-slate-500 text-xs py-8 text-center">No scatter relationship data</div>;
  }

  return (
    <div className="space-y-2">
      <div className="text-xs font-semibold text-slate-300 flex items-center justify-between">
        <span>Scatter: <strong className="text-brand-400">{scatter.x_feature}</strong> vs <strong className="text-brand-400">{scatter.y_feature}</strong></span>
      </div>
      <div className="w-full h-56">
        <ResponsiveContainer width="100%" height="100%">
          <ScatterChart margin={{ top: 10, right: 10, left: -10, bottom: 20 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
            <XAxis
              type="number"
              dataKey="x"
              name={scatter.x_feature}
              stroke="#64748b"
              fontSize={10}
              tickLine={false}
              axisLine={{ stroke: '#334155' }}
            />
            <YAxis
              type="number"
              dataKey="y"
              name={scatter.y_feature}
              stroke="#64748b"
              fontSize={10}
              tickLine={false}
              axisLine={{ stroke: '#334155' }}
            />
            <Tooltip
              cursor={{ strokeDasharray: '3 3' }}
              contentStyle={{
                backgroundColor: '#0f172a',
                borderColor: '#334155',
                borderRadius: '8px',
                fontSize: '12px',
                color: '#f8fafc'
              }}
              formatter={(val, name) => [val, name]}
            />
            <Scatter name="Samples" data={scatter.points} fill="#38bdf8" fillOpacity={0.7} />
          </ScatterChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
};
