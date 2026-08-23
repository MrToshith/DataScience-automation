import React, { useRef } from 'react';
import {
  UploadCloud,
  FileSpreadsheet,
  ArrowRight,
  Database,
  CheckCircle2,
  AlertCircle,
  Play,
  Loader2,
  Circle
} from 'lucide-react';
import { usePipeline } from '../context/PipelineContext';

const PIPELINE_STAGES = [
  { id: 'understand', name: 'Understanding the data' },
  { id: 'prepare', name: 'Preparing the dataset' },
  { id: 'explore', name: 'Exploring patterns' },
  { id: 'engineer', name: 'Improving features' },
  { id: 'train', name: 'Comparing models' },
  { id: 'validate', name: 'Checking reliability' },
  { id: 'report', name: 'Preparing your report' }
];

export const UploadPage = () => {
  const fileInputRef = useRef(null);
  const {
    profile,
    samples,
    isRunning,
    activeStageIndex,
    error,
    targetColumnOverride,
    setTargetColumnOverride,
    problemTypeOverride,
    setProblemTypeOverride,
    handleUploadFile,
    handleSelectSample,
    handleRunAnalysis
  } = usePipeline();

  const onDrop = (e) => {
    e.preventDefault();
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleUploadFile(e.dataTransfer.files[0]);
    }
  };

  const onFileSelect = (e) => {
    if (e.target.files && e.target.files[0]) {
      handleUploadFile(e.target.files[0]);
    }
  };

  if (isRunning) {
    return (
      <div className="py-16 max-w-lg mx-auto space-y-6">
        <div className="text-center space-y-1.5">
          <div className="w-10 h-10 rounded-xl bg-sky-500/10 border border-sky-500/20 text-sky-400 mx-auto flex items-center justify-center mb-3">
            <Loader2 className="w-5 h-5 animate-spin" />
          </div>
          <h2 className="text-xl font-bold text-white tracking-tight">
            Analyzing {profile?.filename || 'dataset'}
          </h2>
          <p className="text-xs text-slate-400">
            Running automated preparation, model benchmarking, and validation audit.
          </p>
        </div>

        {/* Real vertical stage list */}
        <div className="p-5 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-3">
          {PIPELINE_STAGES.map((stage, idx) => {
            const isCompleted = idx < activeStageIndex;
            const isCurrent = idx === activeStageIndex;

            return (
              <div
                key={stage.id}
                className={`flex items-center justify-between p-2.5 rounded-xl text-xs transition-all ${
                  isCurrent
                    ? 'bg-sky-500/10 border border-sky-500/30 text-white font-medium'
                    : isCompleted
                    ? 'text-slate-300'
                    : 'text-slate-600'
                }`}
              >
                <div className="flex items-center gap-3">
                  {isCompleted ? (
                    <CheckCircle2 className="w-4 h-4 text-emerald-400 flex-shrink-0" />
                  ) : isCurrent ? (
                    <Loader2 className="w-4 h-4 text-sky-400 animate-spin flex-shrink-0" />
                  ) : (
                    <Circle className="w-4 h-4 text-slate-700 flex-shrink-0" />
                  )}
                  <span>{stage.name}</span>
                </div>
                {isCompleted && (
                  <span className="text-[11px] text-slate-400 font-mono">Done</span>
                )}
                {isCurrent && (
                  <span className="text-[11px] text-sky-400 font-mono font-medium">Running...</span>
                )}
              </div>
            );
          })}
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-5xl mx-auto space-y-8 py-4">
      {/* Headline Header */}
      <div className="text-center space-y-2">
        <h1 className="text-3xl font-extrabold tracking-tight text-white sm:text-4xl">
          Analyze your dataset
        </h1>
        <p className="text-slate-400 text-sm max-w-xl mx-auto">
          Upload a tabular CSV file or choose a benchmark dataset for an automated, reliable data science analysis.
        </p>
      </div>

      {error && (
        <div className="p-4 rounded-xl bg-rose-500/10 border border-rose-500/30 text-rose-300 text-xs flex items-start gap-3">
          <AlertCircle className="w-4 h-4 text-rose-400 flex-shrink-0 mt-0.5" />
          <div>
            <h4 className="font-semibold text-rose-200">Analysis notice</h4>
            <p className="mt-0.5">{error}</p>
          </div>
        </div>
      )}

      {/* Main Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
        {/* Left Column: Dropzone & Settings */}
        <div className="lg:col-span-7 space-y-5">
          {/* File Dropzone */}
          <div
            onDragOver={(e) => e.preventDefault()}
            onDrop={onDrop}
            onClick={() => fileInputRef.current?.click()}
            className={`border-2 border-dashed rounded-2xl p-7 text-center cursor-pointer transition-all duration-200 ${
              profile
                ? 'border-emerald-500/40 bg-emerald-500/5 hover:bg-emerald-500/10'
                : 'border-slate-800 bg-slate-900/40 hover:border-sky-500/50 hover:bg-slate-900/70'
            }`}
          >
            <input
              ref={fileInputRef}
              type="file"
              accept=".csv,.CSV"
              onChange={onFileSelect}
              className="hidden"
            />
            <div className="w-12 h-12 mx-auto mb-3 rounded-xl bg-sky-500/10 border border-sky-500/20 flex items-center justify-center text-sky-400">
              <UploadCloud className="w-6 h-6" />
            </div>
            <h3 className="text-sm font-semibold text-white">
              {profile ? 'Choose a different CSV file' : 'Click or drop a CSV dataset here'}
            </h3>
            <p className="text-xs text-slate-400 mt-1 max-w-sm mx-auto">
              Supports standard comma-separated tabular files with headers.
            </p>
          </div>

          {/* Dataset Confirmation Card */}
          {profile && (
            <div className="p-5 rounded-2xl bg-slate-900/90 border border-slate-800 space-y-5">
              <div className="flex items-center justify-between pb-3 border-b border-slate-800">
                <div className="flex items-center gap-3">
                  <div className="p-2 rounded-lg bg-sky-500/10 text-sky-400">
                    <FileSpreadsheet className="w-4 h-4" />
                  </div>
                  <div>
                    <h4 className="text-xs font-semibold text-white">{profile.filename}</h4>
                    <span className="text-[11px] text-slate-400 font-mono">
                      {profile.num_rows.toLocaleString()} rows &bull; {profile.num_cols} columns
                    </span>
                  </div>
                </div>
                <span className="text-[11px] text-emerald-400 bg-emerald-500/10 border border-emerald-500/20 px-2.5 py-0.5 rounded-full flex items-center gap-1 font-medium">
                  <CheckCircle2 className="w-3 h-3" /> Ready
                </span>
              </div>

              {/* Target & Task Selection */}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-medium text-slate-300 mb-1.5">
                    Target column
                  </label>
                  <select
                    value={targetColumnOverride}
                    onChange={(e) => setTargetColumnOverride(e.target.value)}
                    className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-xs text-white focus:outline-none focus:border-sky-500 font-mono"
                  >
                    {profile.columns.map((c) => (
                      <option key={c.name} value={c.name}>
                        {c.name} ({c.inferred_type})
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="block text-xs font-medium text-slate-300 mb-1.5">
                    Prediction task
                  </label>
                  <select
                    value={problemTypeOverride}
                    onChange={(e) => setProblemTypeOverride(e.target.value)}
                    className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-xs text-white focus:outline-none focus:border-sky-500"
                  >
                    <option value="classification">Classification (predict category)</option>
                    <option value="regression">Regression (predict continuous number)</option>
                  </select>
                </div>
              </div>

              {/* Single Run Analysis Button */}
              <button
                onClick={handleRunAnalysis}
                className="w-full py-3 px-4 rounded-xl font-medium text-xs text-white bg-sky-600 hover:bg-sky-500 shadow-md shadow-sky-600/20 flex items-center justify-center gap-2 transition-all duration-200"
              >
                <Play className="w-3.5 h-3.5 fill-white" />
                <span>Run analysis</span>
                <ArrowRight className="w-3.5 h-3.5" />
              </button>
            </div>
          )}
        </div>

        {/* Right Column: Benchmark Datasets */}
        <div className="lg:col-span-5 space-y-3">
          <div className="flex items-center justify-between pb-1">
            <span className="text-xs font-semibold text-slate-300 flex items-center gap-1.5">
              <Database className="w-3.5 h-3.5 text-sky-400" />
              Benchmark datasets
            </span>
            <span className="text-[11px] text-slate-500">1-click test</span>
          </div>

          <div className="space-y-2.5">
            {samples.map((sample) => (
              <div
                key={sample.id}
                onClick={() => handleSelectSample(sample.id)}
                className={`p-3.5 rounded-xl cursor-pointer transition-all duration-200 border ${
                  profile?.dataset_id === sample.id
                    ? 'border-sky-500/70 bg-sky-500/10'
                    : 'border-slate-800/80 bg-slate-900/60 hover:border-slate-700 hover:bg-slate-900/90'
                }`}
              >
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <h4 className="text-xs font-semibold text-white">{sample.name}</h4>
                    <p className="text-[11px] text-slate-400 mt-0.5 leading-snug">{sample.description}</p>
                  </div>
                  <span
                    className={`text-[9px] uppercase font-mono px-1.5 py-0.5 rounded font-semibold ${
                      sample.problem_type === 'classification'
                        ? 'bg-sky-500/10 text-sky-400 border border-sky-500/20'
                        : 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20'
                    }`}
                  >
                    {sample.problem_type}
                  </span>
                </div>

                <div className="mt-2.5 flex items-center gap-2 text-[10px] text-slate-400 font-mono">
                  <span>Target: <strong className="text-slate-300">{sample.target_column}</strong></span>
                  <span>&bull;</span>
                  <span>{sample.num_rows.toLocaleString()} rows</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};
