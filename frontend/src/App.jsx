import React, { useState } from 'react';
import MainLayout from './layouts/MainLayout';
import Overview from './pages/Overview';
import Exploration from './pages/Exploration';
import ModelRegresi from './pages/ModelRegresi';
import EvaluasiModel from './pages/EvaluasiModel';
import VisualisasiGrafik from './pages/VisualisasiGrafik';
import Prediksi from './pages/Prediksi';
import ProjectInfo from './pages/ProjectInfo';

export default function App() {
  const [activeTab, setActiveTab] = useState('overview');

  const renderContent = () => {
    switch (activeTab) {
      case 'overview':
        return <Overview onNavigate={(tab) => setActiveTab(tab)} />;
      case 'exploration':
        return <Exploration />;
      case 'model':
        return <ModelRegresi onNavigate={(tab) => setActiveTab(tab)} />;
      case 'evaluation':
        return <EvaluasiModel />;
      case 'grafik':
        return <VisualisasiGrafik />;
      case 'prediksi':
        return <Prediksi onNavigate={(tab) => setActiveTab(tab)} />;
      case 'project-info':
        return <ProjectInfo />;
      default:
        return <Overview onNavigate={(tab) => setActiveTab(tab)} />;
    }
  };

  return (
    <MainLayout activeTab={activeTab} setActiveTab={setActiveTab}>
      {renderContent()}
    </MainLayout>
  );
}
