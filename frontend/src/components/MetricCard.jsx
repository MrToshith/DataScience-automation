import React from 'react';
import { ArrowUpRight, TrendingUp } from 'lucide-react';

export const MetricCard = ({
  title,
  value,
  subtitle,
  delta,
  deltaType = 'positive',
  icon: Icon,
  badge
}) => {
  return (
    <div className="glass-card rounded-xl p-5 relative overflow-hidden transition-all duration-200 hover:translate-y-[-2px]">
      <div className="flex items-start justify-between">
        <span className="text-xs font-semibold uppercase tracking-wider text-slate-400">
          {title}
        </span>
        {Icon && (
          <div className="p-2 rounded-lg bg-slate-800/80 text-brand-400 border border-slate-700/50">
            <Icon className="w-4 h-4" />
          </div>
        )}
      </div>

      <div className="mt-3 flex items-baseline gap-2">
        <span className="text-2xl font-bold tracking-tight text-white font-mono">
          {value}
        </span>
        {delta && (
          <span
            className={`inline-flex items-center text-xs font-medium px-2 py-0.5 rounded-full ${
              deltaType === 'positive'
                ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20'
                : 'bg-rose-500/10 text-rose-400 border border-rose-500/20'
            }`}
          >
            <TrendingUp className="w-3 h-3 mr-1 inline" />
            {delta}
          </span>
        )}
      </div>

      {(subtitle || badge) && (
        <div className="mt-2 flex items-center justify-between text-xs text-slate-400">
          {subtitle && <span>{subtitle}</span>}
          {badge && <span>{badge}</span>}
        </div>
      )}
    </div>
  );
};
