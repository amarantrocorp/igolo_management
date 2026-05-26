import React from 'react';
import { Outlet, useLocation } from 'react-router-dom';
import ProgressHeader from './ProgressHeader';
import BottomActionBar from './BottomActionBar';

export default function AppShell() {
  const location = useLocation();

  return (
    <div className="sq-app">
      <div className="sq-app__bg" aria-hidden />
      <div className="sq-app__content">
        <ProgressHeader />
        <main className="sq-main">
          <div key={location.pathname} className="sq-page">
            <Outlet />
          </div>
        </main>
      </div>
      <BottomActionBar />
    </div>
  );
}
