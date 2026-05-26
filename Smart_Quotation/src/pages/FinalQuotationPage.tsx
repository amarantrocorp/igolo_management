import React, { useMemo } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { ROOMS } from '../data/rooms';
import { useQuotation } from '../context/QuotationContext';
import { formatINR } from '../utils/money';
import { TIER_LABEL } from '../data/tiers';

export default function FinalQuotationPage() {
  const navigate = useNavigate();
  const {
    rooms,
    meta,
    totalEstimate,
    roomTotal,
    updateClient,
    updateProperty,
    setDiscountPct,
    setGstEnabled,
    setTerms,
    setMilestones,
    resetAll,
  } = useQuotation();

  const populatedRooms = ROOMS.filter(
    (r) => (rooms[r.slug]?.lineItems.length ?? 0) > 0,
  );
  const emptyRooms = ROOMS.filter(
    (r) => (rooms[r.slug]?.lineItems.length ?? 0) === 0,
  );

  const subtotal = totalEstimate;
  const discountAmount = Math.round((subtotal * meta.discountPct) / 100);
  const afterDiscount = Math.max(0, subtotal - discountAmount);
  const gstAmount = meta.gstEnabled ? Math.round((afterDiscount * meta.gstPct) / 100) : 0;
  const grandTotal = afterDiscount + gstAmount;

  const milestonePctTotal = useMemo(
    () => meta.milestones.reduce((s, m) => s + m.pct, 0),
    [meta.milestones],
  );

  const updateMilestonePct = (id: string, pct: number) => {
    const next = meta.milestones.map((m) =>
      m.id === id ? { ...m, pct: Math.max(0, Math.min(100, pct)) } : m,
    );
    setMilestones(next);
  };

  return (
    <div className="sq-quotation">
      <header className="sq-quotation__hero sq-glass">
        <div>
          <p className="sq-eyebrow">Final quotation</p>
          <h2 className="sq-quotation__title">Igolo Smart Quotation</h2>
          <p className="sq-quotation__sub">
            Live snapshot of the current scope. Edit client info, add a discount, toggle GST,
            then share with the client.
          </p>
        </div>
        <div className="sq-quotation__totals" aria-live="polite">
          <span className="sq-quotation__totals-label">Grand total</span>
          <span className="sq-quotation__totals-value sq-price" key={grandTotal}>
            {formatINR(grandTotal)}
          </span>
          <span className="sq-quotation__totals-meta">
            Subtotal {formatINR(subtotal)} · {populatedRooms.length} rooms
          </span>
        </div>
      </header>

      <div className="sq-quotation__grid">
        <section className="sq-quotation__panel sq-glass">
          <h3 className="sq-quotation__panel-title">Client details</h3>
          <div className="sq-form-grid sq-form-grid--two">
            <Field
              label="Client name"
              value={meta.client.name}
              onChange={(v) => updateClient({ name: v })}
              placeholder="Full name"
            />
            <Field
              label="Phone"
              value={meta.client.phone}
              onChange={(v) => updateClient({ phone: v })}
              placeholder="+91 9XXXXXXXXX"
            />
            <Field
              label="Email"
              value={meta.client.email}
              onChange={(v) => updateClient({ email: v })}
              placeholder="client@email.com"
            />
          </div>
        </section>

        <section className="sq-quotation__panel sq-glass">
          <h3 className="sq-quotation__panel-title">Property details</h3>
          <div className="sq-form-grid sq-form-grid--two">
            <Field
              label="Address"
              value={meta.property.address}
              onChange={(v) => updateProperty({ address: v })}
              placeholder="Tower, flat number, area, city"
            />
            <Field
              label="BHK"
              value={meta.property.bhk}
              onChange={(v) => updateProperty({ bhk: v })}
              placeholder="3BHK"
            />
            <Field
              label="Carpet area"
              value={meta.property.size}
              onChange={(v) => updateProperty({ size: v })}
              placeholder="e.g. 1450 sq.ft"
            />
          </div>
        </section>
      </div>

      <section className="sq-quotation__rooms">
        {populatedRooms.length === 0 ? (
          <div className="sq-empty sq-glass">
            <p>No items saved yet. Add line items from any room.</p>
            <Link to="/" className="sq-link">Open rooms</Link>
          </div>
        ) : (
          populatedRooms.map((room) => {
            const bucket = rooms[room.slug];
            const total = roomTotal(room.slug);
            return (
              <article key={room.slug} className="sq-quotation-room sq-glass">
                <header className="sq-quotation-room__head">
                  <div>
                    <h3 className="sq-quotation-room__title">{room.name}</h3>
                    <p className="sq-quotation-room__sub">
                      {bucket.lineItems.length} item
                      {bucket.lineItems.length === 1 ? '' : 's'}
                      {bucket.completed ? ' · finalised' : ''}
                    </p>
                  </div>
                  <div className="sq-quotation-room__total sq-price">{formatINR(total)}</div>
                  <button
                    type="button"
                    className="sq-btn sq-btn--ghost"
                    onClick={() => navigate(`/room/${room.slug}`)}
                  >
                    Edit room
                  </button>
                </header>
                <ul className="sq-quotation-room__list">
                  {bucket.lineItems.map((li) => (
                    <li key={li.id} className="sq-quotation-line">
                      <div className="sq-quotation-line__head">
                        <strong>{li.itemLabel}</strong>
                        <span className="sq-quotation-line__type">
                          {li.itemTypeLabel} · {li.packageName} ·{' '}
                          <span className={`sq-tier-pill sq-tier-pill--${li.baseTier}`}>
                            {TIER_LABEL[li.baseTier]}
                          </span>
                        </span>
                      </div>
                      <div className="sq-quotation-line__body">
                        <span>{describeDim(li)}</span>
                        <span>
                          Material: {li.materialId} · Finish: {li.finishId} · Hardware:{' '}
                          {li.hardwareId}
                        </span>
                        {li.addOns.length > 0 && (
                          <span>
                            Add-ons: {li.addOns.map((a) => `${a.id} × ${a.units}`).join(', ')}
                          </span>
                        )}
                        {li.notes && <span>Notes: {li.notes}</span>}
                      </div>
                      <div className="sq-quotation-line__price sq-price">
                        {formatINR(li.finalPrice)}
                      </div>
                    </li>
                  ))}
                </ul>
              </article>
            );
          })
        )}
      </section>

      {emptyRooms.length > 0 && (
        <section className="sq-quotation__pending sq-glass">
          <h3>Rooms with no items yet</h3>
          <ul>
            {emptyRooms.map((r) => (
              <li key={r.slug}>
                <Link to={`/room/${r.slug}`} className="sq-link">
                  {r.name}
                </Link>
                <span>{r.tagline}</span>
              </li>
            ))}
          </ul>
        </section>
      )}

      <section className="sq-quotation__money sq-glass">
        <h3 className="sq-quotation__panel-title">Totals, discount and GST</h3>
        <div className="sq-money-grid">
          <div className="sq-money-row">
            <span>Subtotal</span>
            <span className="sq-price">{formatINR(subtotal)}</span>
          </div>
          <div className="sq-money-row">
            <span>
              Discount
              <label className="sq-inline-input">
                <input
                  type="number"
                  min={0}
                  max={100}
                  step={0.5}
                  value={meta.discountPct}
                  onChange={(e) => setDiscountPct(Number(e.target.value) || 0)}
                />
                %
              </label>
            </span>
            <span className="sq-price">- {formatINR(discountAmount)}</span>
          </div>
          <div className="sq-money-row">
            <span>After discount</span>
            <span className="sq-price">{formatINR(afterDiscount)}</span>
          </div>
          <div className="sq-money-row">
            <span>
              <label className="sq-check">
                <input
                  type="checkbox"
                  checked={meta.gstEnabled}
                  onChange={(e) => setGstEnabled(e.target.checked)}
                />
                <span>GST @ {meta.gstPct}%</span>
              </label>
            </span>
            <span className="sq-price">
              {meta.gstEnabled ? `+ ${formatINR(gstAmount)}` : '—'}
            </span>
          </div>
          <div className="sq-money-row sq-money-row--total">
            <span>Grand total</span>
            <span className="sq-price">{formatINR(grandTotal)}</span>
          </div>
        </div>
      </section>

      <section className="sq-quotation__milestones sq-glass">
        <h3 className="sq-quotation__panel-title">Payment milestones</h3>
        <p className="sq-quotation__panel-sub">
          Percentages should add to 100%. Currently: {milestonePctTotal}%.
        </p>
        <ul className="sq-milestones">
          {meta.milestones.map((m) => (
            <li key={m.id} className="sq-milestone">
              <span className="sq-milestone__label">{m.label}</span>
              <span className="sq-milestone__pct">
                <input
                  type="number"
                  min={0}
                  max={100}
                  step={1}
                  value={m.pct}
                  onChange={(e) => updateMilestonePct(m.id, Number(e.target.value) || 0)}
                />
                %
              </span>
              <span className="sq-milestone__amount sq-price">
                {formatINR(Math.round((grandTotal * m.pct) / 100))}
              </span>
            </li>
          ))}
        </ul>
      </section>

      <section className="sq-quotation__terms sq-glass">
        <h3 className="sq-quotation__panel-title">Terms and conditions</h3>
        <textarea
          className="sq-textarea"
          rows={6}
          value={meta.terms}
          onChange={(e) => setTerms(e.target.value)}
        />
      </section>

      <section className="sq-quotation__danger sq-glass">
        <h3 className="sq-quotation__panel-title">Reset</h3>
        <p className="sq-quotation__panel-sub">
          Clear the entire quotation including all rooms and saved client info.
        </p>
        <button
          type="button"
          className="sq-btn sq-btn--danger-ghost"
          onClick={() => {
            if (window.confirm('Clear all data for this quotation?')) {
              resetAll();
              navigate('/');
            }
          }}
        >
          Reset entire quotation
        </button>
      </section>
    </div>
  );
}

function Field({
  label,
  value,
  onChange,
  placeholder,
}: {
  label: string;
  value: string;
  onChange: (v: string) => void;
  placeholder?: string;
}) {
  return (
    <label className="sq-text-field">
      <span className="sq-text-field__label">{label}</span>
      <input
        type="text"
        value={value}
        onChange={(e) => onChange(e.target.value)}
        placeholder={placeholder}
      />
    </label>
  );
}

function describeDim(li: { dimensions: { calcMode: string } } & Record<string, unknown>): string {
  const d = li.dimensions as
    | { calcMode: 'sqft'; width: number; height: number }
    | { calcMode: 'runft'; length: number }
    | { calcMode: 'fixed'; quantity: number };
  if (d.calcMode === 'sqft') return `Size ${d.width} × ${d.height} ft (${(d.width * d.height).toFixed(1)} sq.ft)`;
  if (d.calcMode === 'runft') return `Length ${d.length} running ft`;
  return `Quantity ${d.quantity}`;
}
