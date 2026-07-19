import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import PageLayout from './components/layout/PageLayout';
import Home from './pages/Home';
import JobProgress from './pages/JobProgress';
import Dashboard from './pages/Dashboard';
import OpportunityDetail from './pages/OpportunityDetail';
import Report from './pages/Report';
import GeneralQA from './pages/GeneralQA';

function App() {
  return (
    <Router>
      <PageLayout>
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/upload" element={<Home />} />
          <Route path="/job/:jobId" element={<JobProgress />} />
          <Route path="/job/:jobId/dashboard" element={<Dashboard />} />
          <Route path="/job/:jobId/opportunity/:opportunityId" element={<OpportunityDetail />} />
          <Route path="/job/:jobId/report" element={<Report />} />
          <Route path="/job/:jobId/qa" element={<GeneralQA />} />
        </Routes>
      </PageLayout>
    </Router>
  );
}

export default App;
