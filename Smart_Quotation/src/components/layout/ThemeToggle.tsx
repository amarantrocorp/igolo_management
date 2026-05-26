import React from 'react';
import { useTheme } from '../../context/ThemeContext';

export default function ThemeToggle() {
  const { theme, toggleTheme } = useTheme();
  const nextLabel = theme === 'dark' ? 'Switch to light theme' : 'Switch to dark theme';

  return (
    <button
      type="button"
      className="sq-theme-toggle"
      onClick={toggleTheme}
      aria-pressed={theme === 'light'}
      aria-label={nextLabel}
      title={nextLabel}
    >
      <span className="sq-theme-toggle__icon" aria-hidden>
        {theme === 'dark' ? '☀' : '☾'}
      </span>
      <span className="sq-theme-toggle__text">{theme === 'dark' ? 'Light' : 'Dark'}</span>
    </button>
  );
}
