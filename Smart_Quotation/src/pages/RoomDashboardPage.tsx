import React from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { getRoomBySlug } from '../data/rooms';
import type { RoomSlug } from '../data/rooms';
import { getItemsForRoom } from '../data/catalog';
import { useQuotation } from '../context/QuotationContext';
import ComponentIcon from '../components/configurator/ComponentIcon';
import { formatINR } from '../utils/money';
import { TIER_LABEL } from '../data/tiers';

export default function RoomDashboardPage() {
  const { slug } = useParams<{ slug: string }>();
  const navigate = useNavigate();
  const room = slug ? getRoomBySlug(slug) : undefined;
  const { rooms, roomTotal, removeLineItem, setRoomCompleted } = useQuotation();

  if (!room) {
    return (
      <div className="sq-empty sq-glass">
        <p>That room is no longer in the catalog.</p>
        <Link to="/" className="sq-link">
          Back to room picker
        </Link>
      </div>
    );
  }

  const roomSlug = room.slug as RoomSlug;
  const bucket = rooms[roomSlug];
  const items = getItemsForRoom(roomSlug);
  const total = roomTotal(roomSlug);
  const completed = bucket?.completed ?? false;

  return (
    <div className="sq-room-dashboard">
      <header className="sq-room-dashboard__hero sq-glass">
        <div>
          <p className="sq-eyebrow">Room dashboard</p>
          <h2 className="sq-room-dashboard__title">{room.name}</h2>
          <p className="sq-room-dashboard__tagline">{room.tagline}</p>
        </div>
        <div className="sq-room-dashboard__totals" aria-live="polite">
          <span className="sq-room-dashboard__total-label">Room total</span>
          <span className="sq-room-dashboard__total-value sq-price" key={total}>
            {formatINR(total)}
          </span>
          <span className="sq-room-dashboard__count">
            {(bucket?.lineItems.length ?? 0)} saved item
            {(bucket?.lineItems.length ?? 0) === 1 ? '' : 's'}
          </span>
        </div>
      </header>

      {bucket && bucket.lineItems.length > 0 && (
        <section className="sq-saved sq-glass">
          <header className="sq-saved__head">
            <h3 className="sq-saved__title">Saved line items</h3>
            <p className="sq-saved__hint">Edit or delete any item. Totals update live.</p>
          </header>
          <ul className="sq-saved__list">
            {bucket.lineItems.map((li) => (
              <li key={li.id} className="sq-saved__row">
                <div className="sq-saved__lead">
                  <strong className="sq-saved__label">{li.itemLabel}</strong>
                  <span className="sq-saved__sub">
                    {li.itemTypeLabel} · {li.packageName}
                  </span>
                </div>
                <div className="sq-saved__price sq-price">{formatINR(li.finalPrice)}</div>
                <div className="sq-saved__actions">
                  <button
                    type="button"
                    className="sq-btn sq-btn--ghost"
                    onClick={() =>
                      navigate(
                        `/room/${roomSlug}/items/${li.itemId}/types/${li.itemTypeId}?edit=${li.id}`,
                      )
                    }
                  >
                    Edit
                  </button>
                  <button
                    type="button"
                    className="sq-btn sq-btn--danger-ghost"
                    onClick={() => removeLineItem(roomSlug, li.id)}
                    aria-label={`Remove ${li.itemLabel}`}
                  >
                    Remove
                  </button>
                </div>
              </li>
            ))}
          </ul>
          <footer className="sq-saved__foot">
            <label className="sq-check">
              <input
                type="checkbox"
                checked={completed}
                onChange={(e) => setRoomCompleted(roomSlug, e.target.checked)}
              />
              <span>Mark room as finalised</span>
            </label>
          </footer>
        </section>
      )}

      <section className="sq-item-picker">
        <header className="sq-item-picker__head">
          <h3 className="sq-item-picker__title">
            {bucket && bucket.lineItems.length > 0 ? 'Add another item' : 'Add an item'}
          </h3>
          <p className="sq-item-picker__hint">
            Tap an item, choose its variant, then pick a tier.
          </p>
        </header>
        {items.length === 0 ? (
          <div className="sq-empty sq-glass">
            <p>No items configured for this room yet.</p>
            <Link to="/" className="sq-link">Back to rooms</Link>
          </div>
        ) : (
          <div className="sq-item-grid">
            {items.map((it) => (
              <button
                key={it.id}
                type="button"
                className="sq-item-card sq-glass"
                onClick={() =>
                  navigate(`/room/${roomSlug}/items/${it.id}`)
                }
              >
                <span className="sq-item-card__icon" aria-hidden>
                  <ComponentIcon iconKey={it.iconKey} size={28} />
                </span>
                <span className="sq-item-card__body">
                  <span className="sq-item-card__label">{it.label}</span>
                  <span className="sq-item-card__sub">{it.description}</span>
                  <span className="sq-item-card__count">
                    {it.types.length} variant{it.types.length === 1 ? '' : 's'} ·{' '}
                    {Object.keys(TIER_LABEL).length} tiers each
                  </span>
                </span>
              </button>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
