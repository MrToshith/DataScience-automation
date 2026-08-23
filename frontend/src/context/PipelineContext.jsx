import React, { createContext, useContext, useState, useEffect } from 'react';
import { api } from '../services/api';

const PipelineContext = createContext(null);

export const PipelineProvider = ({ children }) => {
  const [profile, setProfile] = useState(null);
  const [runResult, setRunResult] = useState(null);
  const [currentTab, setCurrentTab] = useState('upload');
  const [isRunning, setIsRunning] = useState(false);
  const [activeStageIndex, setActiveStageIndex] = useState(0);
  const [samples, setSamples] = useState([]);
  const [error, setError] = useState(null);
  const [targetColumnOverride, setTargetColumnOverride] = useState('');
  const [problemTypeOverride, setProblemTypeOverride] = useState('');

  useEffect(() => {
    loadSamples();
  }, []);

  const loadSamples = async () => {
    try {
      const data = await api.getSamples();
      setSamples(data);
    } catch (err) {
      console.error("Failed to load sample datasets", err);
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
      setError(err.message || 'Failed to upload dataset.');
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

  const handleRunAnalysis = async () => {
    if (!profile) return;
    setError(null);
    setIsRunning(true);
    setActiveStageIndex(0);

    // Track stages naturally as request processes
    const timer = setInterval(() => {
      setActiveStageIndex(prev => (prev < 6 ? prev + 1 : prev));
    }, 250);

    try {
      const targetCol = targetColumnOverride || profile.detected_target;
      const pType = problemTypeOverride || profile.detected_problem_type;

      const result = await api.runAnalysis(profile.dataset_id, targetCol, pType);
      clearInterval(timer);
      setRunResult(result);
      setCurrentTab('overview');
    } catch (err) {
      clearInterval(timer);
      setError(err.message || 'Analysis failed.');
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
        activeStageIndex,
        samples,
        error,
        setError,
        targetColumnOverride,
        setTargetColumnOverride,
        problemTypeOverride,
        setProblemTypeOverride,
        handleUploadFile,
        handleSelectSample,
        handleRunAnalysis,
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
