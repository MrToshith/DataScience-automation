import React, { useRef } from 'react';
import {
  UploadCloud,
  FileSpreadsheet,
  Sparkles,
  ArrowRight,
  Database,
  CheckCircle2,
  AlertCircle,
  Play,
  Zap,
  Bot,
  Info,
  ShieldAlert
} from 'lucide-react';
import { usePipeline } from '../context/PipelineContext';
import { AgentActivityStream } from '../components/AgentActivityStream';

export const UploadPage = () => {
  const fileInputRef = useRef(null);
  const {
    profile,
    samples,
    isRunning,
    runMode,
    setRunMode,
    error,
    systemStatus,
    targetColumnOverride,
    setTargetColumnOverride,
    problemTypeOverride,
    setProblemTypeOverride,
    handleUploadFile,
    handleSelectSample,
    handleRunPipeline
  } = usePipeline();

  const isAgenticReady = systemStatus?.llm?.agentic_ready;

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
      <div className="py-12 max-w-3xl mx-auto space-y-6">
        <AgentActivityStream
          runMode={runMode}
          isLiveRunning={true}
          agentModel={systemStatus?.llm?.active_model || 'llama3.1:8b'}
        />
      </div>
    );
  }

  return (
    <div className="max-w-5xl mx-auto space-y-8 py-4">
      {/* Header */}
      <div className="text-center space-y-2">
        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-brand-500/10 text-brand-400 border border-brand-500/20 text-xs font-medium">
          <Sparkles className="w-3.5 h-3.5" />
          <span>Dual-Mode Autonomous Machine Learning</span>
        </div>
        <h1 className="text-3xl font-extrabold tracking-tight text-white">
          Upload Dataset &amp; Launch Autonomous ML
        </h1>
        <p className="text-slate-400 text-xs sm:text-sm max-w-xl mx-auto">
          Choose between fast deterministic automation or genuine AI agentic reasoning with local llama3.1:8b.
        </p>
      </div>

      {error && (
        <div className="p-4 rounded-xl bg-rose-500/10 border border-rose-500/30 text-rose-400 text-sm flex items-start gap-3">
          <AlertCircle className="w-5 h-5 flex-shrink-0 mt-0.5" />
          <div className="flex-1">
            <h4 className="font-semibold text-xs uppercase tracking-wider">Execution Error</h4>
            <p className="text-xs text-rose-300 mt-0.5">{error}</p>
          </div>
        </div>
      )}

      {/* Main Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
        {/* Left Column: Dropzone & Run Configuration */}
        <div className="lg:col-span-7 space-y-5">
          {/* File Dropzone */}
          <div
            onDragOver={(e) => e.preventDefault()}
            onDrop={onDrop}
            onClick={() => fileInputRef.current?.click()}
            className={`border-2 border-dashed rounded-2xl p-6 text-center cursor-pointer transition-all duration-200 ${
              profile
                ? 'border-emerald-500/50 bg-emerald-500/5 hover:bg-emerald-500/10'
                : 'border-slate-800 bg-slate-900/40 hover:border-brand-500/50 hover:bg-slate-900/70'
            }`}
          >
            <input
              ref={fileInputRef}
              type="file"
              accept=".csv,.CSV"
              onChange={onFileSelect}
              className="hidden"
            />
            <div className="w-12 h-12 mx-auto mb-3 rounded-xl bg-brand-500/10 border border-brand-500/20 flex items-center justify-center text-brand-400">
              <UploadCloud className="w-6 h-6" />
            </div>
            <h3 className="text-sm font-semibold text-white">
              {profile ? 'Choose a different CSV file' : 'Click or Drag & Drop CSV dataset'}
            </h3>
            <p className="text-xs text-slate-400 mt-1 max-w-sm mx-auto">
              Tabular CSV format with numerical and categorical features.
            </p>
          </div>

          {/* If dataset profile loaded, show Configuration & Mode Selection */}
          {profile && (
            <div className="glass-card rounded-2xl p-5 border border-brand-500/30 space-y-5 animate-in fade-in duration-300">
              <div className="flex items-center justify-between pb-3 border-b border-slate-800">
                <div className="flex items-center gap-2.5">
                  <div className="p-2 rounded-lg bg-brand-500/10 text-brand-400">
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
                  <CheckCircle2 className="w-3 h-3" /> Inspected
                </span>
              </div>

              {/* Target & Problem Configuration */}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <div>
                  <label className="block text-[11px] font-semibold uppercase tracking-wider text-slate-400 mb-1">
                    Target Column <span className="text-brand-400 font-normal">(Detected)</span>
                  </label>
                  <select
                    value={targetColumnOverride}
                    onChange={(e) => setTargetColumnOverride(e.target.value)}
                    className="w-full bg-slate-950 border border-slate-700 rounded-lg px-2.5 py-1.5 text-xs text-white focus:outline-none focus:border-brand-500 font-mono"
                  >
                    {profile.columns.map((c) => (
                      <option key={c.name} value={c.name}>
                        {c.name} ({c.inferred_type})
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="block text-[11px] font-semibold uppercase tracking-wider text-slate-400 mb-1">
                    Problem Type
                  </label>
                  <select
                    value={problemTypeOverride}
                    onChange={(e) => setProblemTypeOverride(e.target.value)}
                    className="w-full bg-slate-950 border border-slate-700 rounded-lg px-2.5 py-1.5 text-xs text-white focus:outline-none focus:border-brand-500"
                  >
                    <option value="classification">Classification (Predict Category)</option>
                    <option value="regression">Regression (Predict Number)</option>
                  </select>
                </div>
              </div>

              {/* Mode Selection Cards */}
              <div className="space-y-2 pt-1">
                <label className="block text-[11px] font-bold uppercase tracking-wider text-slate-300">
                  Select Execution Mode
                </label>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  {/* Mode 1: Fast Automation */}
                  <div
                    onClick={() => setRunMode('fast')}
                    className={`p-3.5 rounded-xl border cursor-pointer transition-all duration-200 ${
                      runMode === 'fast'
                        ? 'border-brand-500 bg-brand-500/10 shadow-md shadow-brand-500/10'
                        : 'border-slate-800 bg-slate-950/60 hover:border-slate-700'
                    }`}
                  >
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-1.5 font-bold text-xs text-brand-300">
                        <Zap className="w-3.5 h-3.5 text-brand-400" />
                        <span>Fast Automation</span>
                      </div>
                      <span className="text-[10px] font-mono font-semibold px-1.5 py-0.5 rounded bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
                        Recommended
                      </span>
                    </div>
                    <p className="text-[11px] text-slate-400 mt-1.5 leading-snug">
                      Direct deterministic pipeline with Scikit-learn + Pandas and fast AI narrative.
                    </p>
                    <span className="text-[10px] text-slate-500 block mt-2 font-mono">
                      Fast execution
                    </span>
                  </div>

                  {/* Mode 2: Agentic Reasoning */}
                  <div
                    onClick={() => setRunMode('agentic')}
                    className={`p-3.5 rounded-xl border cursor-pointer transition-all duration-200 ${
                      runMode === 'agentic'
                        ? 'border-indigo-500 bg-indigo-500/10 shadow-md shadow-indigo-500/10'
                        : 'border-slate-800 bg-slate-950/60 hover:border-slate-700'
                    }`}
                  >
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-1.5 font-bold text-xs text-indigo-300">
                        <Sparkles className="w-3.5 h-3.5 text-indigo-400" />
                        <span>Agentic Reasoning</span>
                      </div>
                      <span
                        className={`text-[10px] font-mono px-1.5 py-0.5 rounded border ${
                          isAgenticReady
                            ? 'bg-indigo-500/10 text-indigo-400 border-indigo-500/20'
                            : 'bg-amber-500/10 text-amber-400 border-amber-500/20'
                        }`}
                      >
                        {isAgenticReady ? 'llama3.1:8b' : 'Requires llama3.1:8b'}
                      </span>
                    </div>
                    <p className="text-[11px] text-slate-400 mt-1.5 leading-snug">
                      AI agent dynamically reasons over data findings, investigates anomalies, and ablates proxy features.
                    </p>
                    {!isAgenticReady && (
                      <span className="text-[10px] text-amber-400/90 block mt-1 font-mono">
                        Run 'ollama run llama3.1:8b' to enable
                      </span>
                    )}
                  </div>
                </div>
              </div>

              {/* Run CTA Button */}
              <button
                onClick={() => handleRunPipeline(runMode)}
                className={`w-full py-3 px-4 rounded-xl font-semibold text-xs uppercase tracking-wider text-white shadow-lg flex items-center justify-center gap-2 transition-all duration-200 transform hover:scale-[1.01] ${
                  runMode === 'agentic'
                    ? 'bg-gradient-to-r from-indigo-600 to-sky-600 hover:from-indigo-500 hover:to-sky-500 shadow-indigo-500/25'
                    : 'bg-gradient-to-r from-brand-600 to-sky-500 hover:from-brand-500 hover:to-sky-400 shadow-brand-500/25'
                }`}
              >
                <Play className="w-3.5 h-3.5 fill-white" />
                <span>
                  {runMode === 'agentic' ? 'Launch Agentic Reasoning Run' : 'Launch Fast Automation Run'}
                </span>
                <ArrowRight className="w-3.5 h-3.5" />
              </button>
            </div>
          )}
        </div>

        {/* Right Column: 1-Click Samples Gallery */}
        <div className="lg:col-span-5 space-y-3">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold uppercase tracking-wider text-slate-400 flex items-center gap-1.5">
              <Database className="w-3.5 h-3.5 text-brand-400" />
              1-Click Benchmark Datasets
            </span>
            <span className="text-[11px] text-slate-500">Ready to test</span>
          </div>

          <div className="space-y-2.5">
            {samples.map((sample) => {
              const isLeaky = sample.id === 'sample_fraud_detection_leaky';

              return (
                <div
                  key={sample.id}
                  onClick={() => handleSelectSample(sample.id)}
                  className={`glass-card p-3.5 rounded-xl cursor-pointer transition-all duration-200 hover:border-brand-500/50 ${
                    profile?.dataset_id === sample.id ? 'border-brand-500/80 bg-brand-500/10' : ''
                  }`}
                >
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <div className="flex items-center gap-2">
                        <h4 className="text-xs font-semibold text-white">{sample.name}</h4>
                        {isLeaky && (
                          <span className="text-[9px] uppercase font-mono px-1.5 py-0.5 rounded font-bold bg-amber-500/20 text-amber-300 border border-amber-500/30 flex items-center gap-1">
                            <ShieldAlert className="w-3 h-3" /> Ablation Demo
                          </span>
                        )}
                      </div>
                      <span className="text-[11px] text-slate-400 block mt-0.5 leading-snug">{sample.description}</span>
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

                  <div className="mt-2 flex items-center gap-2 text-[10px] text-slate-400 font-mono">
                    <span>Target: <strong className="text-slate-200">{sample.target_column}</strong></span>
                    <span>&bull;</span>
                    <span>{sample.num_rows} rows</span>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </div>
    </div>
  );
};
