import React from 'react';
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { QuotationProvider } from './context/QuotationContext';
import AppShell from './components/layout/AppShell';
import RoomSelectionPage from './pages/RoomSelectionPage';
import RoomDashboardPage from './pages/RoomDashboardPage';
import ItemTypePage from './pages/ItemTypePage';
import ConfiguratorPage from './pages/ConfiguratorPage';
import FinalQuotationPage from './pages/FinalQuotationPage';

export default function App() {
  return (
    <BrowserRouter>
      <QuotationProvider>
        <Routes>
          <Route element={<AppShell />}>
            <Route path="/" element={<RoomSelectionPage />} />
            <Route path="/room/:slug" element={<RoomDashboardPage />} />
            <Route path="/room/:slug/items/:itemId" element={<ItemTypePage />} />
            <Route
              path="/room/:slug/items/:itemId/types/:typeId"
              element={<ConfiguratorPage />}
            />
            <Route path="/quotation" element={<FinalQuotationPage />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Route>
        </Routes>
      </QuotationProvider>
    </BrowserRouter>
  );
}
