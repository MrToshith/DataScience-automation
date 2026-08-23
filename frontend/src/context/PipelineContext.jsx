import React, { createContext, useContext, useState, useEffect } from 'react';
import { api } from '../services/api';

const PipelineContext = createContext(null);

export const PipelineProvider = ({ children }) => {
  const [profile, setProfile] = useState(null);
  const [runResult, setRunResult] = useState(null);
  const [currentTab, setCurrentTab] = useState('upload');
  const [isRunning, setIsRunning] = useState(false);
  const [runMode, setRunMode] = useState('fast'); // 'fast' | 'agentic'
  const [activeStepIndex, setActiveStepIndex] = useState(0);
  const [samples, setSamples] = useState([]);
  const [systemStatus, setSystemStatus] = useState(null);
  const [error, setError] = useState(null);
  const [targetColumnOverride, setTargetColumnOverride] = useState('');
  const [problemTypeOverride, setProblemTypeOverride] = useState('');

  useEffect(() => {
    loadInitialData();
  }, []);

  const loadInitialData = async () => {
    try {
      const [sampleData, sysData] = await Promise.all([
        api.getSamples().catch(() => []),
        api.getSystemStatus().catch(() => ({ status: 'online', llm: { available: false, active_model: 'llama3.1:8b' } }))
      ]);
      setSamples(sampleData);
      setSystemStatus(sysData);
    } catch (err) {
      console.error("Failed to load initial metadata", err);
    }
  };

  const handleUploadFile = async (file) => {
    setError(null);
    setIsRunning(true);
    try {
      const prof = await api.uploadCSV(file);
      setProfile(prof);
      setRunResult(null);
      setTargetColumnOverride(prof.detected_target || '');
      setProblemTypeOverride(prof.detected_problem_type || 'classification');
    } catch (err) {
      setError(err.message || 'Failed to upload CSV dataset.');
    } finally {
      setIsRunning(false);
    }
  };

  const handleSelectSample = async (sampleId) => {
    setError(null);
    setIsRunning(true);
    try {
      const prof = await api.loadSample(sampleId);
      setProfile(prof);
      setRunResult(null);
      setTargetColumnOverride(prof.detected_target || '');
      setProblemTypeOverride(prof.detected_problem_type || 'classification');
    } catch (err) {
      setError(err.message || 'Failed to load sample dataset.');
    } finally {
      setIsRunning(false);
    }
  };

  const handleRunPipeline = async (selectedMode) => {
    if (!profile) return;
    const mode = selectedMode || runMode || 'fast';
    setRunMode(mode);
    setError(null);
    setIsRunning(true);
    setActiveStepIndex(0);

    const stepInterval = mode === 'agentic' ? 800 : 350;
    const interval = setInterval(() => {
      setActiveStepIndex((prev) => (prev < 8 ? prev + 1 : prev));
    }, stepInterval);

    try {
      const targetCol = targetColumnOverride || profile.detected_target;
      const pType = problemTypeOverride || profile.detected_problem_type;

      const result = await api.runPipeline(profile.dataset_id, targetCol, pType, mode);
      clearInterval(interval);
      setActiveStepIndex(9);
      setRunResult(result);
      setCurrentTab('dashboard');
    } catch (err) {
      clearInterval(interval);
      setError(err.message || 'Pipeline execution failed.');
    } finally {
      setIsRunning(false);
    }
  };

  const handleReset = () => {
    setProfile(null);
    setRunResult(null);
    setCurrentTab('upload');
    setError(null);
    setTargetColumnOverride('');
    setProblemTypeOverride('');
  };

  return (
    <PipelineContext.Provider
      value={{
        profile,
        setProfile,
        runResult,
        setRunResult,
        currentTab,
        setCurrentTab,
        isRunning,
        runMode,
        setRunMode,
        activeStepIndex,
        samples,
        systemStatus,
        error,
        setError,
        targetColumnOverride,
        setTargetColumnOverride,
        problemTypeOverride,
        setProblemTypeOverride,
        handleUploadFile,
        handleSelectSample,
        handleRunPipeline,
        handleReset
      }}
    >
      {children}
    </PipelineContext.Provider>
  );
};

export const usePipeline = () => {
  const context = useContext(PipelineContext);
  if (!context) {
    throw new Error('usePipeline must be used within a PipelineProvider');
  }
  return context;
};
