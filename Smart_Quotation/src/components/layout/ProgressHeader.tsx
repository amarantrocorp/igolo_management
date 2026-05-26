import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import { getRoomBySlug } from '../../data/rooms';
import { useQuotation } from '../../context/QuotationContext';
import { parseRoomPath } from '../../utils/roomRoute';
import { findItem, findItemType } from '../../data/catalog';
import type { RoomSlug } from '../../data/rooms';
import ThemeToggle from './ThemeToggle';

export default function ProgressHeader() {
  const { pathname } = useLocation();
  const { configuredCount, totalRooms, rooms } = useQuotation();
  const { slug, itemId, typeId, step } = parseRoomPath(pathname);

  const pct = totalRooms === 0 ? 0 : Math.round((configuredCount / totalRooms) * 100);
  const currentRoom = slug ? getRoomBySlug(slug) : undefined;

  let headline = 'Your flat';
  let sub = '';

  if (step === 'quotation') {
    headline = 'Final quotation';
    sub = 'Review totals, share with the client, and lock the scope.';
  } else if (step === 'home') {
    headline = 'Choose a space';
    sub = 'Pick a room to start adding line items. One focus at a time.';
  } else if (step === 'room' && currentRoom) {
    headline = currentRoom.name;
    const count = rooms[currentRoom.slug as RoomSlug]?.lineItems.length ?? 0;
    sub = count
      ? `${count} item${count === 1 ? '' : 's'} saved. Add more or move on.`
      : 'Pick the first item to configure for this room.';
  } else if (step === 'item-type' && currentRoom && slug && itemId) {
    const it = findItem(slug as RoomSlug, itemId);
    headline = it ? `${currentRoom.name} · ${it.label}` : currentRoom.name;
    sub = 'Choose the variant the client likes. Each one has 4 tiers.';
  } else if (step === 'configure' && currentRoom && slug && itemId && typeId) {
    const t = findItemType(slug as RoomSlug, itemId, typeId);
    headline = t ? `${currentRoom.name} · ${t.label}` : currentRoom.name;
    sub = 'Pick the tier, fine-tune options, watch the price update live.';
  }

  return (
    <header className="sq-progress-header">
      <nav className="sq-nav" aria-label="Primary">
        <Link to="/" className="sq-nav__brand">
          <span className="sq-nav__brand-mark" aria-hidden />
          <span className="sq-nav__brand-text">Igolo Smart Quotation</span>
        </Link>
        <div className="sq-nav__links">
          <ThemeToggle />
          {step !== 'home' && (
            <Link to="/" className="sq-nav__link" aria-label="Back to all rooms">
              <span aria-hidden>←</span> All rooms
            </Link>
          )}
          {step !== 'quotation' && (
            <Link to="/quotation" className="sq-nav__link">
              Final quotation
            </Link>
          )}
        </div>
      </nav>
      <div className="sq-progress-header__top">
        <div>
          <p className="sq-progress-header__eyebrow">3BHK · Live estimate</p>
          <h1 className="sq-progress-header__title">{headline}</h1>
          <p className="sq-progress-header__sub">{sub}</p>
        </div>
        <div className="sq-progress-header__stats" aria-live="polite">
          <span className="sq-progress-header__stat">
            <span className="sq-progress-header__stat-label">Rooms touched</span>
            <span className="sq-progress-header__stat-value">
              {configuredCount}/{totalRooms}
            </span>
          </span>
          <span className="sq-progress-header__stat">
            <span className="sq-progress-header__stat-label">Coverage</span>
            <span className="sq-progress-header__stat-value">{pct}%</span>
          </span>
        </div>
      </div>
      <div
        className="sq-progress-bar"
        role="progressbar"
        aria-valuenow={pct}
        aria-valuemin={0}
        aria-valuemax={100}
      >
        <div className="sq-progress-bar__fill" style={{ width: `${pct}%` }} />
      </div>
    </header>
  );
}
