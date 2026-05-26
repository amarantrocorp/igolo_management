import React from 'react';
import { useNavigate } from 'react-router-dom';
import { ROOMS } from '../data/rooms';
import type { RoomSlug } from '../data/rooms';
import { useQuotation } from '../context/QuotationContext';
import { formatINR } from '../utils/money';

export default function RoomSelectionPage() {
  const navigate = useNavigate();
  const { rooms, roomTotal } = useQuotation();

  const goToRoom = (slug: RoomSlug) => navigate(`/room/${slug}`);

  return (
    <div className="sq-room-select">
      <p className="sq-room-select__question">Which space are we discussing first?</p>
      <div className="sq-room-grid">
        {ROOMS.map((room) => {
          const items = rooms[room.slug]?.lineItems.length ?? 0;
          const completed = rooms[room.slug]?.completed ?? false;
          const cost = roomTotal(room.slug);
          return (
            <button
              key={room.slug}
              type="button"
              className={
                'sq-room-card' +
                (items > 0 ? ' sq-room-card--touched' : '') +
                (completed ? ' sq-room-card--done' : '')
              }
              onClick={() => goToRoom(room.slug)}
            >
              <span className="sq-room-card__glow" aria-hidden />
              <span className="sq-room-card__body">
                <span className="sq-room-card__name">{room.name}</span>
                <span className="sq-room-card__tagline">{room.tagline}</span>
                <span className="sq-room-card__meta">
                  {items === 0 ? (
                    <span className="sq-room-card__hint">Add items</span>
                  ) : (
                    <span className="sq-room-card__status">
                      <span className="sq-room-card__tick" aria-hidden>
                        <svg width="16" height="16" viewBox="0 0 24 24" fill="none">
                          <path
                            d="M6 12.5l4 4 8-9"
                            stroke="currentColor"
                            strokeWidth="2.2"
                            strokeLinecap="round"
                            strokeLinejoin="round"
                          />
                        </svg>
                      </span>
                      {items} item{items === 1 ? '' : 's'}
                      {completed ? ' · Locked' : ''}
                    </span>
                  )}
                </span>
              </span>
              <span
                className="sq-room-card__price sq-price"
                aria-label={`Room estimate ${cost}`}
              >
                {formatINR(cost)}
              </span>
            </button>
          );
        })}
      </div>
    </div>
  );
}
