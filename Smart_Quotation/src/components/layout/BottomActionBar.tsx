import React, { useEffect, useState } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { ROOMS } from '../../data/rooms';
import type { RoomSlug } from '../../data/rooms';
import { useQuotation } from '../../context/QuotationContext';
import { parseRoomPath } from '../../utils/roomRoute';
import { formatINR } from '../../utils/money';

export default function BottomActionBar() {
  const { saveDraft, totalEstimate, lastSavedAt, rooms } = useQuotation();
  const navigate = useNavigate();
  const location = useLocation();
  const [saveFlash, setSaveFlash] = useState(false);

  const { slug, step } = parseRoomPath(location.pathname);
  const roomSlug = slug as RoomSlug | undefined;

  useEffect(() => {
    if (!lastSavedAt) return;
    setSaveFlash(true);
    const t = window.setTimeout(() => setSaveFlash(false), 1600);
    return () => window.clearTimeout(t);
  }, [lastSavedAt]);

  const nextRoomWithItemsAfter = (afterSlug?: string): RoomSlug | undefined => {
    if (afterSlug) {
      const idx = ROOMS.findIndex((r) => r.slug === afterSlug);
      if (idx >= 0) {
        const rest = ROOMS.slice(idx + 1)[0];
        if (rest) return rest.slug;
      }
    }
    return ROOMS.find((r) => (rooms[r.slug]?.lineItems.length ?? 0) === 0)?.slug;
  };

  let primaryLabel = 'Continue';
  let onPrimary: () => void = () => {};

  if (step === 'quotation') {
    primaryLabel = 'Back to rooms';
    onPrimary = () => navigate('/');
  } else if (step === 'home') {
    const next = ROOMS.find((r) => (rooms[r.slug]?.lineItems.length ?? 0) === 0)?.slug;
    primaryLabel = next ? 'Continue' : 'View quotation';
    onPrimary = () => (next ? navigate(`/room/${next}`) : navigate('/quotation'));
  } else if (step === 'room') {
    const next = nextRoomWithItemsAfter(roomSlug);
    if (next && next !== roomSlug) {
      primaryLabel = 'Next room';
      onPrimary = () => navigate(`/room/${next}`);
    } else {
      primaryLabel = 'View quotation';
      onPrimary = () => navigate('/quotation');
    }
  } else if (step === 'item-type') {
    primaryLabel = 'Back to room';
    onPrimary = () => roomSlug && navigate(`/room/${roomSlug}`);
  } else if (step === 'configure') {
    primaryLabel = 'Back to room';
    onPrimary = () => roomSlug && navigate(`/room/${roomSlug}`);
  }

  return (
    <div className="sq-bottom-bar" role="region" aria-label="Estimate actions">
      <div className="sq-bottom-bar__inner">
        <button
          type="button"
          className={
            'sq-bottom-bar__btn sq-bottom-bar__btn--ghost' +
            (saveFlash ? ' sq-bottom-bar__btn--flash' : '')
          }
          onClick={() => saveDraft()}
        >
          {saveFlash ? 'Draft saved' : 'Save draft'}
        </button>
        <div className="sq-bottom-bar__estimate" aria-live="polite">
          <span className="sq-bottom-bar__estimate-label">Current estimate</span>
          <span className="sq-bottom-bar__estimate-value sq-price" key={totalEstimate}>
            {formatINR(totalEstimate)}
          </span>
        </div>
        <button
          type="button"
          className="sq-bottom-bar__btn sq-bottom-bar__btn--primary"
          onClick={onPrimary}
        >
          {primaryLabel}
        </button>
      </div>
    </div>
  );
}
