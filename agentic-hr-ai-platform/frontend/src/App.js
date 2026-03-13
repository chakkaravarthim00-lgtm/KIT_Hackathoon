import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import './styles/main.css';

import Login from './components/Login';
import HomePage from './pages/HomePage';
import HRDashboard from './pages/HRDashboard';
import EmployeePortal from './pages/EmployeePortal';

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/"          element={<Navigate to="/login" replace />} />
        <Route path="/login"     element={<Login />} />
        <Route path="/home"      element={<HomePage />} />
        <Route path="/dashboard" element={<HRDashboard />} />
        <Route path="/portal"    element={<EmployeePortal />} />
        <Route path="*"          element={<Navigate to="/login" replace />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
