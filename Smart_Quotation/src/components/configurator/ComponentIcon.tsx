import React from 'react';

type IconRender = JSX.Element;

const ICONS: Record<string, IconRender> = {
  build: (
    <>
      <path d="M4 6h16M4 12h16M4 18h16" />
      <circle cx="7" cy="6" r="1" />
      <circle cx="12" cy="12" r="1" />
      <circle cx="17" cy="18" r="1" />
    </>
  ),
  'wardrobe-type': (
    <>
      <rect x="5" y="3" width="14" height="18" rx="1" />
      <path d="M12 3v18" />
      <path d="M10 11v2M14 11v2" />
    </>
  ),
  'bed-type': (
    <>
      <path d="M3 18v-5a3 3 0 013-3h12a3 3 0 013 3v5" />
      <path d="M3 18h18" />
      <path d="M3 18v2M21 18v2" />
      <rect x="7" y="6" width="5" height="4" rx="1" />
    </>
  ),
  ceiling: (
    <>
      <path d="M3 5h18" />
      <path d="M5 9h14" />
      <path d="M7 13h10" />
      <path d="M9 17h6" />
    </>
  ),
  'wall-finish': (
    <>
      <rect x="3" y="4" width="18" height="16" rx="1" />
      <path d="M3 10h18M3 16h18" />
      <path d="M9 4v6M15 10v6M9 16v4" />
    </>
  ),
  lighting: (
    <>
      <path d="M12 3a5 5 0 015 5c0 2.5-2 4-3 5v2H10v-2c-1-1-3-2.5-3-5a5 5 0 015-5z" />
      <path d="M10 18h4M11 21h2" />
    </>
  ),
  accessories: (
    <>
      <path d="M12 3l2 5 5 1-3.5 3.5L16 18l-4-2.5L8 18l.5-5.5L5 9l5-1 2-5z" />
    </>
  ),
  'tv-unit': (
    <>
      <rect x="3" y="5" width="18" height="11" rx="1" />
      <path d="M8 20h8M12 16v4" />
    </>
  ),
  'dining-unit': (
    <>
      <path d="M3 8h18l-2 4H5z" />
      <path d="M6 12v8M18 12v8" />
      <path d="M4 20h16" />
    </>
  ),
  'cabinet-type': (
    <>
      <rect x="4" y="3" width="16" height="18" rx="1" />
      <path d="M4 12h16" />
      <circle cx="9" cy="8" r="0.6" />
      <circle cx="15" cy="8" r="0.6" />
      <circle cx="9" cy="17" r="0.6" />
      <circle cx="15" cy="17" r="0.6" />
    </>
  ),
  countertop: (
    <>
      <path d="M3 10h18v3H3z" />
      <path d="M5 13v8M19 13v8" />
      <path d="M5 17h14" />
    </>
  ),
  sink: (
    <>
      <path d="M3 10h18v3H3z" />
      <path d="M5 13c0 4 3 7 7 7s7-3 7-7" />
      <path d="M12 5v3" />
      <path d="M10 4h4" />
    </>
  ),
  chimney: (
    <>
      <path d="M6 21V11l6-6 6 6v10" />
      <path d="M10 21v-5h4v5" />
      <path d="M9 13h6" />
    </>
  ),
  'utility-setup': (
    <>
      <rect x="4" y="4" width="16" height="16" rx="1" />
      <circle cx="12" cy="13" r="4" />
      <circle cx="17" cy="7" r="0.7" />
      <path d="M10 13a2 2 0 014 0" />
    </>
  ),
  'vanity-type': (
    <>
      <rect x="5" y="5" width="14" height="7" rx="1" />
      <path d="M7 12v8M17 12v8" />
      <path d="M9 15h6M9 18h6" />
    </>
  ),
  'vanity-material': (
    <>
      <rect x="5" y="5" width="14" height="7" rx="1" />
      <path d="M7 12v8M17 12v8" />
      <path d="M9 15h6M9 18h6" />
    </>
  ),
  mirror: (
    <>
      <rect x="7" y="3" width="10" height="18" rx="5" />
      <path d="M9 7c0 2 2 4 4 4" />
    </>
  ),
  'glass-partition': (
    <>
      <path d="M5 3v18M10 3v18M15 3v18M20 3v18" />
    </>
  ),
  'tile-category': (
    <>
      <rect x="4" y="4" width="7" height="7" />
      <rect x="13" y="4" width="7" height="7" />
      <rect x="4" y="13" width="7" height="7" />
      <rect x="13" y="13" width="7" height="7" />
    </>
  ),
  'cp-fittings': (
    <>
      <rect x="9" y="3" width="6" height="6" rx="1" />
      <path d="M12 9v6M9 15h6M12 18v3" />
      <path d="M10 21h4" />
    </>
  ),
  'mandir-type': (
    <>
      <path d="M12 2l8 6v2l-2 1v10H6V11l-2-1V8l8-6z" />
      <path d="M10 21v-7h4v7" />
      <path d="M12 6v3" />
    </>
  ),
  'back-panel': (
    <>
      <rect x="4" y="4" width="16" height="16" rx="1" />
      <path d="M4 9h16M4 14h16M4 19h16" />
    </>
  ),
  storage: (
    <>
      <rect x="4" y="6" width="16" height="12" rx="1" />
      <path d="M4 10h16M4 14h16" />
      <circle cx="11" cy="8" r="0.6" />
      <circle cx="11" cy="12" r="0.6" />
      <circle cx="11" cy="16" r="0.6" />
    </>
  ),
  seating: (
    <>
      <path d="M5 20v-6a4 4 0 014-4h6a4 4 0 014 4v6" />
      <path d="M3 14h18" />
      <path d="M5 20v2M19 20v2" />
    </>
  ),
  flooring: (
    <>
      <rect x="3" y="4" width="6" height="6" />
      <rect x="9" y="4" width="6" height="6" />
      <rect x="15" y="4" width="6" height="6" />
      <rect x="3" y="10" width="6" height="6" />
      <rect x="9" y="10" width="6" height="6" />
      <rect x="15" y="10" width="6" height="6" />
      <rect x="3" y="16" width="6" height="4" />
      <rect x="9" y="16" width="6" height="4" />
      <rect x="15" y="16" width="6" height="4" />
    </>
  ),
  'study-unit': (
    <>
      <path d="M3 16h18v4H3z" />
      <path d="M5 16V8h14v8" />
      <path d="M7 12h10" />
      <path d="M9 8V4h6v4" />
    </>
  ),
};

export default function ComponentIcon({
  iconKey,
  size = 28,
}: {
  iconKey: string;
  size?: number;
}) {
  const content = ICONS[iconKey] ?? ICONS.build;
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.6"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden
    >
      {content}
    </svg>
  );
}
