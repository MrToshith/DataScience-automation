import React from 'react';
import { CheckCircle2, AlertTriangle, AlertCircle, Info } from 'lucide-react';

export const StatusBadge = ({ status, size = 'md', showIcon = true }) => {
  const normalized = (status || '').toUpperCase();

  const getStyle = () => {
    switch (normalized) {
      case 'PASSED':
      case 'SUCCESS':
      case 'COMPLETED':
      case 'LOW':
        return {
          bg: 'bg-emerald-500/10 border-emerald-500/30 text-emerald-400',
          icon: CheckCircle2,
          label: status || 'Passed'
        };
      case 'WARNING':
      case 'MODERATE':
        return {
          bg: 'bg-amber-500/10 border-amber-500/30 text-amber-400',
          icon: AlertTriangle,
          label: status || 'Warning'
        };
      case 'HIGH_RISK':
      case 'HIGH':
      case 'FAILED':
      case 'ERROR':
        return {
          bg: 'bg-rose-500/10 border-rose-500/30 text-rose-400',
          icon: AlertCircle,
          label: status === 'HIGH_RISK' ? 'High Risk' : (status || 'Error')
        };
      default:
        return {
          bg: 'bg-sky-500/10 border-sky-500/30 text-sky-400',
          icon: Info,
          label: status || 'Info'
        };
    }
  };

  const { bg, icon: Icon, label } = getStyle();
  const sizeClasses = size === 'sm' ? 'px-2 py-0.5 text-xs' : 'px-2.5 py-1 text-xs font-medium';

  return (
    <span className={`inline-flex items-center gap-1.5 rounded-full border ${bg} ${sizeClasses}`}>
      {showIcon && <Icon className={size === 'sm' ? 'w-3 h-3' : 'w-3.5 h-3.5'} />}
      <span>{label}</span>
    </span>
  );
};
