import React, { useRef } from 'react';
import {
  UploadCloud,
  FileSpreadsheet,
  Sparkles,
  ArrowRight,
  Database,
  CheckCircle2,
  AlertCircle,
  HelpCircle,
  Play
} from 'lucide-react';
import { usePipeline } from '../context/PipelineContext';
import { ProgressStepper } from '../components/ProgressStepper';

export const UploadPage = () => {
  const fileInputRef = useRef(null);
  const {
    profile,
    samples,
    isRunning,
    activeStepIndex,
    error,
    targetColumnOverride,
    setTargetColumnOverride,
    problemTypeOverride,
    setProblemTypeOverride,
    handleUploadFile,
    handleSelectSample,
    handleRunPipeline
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
      <div className="py-12">
        <ProgressStepper currentStepIndex={activeStepIndex} />
      </div>
    );
  }

  return (
    <div className="max-w-5xl mx-auto space-y-10 py-6">
      {/* Header */}
      <div className="text-center space-y-3">
        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-brand-500/10 text-brand-400 border border-brand-500/20 text-xs font-medium">
          <Sparkles className="w-3.5 h-3.5" />
          <span>Autonomous Machine Learning &amp; Feature Engine</span>
        </div>
        <h1 className="text-3xl sm:text-4xl font-extrabold tracking-tight text-white">
          Upload Dataset &amp; Run Autonomous ML
        </h1>
        <p className="text-slate-400 text-sm max-w-2xl mx-auto">
          Upload any CSV dataset. Our lightweight AI agents will automatically inspect schema, determine the problem type, sanitize data, engineer features, benchmark ML models, and audit for leakage.
        </p>
      </div>

      {error && (
        <div className="p-4 rounded-xl bg-rose-500/10 border border-rose-500/30 text-rose-400 text-sm flex items-start gap-3">
          <AlertCircle className="w-5 h-5 flex-shrink-0 mt-0.5" />
          <div className="flex-1">
            <h4 className="font-semibold">Execution Error</h4>
            <p className="text-xs text-rose-300 mt-0.5">{error}</p>
          </div>
        </div>
      )}

      {/* Upload Dropzone & Sample Cards */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
        {/* Dropzone */}
        <div className="lg:col-span-7 space-y-6">
          <div
            onDragOver={(e) => e.preventDefault()}
            onDrop={onDrop}
            onClick={() => fileInputRef.current?.click()}
            className={`border-2 border-dashed rounded-2xl p-8 text-center cursor-pointer transition-all duration-200 ${
              profile
                ? 'border-emerald-500/50 bg-emerald-500/5 hover:bg-emerald-500/10'
                : 'border-slate-700/80 bg-slate-900/40 hover:border-brand-500/50 hover:bg-slate-900/80'
            }`}
          >
            <input
              ref={fileInputRef}
              type="file"
              accept=".csv,.CSV"
              onChange={onFileSelect}
              className="hidden"
            />
            <div className="w-14 h-14 mx-auto mb-4 rounded-2xl bg-brand-500/10 border border-brand-500/20 flex items-center justify-center text-brand-400">
              <UploadCloud className="w-7 h-7" />
            </div>
            <h3 className="text-base font-semibold text-white">
              {profile ? 'Choose a different CSV file' : 'Click or Drag & Drop CSV dataset'}
            </h3>
            <p className="text-xs text-slate-400 mt-1 max-w-sm mx-auto">
              Supports standard tabular CSV formats. Automatically detects numerical and categorical columns.
            </p>
          </div>

          {/* If dataset profile loaded, show Configuration & Inspection */}
          {profile && (
            <div className="glass-card rounded-2xl p-6 border border-brand-500/30 space-y-5 animate-in fade-in duration-300">
              <div className="flex items-center justify-between pb-4 border-b border-slate-800">
                <div className="flex items-center gap-3">
                  <div className="p-2 rounded-lg bg-brand-500/10 text-brand-400">
                    <FileSpreadsheet className="w-5 h-5" />
                  </div>
                  <div>
                    <h4 className="text-sm font-semibold text-white">{profile.filename}</h4>
                    <span className="text-xs text-slate-400 font-mono">
                      {profile.num_rows.toLocaleString()} rows &times; {profile.num_cols} columns
                    </span>
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  <span className="text-xs text-emerald-400 bg-emerald-500/10 border border-emerald-500/20 px-2.5 py-1 rounded-full flex items-center gap-1 font-medium">
                    <CheckCircle2 className="w-3.5 h-3.5" /> Inspected
                  </span>
                </div>
              </div>

              {/* Target & Problem Configuration */}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1.5 flex items-center gap-1">
                    Target Column
                    <span className="text-[10px] text-brand-400 normal-case font-normal">(AI Auto-detected)</span>
                  </label>
                  <select
                    value={targetColumnOverride}
                    onChange={(e) => setTargetColumnOverride(e.target.value)}
                    className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-xs text-white focus:outline-none focus:border-brand-500"
                  >
                    {profile.columns.map((c) => (
                      <option key={c.name} value={c.name}>
                        {c.name} ({c.inferred_type}, {c.unique_count} distinct)
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1.5">
                    Problem Type
                  </label>
                  <select
                    value={problemTypeOverride}
                    onChange={(e) => setProblemTypeOverride(e.target.value)}
                    className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-xs text-white focus:outline-none focus:border-brand-500"
                  >
                    <option value="classification">Classification (Predict Category/Class)</option>
                    <option value="regression">Regression (Predict Continuous Value)</option>
                  </select>
                </div>
              </div>

              {/* Run Button */}
              <button
                onClick={handleRunPipeline}
                className="w-full py-3 px-4 rounded-xl bg-gradient-to-r from-brand-600 to-sky-500 hover:from-brand-500 hover:to-sky-400 text-white font-semibold text-sm shadow-lg shadow-brand-500/25 flex items-center justify-center gap-2 transition-all duration-200 transform hover:scale-[1.01]"
              >
                <Play className="w-4 h-4 fill-white" />
                <span>Launch Autonomous Data Science Pipeline</span>
                <ArrowRight className="w-4 h-4" />
              </button>
            </div>
          )}
        </div>

        {/* 1-Click Samples Gallery */}
        <div className="lg:col-span-5 space-y-4">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold uppercase tracking-wider text-slate-400 flex items-center gap-1.5">
              <Database className="w-4 h-4 text-brand-400" />
              1-Click Sample Datasets
            </span>
            <span className="text-[11px] text-slate-500">No file required</span>
          </div>

          <div className="space-y-3">
            {samples.map((sample) => (
              <div
                key={sample.id}
                onClick={() => handleSelectSample(sample.id)}
                className={`glass-card p-4 rounded-xl cursor-pointer transition-all duration-200 hover:border-brand-500/50 ${
                  profile?.dataset_id === sample.id ? 'border-brand-500/80 bg-brand-500/10' : ''
                }`}
              >
                <div className="flex items-start justify-between">
                  <div>
                    <h4 className="text-sm font-semibold text-white">{sample.name}</h4>
                    <span className="text-[11px] text-slate-400 block mt-0.5">{sample.description}</span>
                  </div>
                  <span
                    className={`text-[10px] uppercase font-mono px-2 py-0.5 rounded font-semibold ${
                      sample.problem_type === 'classification'
                        ? 'bg-sky-500/10 text-sky-400 border border-sky-500/20'
                        : 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20'
                    }`}
                  >
                    {sample.problem_type}
                  </span>
                </div>

                <div className="mt-3 flex items-center gap-3 text-[11px] text-slate-400 font-mono">
                  <span>Target: <strong className="text-slate-200">{sample.target_column}</strong></span>
                  <span>&bull;</span>
                  <span>{sample.num_rows} rows</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};
