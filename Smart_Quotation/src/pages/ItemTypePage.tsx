import React, { useEffect } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import type { RoomSlug } from '../data/rooms';
import { getRoomBySlug } from '../data/rooms';
import { findItem } from '../data/catalog';
import { TIER_LABEL, TIER_ORDER } from '../data/tiers';
import { formatINR } from '../utils/money';
import { defaultBasePrice } from '../utils/pricing';
import ComponentIcon from '../components/configurator/ComponentIcon';

export default function ItemTypePage() {
  const { slug, itemId } = useParams<{ slug: string; itemId: string }>();
  const navigate = useNavigate();
  const room = slug ? getRoomBySlug(slug) : undefined;
  const item = room && itemId ? findItem(room.slug as RoomSlug, itemId) : undefined;

  // If the item has exactly one variant, auto-skip to configurator.
  useEffect(() => {
    if (item && item.types.length === 1) {
      navigate(`/room/${slug}/items/${item.id}/types/${item.types[0].id}`, {
        replace: true,
      });
    }
  }, [item, navigate, slug]);

  if (!room || !item) {
    return (
      <div className="sq-empty sq-glass">
        <p>That item is no longer in the catalog.</p>
        <Link to="/" className="sq-link">
          Back to rooms
        </Link>
      </div>
    );
  }

  return (
    <div className="sq-type-picker">
      <header className="sq-type-picker__head sq-glass">
        <span className="sq-type-picker__icon" aria-hidden>
          <ComponentIcon iconKey={item.iconKey} size={28} />
        </span>
        <div>
          <p className="sq-eyebrow">{room.name} · choose variant</p>
          <h2 className="sq-type-picker__title">{item.label}</h2>
          <p className="sq-type-picker__sub">{item.description}</p>
        </div>
      </header>

      <div className="sq-type-grid">
        {item.types.map((t) => {
          return (
            <button
              key={t.id}
              type="button"
              className="sq-type-card sq-glass"
              onClick={() =>
                navigate(`/room/${room.slug}/items/${item.id}/types/${t.id}`)
              }
            >
              <span className="sq-type-card__top">
                <span className="sq-type-card__label">{t.label}</span>
                <span className="sq-type-card__mode">
                  {t.calcMode === 'sqft'
                    ? `${t.defaults.width} × ${t.defaults.height} ft default`
                    : t.calcMode === 'runft'
                      ? `${t.defaults.length} running ft default`
                      : 'Fixed-price item'}
                </span>
              </span>
              <p className="sq-type-card__desc">{t.description}</p>
              <ul className="sq-type-card__tiers">
                {TIER_ORDER.map((tier) => {
                  const amount = defaultBasePrice(t, tier);
                  return (
                    <li key={tier} className={`sq-type-card__tier sq-type-card__tier--${tier}`}>
                      <span className="sq-type-card__tier-label">{TIER_LABEL[tier]}</span>
                      <span className="sq-type-card__tier-price sq-price">
                        {formatINR(amount)}
                      </span>
                    </li>
                  );
                })}
              </ul>
            </button>
          );
        })}
      </div>

      <div className="sq-type-picker__back">
        <Link to={`/room/${room.slug}`} className="sq-link">
          ← Back to {room.name}
        </Link>
      </div>
    </div>
  );
}
