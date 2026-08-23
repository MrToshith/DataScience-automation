import React, { createContext, useContext, useState, useEffect } from 'react';
import { api } from '../services/api';

const PipelineContext = createContext(null);

export const PipelineProvider = ({ children }) => {
  const [profile, setProfile] = useState(null);
  const [runResult, setRunResult] = useState(null);
  const [currentTab, setCurrentTab] = useState('upload');
  const [isRunning, setIsRunning] = useState(false);
  const [runMode, setRunMode] = useState('fast'); // 'fast' | 'agentic'
  const [liveEvents, setLiveEvents] = useState([]);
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
        api.getSystemStatus().catch(() => ({
          status: 'online',
          engine: 'Scikit-learn + Pandas',
          llm: { online: false, agentic_ready: false, configured_model: 'llama3.1:8b', installed_models: [] }
        }))
      ]);
      setSamples(sampleData);
      setSystemStatus(sysData);
    } catch (err) {
      console.error("Failed to load initial metadata", err);
    }
  };

  const refreshSystemStatus = async () => {
    try {
      const sysData = await api.getSystemStatus();
      setSystemStatus(sysData);
      return sysData;
    } catch {
      return null;
    }
  };

  const handleUploadFile = async (file) => {
    setError(null);
    setIsRunning(true);
    try {
      const prof = await api.uploadCSV(file);
      setProfile(prof);
      setRunResult(null);
      setLiveEvents([]);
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
      setLiveEvents([]);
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
    setLiveEvents([]);

    try {
      const targetCol = targetColumnOverride || profile.detected_target;
      const pType = problemTypeOverride || profile.detected_problem_type;

      // Create and execute run
      const result = await api.createRun(profile.dataset_id, targetCol, pType, mode);
      setRunResult(result);
      setLiveEvents(result.activity || result.agent_timeline || []);
      setCurrentTab('overview');
    } catch (err) {
      setError(err.message || 'Pipeline execution failed.');
    } finally {
      setIsRunning(false);
    }
  };

  const handleReset = () => {
    setProfile(null);
    setRunResult(null);
    setLiveEvents([]);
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
        liveEvents,
        samples,
        systemStatus,
        refreshSystemStatus,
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
