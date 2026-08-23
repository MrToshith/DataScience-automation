import React, { useState, useEffect } from 'react';
import {
  Sparkles,
  Play,
  RotateCcw,
  TrendingUp,
  TrendingDown,
  Info,
  CheckCircle2,
  AlertCircle,
  HelpCircle
} from 'lucide-react';
import { usePipeline } from '../context/PipelineContext';
import { api } from '../services/api';

export const PredictPage = () => {
  const { runResult } = usePipeline();
  const [formData, setFormData] = useState({});
  const [predictionResult, setPredictionResult] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);

  const schema = runResult?.explainability?.training_features_schema || [];
  const pType = runResult?.analysis?.problem_type || 'classification';
  const targetCol = runResult?.analysis?.target_column || 'Target';
  const runId = runResult?.run_id;

  // Initialize form with default values
  useEffect(() => {
    if (schema.length > 0) {
      const initial = {};
      schema.forEach((f) => {
        initial[f.name] = f.default;
      });
      setFormData(initial);
      setPredictionResult(null);
    }
  }, [runResult]);

  const handleInputChange = (name, value, isNumeric) => {
    setFormData((prev) => ({
      ...prev,
      [name]: isNumeric ? (value === '' ? '' : parseFloat(value)) : value
    }));
  };

  const handleResetDefaults = () => {
    const initial = {};
    schema.forEach((f) => {
      initial[f.name] = f.default;
    });
    setFormData(initial);
    setPredictionResult(null);
    setError(null);
  };

  const handlePredict = async (e) => {
    e.preventDefault();
    if (!runId) return;

    setIsLoading(true);
    setError(null);
    try {
      const res = await api.predict(runId, formData);
      setPredictionResult(res);
    } catch (err) {
      setError(err.message || 'Inference failed.');
    } finally {
      setIsLoading(false);
    }
  };

  if (!runResult) return null;

  return (
    <div className="space-y-8 max-w-7xl mx-auto py-4">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-white tracking-tight flex items-center gap-2.5">
            <Sparkles className="w-6 h-6 text-brand-400" />
            Live Model Prediction &amp; Feature Attribution
          </h1>
          <p className="text-xs sm:text-sm text-slate-400 mt-1">
            Test real-time predictions using the trained champion model pipeline with local feature attribution.
          </p>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
        {/* Form Inputs Column */}
        <div className="lg:col-span-7 space-y-6">
          <form onSubmit={handlePredict} className="glass-card rounded-2xl p-6 border border-slate-800 space-y-5">
            <div className="flex items-center justify-between pb-3 border-b border-slate-800">
              <h3 className="text-sm font-bold uppercase tracking-wider text-slate-300">
                Model Feature Inputs ({schema.length} Attributes)
              </h3>
              <button
                type="button"
                onClick={handleResetDefaults}
                className="flex items-center gap-1 text-xs text-slate-400 hover:text-white transition-colors"
              >
                <RotateCcw className="w-3.5 h-3.5" />
                <span>Reset to Averages</span>
              </button>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 max-h-[520px] overflow-y-auto pr-1">
              {schema.map((field) => {
                const isNumeric = field.type === 'numeric';
                const val = formData[field.name] ?? field.default;

                return (
                  <div key={field.name} className="space-y-1.5 p-3 rounded-xl bg-slate-900/60 border border-slate-800/80">
                    <div className="flex items-center justify-between text-xs">
                      <label className="font-semibold text-slate-300 truncate max-w-[140px]" title={field.name}>
                        {field.name}
                      </label>
                      {isNumeric && (
                        <span className="font-mono text-brand-400 font-bold">{val}</span>
                      )}
                    </div>

                    {isNumeric ? (
                      <div className="space-y-2">
                        <input
                          type="number"
                          step={field.step || 0.1}
                          min={field.min}
                          max={field.max}
                          value={val}
                          onChange={(e) => handleInputChange(field.name, e.target.value, true)}
                          className="w-full bg-slate-950 border border-slate-700 rounded-lg px-2.5 py-1.5 text-xs text-white font-mono focus:outline-none focus:border-brand-500"
                        />
                        <input
                          type="range"
                          min={field.min}
                          max={field.max}
                          step={field.step || 0.1}
                          value={typeof val === 'number' ? val : field.default}
                          onChange={(e) => handleInputChange(field.name, e.target.value, true)}
                          className="w-full h-1 bg-slate-750 rounded-lg appearance-none cursor-pointer accent-brand-500"
                        />
                      </div>
                    ) : (
                      <select
                        value={val}
                        onChange={(e) => handleInputChange(field.name, e.target.value, false)}
                        className="w-full bg-slate-950 border border-slate-700 rounded-lg px-2.5 py-1.5 text-xs text-white focus:outline-none focus:border-brand-500"
                      >
                        {field.options?.map((opt) => (
                          <option key={opt} value={opt}>
                            {opt}
                          </option>
                        ))}
                      </select>
                    )}
                  </div>
                );
              })}
            </div>

            {error && (
              <div className="p-3 rounded-lg bg-rose-500/10 border border-rose-500/30 text-rose-400 text-xs flex items-center gap-2">
                <AlertCircle className="w-4 h-4 flex-shrink-0" />
                <span>{error}</span>
              </div>
            )}

            <button
              type="submit"
              disabled={isLoading}
              className="w-full py-3 rounded-xl bg-gradient-to-r from-brand-600 to-sky-500 hover:from-brand-500 hover:to-sky-400 text-white font-semibold text-sm shadow-lg shadow-brand-500/25 flex items-center justify-center gap-2 transition-all disabled:opacity-50"
            >
              {isLoading ? (
                <span>Predicting...</span>
              ) : (
                <>
                  <Play className="w-4 h-4 fill-white" />
                  <span>Execute Prediction</span>
                </>
              )}
            </button>
          </form>
        </div>

        {/* Prediction Results & Explanation Column */}
        <div className="lg:col-span-5 space-y-6">
          {predictionResult ? (
            <div className="glass-card rounded-2xl p-6 border border-brand-500/40 space-y-6 animate-in fade-in duration-300">
              <div className="text-center space-y-2 pb-4 border-b border-slate-800">
                <span className="text-[10px] uppercase font-bold tracking-wider text-brand-400">
                  Prediction Output ({targetCol})
                </span>
                <div className="text-3xl font-extrabold text-white font-mono tracking-tight">
                  {predictionResult.prediction_label}
                </div>
                {predictionResult.confidence !== null && (
                  <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 text-xs font-semibold">
                    <CheckCircle2 className="w-3.5 h-3.5" />
                    <span>{predictionResult.confidence}% Model Confidence</span>
                  </div>
                )}
              </div>

              {/* Probabilities Breakdown (if classification) */}
              {predictionResult.probabilities && (
                <div className="space-y-2">
                  <span className="text-[11px] font-semibold uppercase text-slate-400 tracking-wider block">
                    Class Probabilities
                  </span>
                  <div className="space-y-1.5">
                    {Object.entries(predictionResult.probabilities).map(([cls, prob]) => (
                      <div key={cls} className="space-y-1">
                        <div className="flex items-center justify-between text-xs">
                          <span className="text-slate-300 font-medium">{cls}</span>
                          <span className="font-mono font-bold text-white">{prob}%</span>
                        </div>
                        <div className="w-full bg-slate-800 rounded-full h-1.5 overflow-hidden">
                          <div
                            className="bg-brand-500 h-full rounded-full transition-all duration-500"
                            style={{ width: `${prob}%` }}
                          />
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Attribution: Why did the model make this prediction? */}
              {predictionResult.top_factors && predictionResult.top_factors.length > 0 && (
                <div className="space-y-3 pt-2">
                  <div className="flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider text-slate-300">
                    <Info className="w-4 h-4 text-brand-400" />
                    <span>Why? Key Influencing Factors</span>
                  </div>

                  <div className="space-y-2">
                    {predictionResult.top_factors.map((factor, i) => {
                      const isPos = factor.direction === 'positive';
                      const isNeg = factor.direction === 'negative';

                      return (
                        <div
                          key={i}
                          className="p-3 rounded-xl bg-slate-900/80 border border-slate-800 flex items-start justify-between gap-3 text-xs"
                        >
                          <div className="space-y-0.5">
                            <span className="font-semibold text-white font-mono">{factor.feature}</span>
                            <p className="text-[11px] text-slate-400">{factor.description}</p>
                          </div>
                          <div className="flex items-center gap-1 text-[11px] font-mono font-bold">
                            {isPos ? (
                              <span className="text-emerald-400 flex items-center">
                                <TrendingUp className="w-3.5 h-3.5 mr-0.5" /> High
                              </span>
                            ) : isNeg ? (
                              <span className="text-amber-400 flex items-center">
                                <TrendingDown className="w-3.5 h-3.5 mr-0.5" /> Low
                              </span>
                            ) : (
                              <span className="text-slate-400">Neutral</span>
                            )}
                          </div>
                        </div>
                      );
                    })}
                  </div>
                </div>
              )}
            </div>
          ) : (
            <div className="glass-card rounded-2xl p-8 border border-slate-800 text-center space-y-3">
              <div className="w-12 h-12 rounded-2xl bg-slate-900 border border-slate-800 mx-auto flex items-center justify-center text-slate-500">
                <Sparkles className="w-6 h-6" />
              </div>
              <h4 className="text-sm font-semibold text-white">Awaiting Input Parameters</h4>
              <p className="text-xs text-slate-400 max-w-xs mx-auto">
                Adjust feature values in the form on the left and click "Execute Prediction" to get instantaneous inference.
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
