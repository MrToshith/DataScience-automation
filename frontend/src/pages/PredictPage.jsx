import React, { useState, useEffect } from 'react';
import {
  Sparkles,
  ArrowRight,
  HelpCircle,
  TrendingUp,
  Cpu,
  ShieldCheck,
  AlertCircle,
  RotateCcw,
  CheckCircle2,
  Sliders,
  Info
} from 'lucide-react';
import { usePipeline } from '../context/PipelineContext';
import { api } from '../services/api';

export const PredictPage = () => {
  const { runResult } = usePipeline();
  const [formData, setFormData] = useState({});
  const [predictionResult, setPredictionResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const explainability = runResult?.explainability || {};
  const schema = explainability.training_features_schema || [];
  const pType = runResult?.analysis?.problem_type || 'classification';
  const targetCol = runResult?.analysis?.target_column || 'Target';
  const bestModel = runResult?.models?.best_model || {};

  useEffect(() => {
    if (schema.length > 0) {
      const initial = {};
      schema.forEach((f) => {
        initial[f.name] = f.default !== undefined ? f.default : (f.type === 'numeric' ? 0 : (f.options?.[0] || ''));
      });
      setFormData(initial);
    }
  }, [runResult]);

  const handleInputChange = (name, val, type) => {
    setFormData(prev => ({
      ...prev,
      [name]: type === 'numeric' ? (val === '' ? '' : Number(val)) : val
    }));
  };

  const handleResetDefaults = () => {
    const initial = {};
    schema.forEach((f) => {
      initial[f.name] = f.default !== undefined ? f.default : (f.type === 'numeric' ? 0 : (f.options?.[0] || ''));
    });
    setFormData(initial);
    setPredictionResult(null);
    setError(null);
  };

  const handlePredict = async (e) => {
    e?.preventDefault();
    if (!runResult) return;
    setLoading(true);
    setError(null);

    try {
      const res = await api.predict(runResult.run_id, formData);
      setPredictionResult(res);
    } catch (err) {
      setError(err.message || 'Prediction failed.');
    } finally {
      setLoading(false);
    }
  };

  if (!runResult) return null;

  return (
    <div className="space-y-6 max-w-5xl mx-auto py-2">
      {/* Header */}
      <div>
        <h1 className="text-xl sm:text-2xl font-bold text-white tracking-tight flex items-center gap-2">
          <Sparkles className="w-5 h-5 text-sky-400" />
          Interactive Inference &amp; Prediction
        </h1>
        <p className="text-xs text-slate-400 mt-0.5">
          Execute real-time holdout-validated predictions using the trained champion model.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
        {/* Left Column: Dynamic Schema Form */}
        <div className="lg:col-span-7 p-6 rounded-2xl bg-slate-900/60 border border-slate-800/80 space-y-5">
          <div className="flex items-center justify-between pb-3 border-b border-slate-800">
            <span className="text-xs font-semibold text-slate-200 flex items-center gap-1.5">
              <Sliders className="w-4 h-4 text-sky-400" />
              Feature Inputs ({schema.length} features)
            </span>
            <button
              onClick={handleResetDefaults}
              className="text-[11px] text-slate-400 hover:text-white flex items-center gap-1 transition-colors"
            >
              <RotateCcw className="w-3 h-3" />
              <span>Reset population averages</span>
            </button>
          </div>

          <form onSubmit={handlePredict} className="space-y-4">
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3.5 max-h-[500px] overflow-y-auto pr-1 workspace-scroll">
              {schema.map((f) => (
                <div key={f.name} className="space-y-1">
                  <label className="block text-[11px] font-medium text-slate-300 truncate" title={f.name}>
                    {f.name}
                  </label>

                  {f.type === 'numeric' ? (
                    <input
                      type="number"
                      step={f.step || 'any'}
                      value={formData[f.name] !== undefined ? formData[f.name] : ''}
                      onChange={(e) => handleInputChange(f.name, e.target.value, 'numeric')}
                      className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-xs text-white focus:outline-none focus:border-sky-500 font-mono"
                    />
                  ) : (
                    <select
                      value={formData[f.name] || ''}
                      onChange={(e) => handleInputChange(f.name, e.target.value, 'categorical')}
                      className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-xs text-white focus:outline-none focus:border-sky-500 font-mono"
                    >
                      {f.options?.map((opt) => (
                        <option key={opt} value={opt}>
                          {opt}
                        </option>
                      ))}
                    </select>
                  )}
                </div>
              ))}
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full py-3 px-4 rounded-xl font-medium text-xs text-white bg-sky-600 hover:bg-sky-500 shadow-md shadow-sky-600/20 flex items-center justify-center gap-2 transition-all disabled:opacity-50"
            >
              <Sparkles className="w-3.5 h-3.5" />
              <span>{loading ? 'Computing prediction...' : `Predict ${targetCol}`}</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </button>
          </form>
        </div>

        {/* Right Column: Prediction Outcome & Influence */}
        <div className="lg:col-span-5 space-y-4">
          {error && (
            <div className="p-4 rounded-xl bg-rose-500/10 border border-rose-500/30 text-rose-300 text-xs flex items-start gap-2.5">
              <AlertCircle className="w-4 h-4 text-rose-400 flex-shrink-0 mt-0.5" />
              <span>{error}</span>
            </div>
          )}

          {predictionResult ? (
            <div className="p-6 rounded-2xl bg-slate-900/90 border border-sky-500/40 space-y-5">
              <div>
                <span className="text-[10px] uppercase font-mono tracking-wider text-sky-400 font-semibold block">
                  Model Output ({bestModel.model_name})
                </span>
                <div className="mt-2 flex items-baseline gap-2">
                  <h3 className="text-3xl font-extrabold text-white">
                    {predictionResult.prediction_label}
                  </h3>
                  {predictionResult.confidence !== null && (
                    <span className="text-sm font-semibold text-emerald-400 font-mono">
                      ({predictionResult.confidence}% confidence)
                    </span>
                  )}
                </div>
                <span className="text-xs text-slate-400 block mt-1">
                  Target: <strong className="text-slate-300">{targetCol}</strong>
                </span>
              </div>

              {/* Class Probabilities Bar (if classification) */}
              {predictionResult.probabilities && (
                <div className="space-y-2 pt-2 border-t border-slate-800">
                  <span className="text-[11px] font-medium text-slate-300 block">
                    Class probability distribution
                  </span>
                  <div className="space-y-1.5 font-mono text-xs">
                    {Object.entries(predictionResult.probabilities).map(([cls, prob]) => {
                      const pct = Math.round(prob * 100);
                      return (
                        <div key={cls} className="space-y-0.5">
                          <div className="flex justify-between text-[11px] text-slate-300">
                            <span>{cls}</span>
                            <span>{pct}%</span>
                          </div>
                          <div className="w-full bg-slate-950 h-1.5 rounded-full overflow-hidden">
                            <div
                              className="bg-sky-500 h-full rounded-full transition-all duration-300"
                              style={{ width: `${pct}%` }}
                            />
                          </div>
                        </div>
                      );
                    })}
                  </div>
                </div>
              )}

              {/* Most Influential Input Features */}
              {predictionResult.top_factors && predictionResult.top_factors.length > 0 && (
                <div className="space-y-2 pt-2 border-t border-slate-800">
                  <span className="text-[11px] font-medium text-slate-300 block">
                    Most influential input features
                  </span>
                  <div className="space-y-1.5">
                    {predictionResult.top_factors.map((tf, i) => (
                      <div key={i} className="flex items-center justify-between text-xs p-2 rounded-lg bg-slate-950/60 border border-slate-800/60 font-mono">
                        <span className="text-slate-300 font-semibold">{tf.feature}</span>
                        <span className="text-slate-400">{String(tf.value)}</span>
                      </div>
                    ))}
                  </div>
                  <p className="text-[10px] text-slate-500 leading-snug pt-1">
                    * Feature ranking reflects algorithm statistical contribution, not local causal effect.
                  </p>
                </div>
              )}
            </div>
          ) : (
            <div className="p-8 rounded-2xl bg-slate-900/40 border border-slate-800/80 text-center space-y-2">
              <Sparkles className="w-8 h-8 text-slate-600 mx-auto" />
              <h4 className="text-xs font-semibold text-white">Ready for inference</h4>
              <p className="text-[11px] text-slate-400 max-w-xs mx-auto">
                Adjust input features on the left and click "Predict {targetCol}" to evaluate real-time outputs.
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
