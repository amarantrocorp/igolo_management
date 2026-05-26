import React, { useEffect, useMemo, useState } from 'react';
import { Link, useNavigate, useParams, useSearchParams } from 'react-router-dom';
import type { RoomSlug } from '../data/rooms';
import { getRoomBySlug } from '../data/rooms';
import { findItem, findItemType } from '../data/catalog';
import type { ItemTypeDefinition } from '../data/catalog';
import { TIER_LABEL, TIER_ORDER } from '../data/tiers';
import type { Tier } from '../data/tiers';
import {
  FINISH_OPTIONS,
  HARDWARE_OPTIONS,
  MATERIAL_OPTIONS,
  getFinish,
  getHardware,
  getMaterial,
  TIER_DEFAULT_FINISH,
  TIER_DEFAULT_HARDWARE,
  TIER_DEFAULT_MATERIAL,
} from '../data/options';
import type { FinishId, HardwareId, MaterialId } from '../data/options';
import { ADD_ONS, getAddOn, getAddOnUnitPrice } from '../data/addOns';
import {
  computePrice,
  defaultBasePrice,
  surfaceSqftOf,
  tierAlert,
} from '../utils/pricing';
import type {
  AddOnSelection,
  LineItem,
  LineItemDimensions,
} from '../domain/lineItem';
import { formatINR } from '../utils/money';
import { useQuotation } from '../context/QuotationContext';
import ComponentIcon from '../components/configurator/ComponentIcon';
import { availableAddOnsForTier } from '../utils/includedAddOns';

function buildDefaultDimensions(type: ItemTypeDefinition): LineItemDimensions {
  switch (type.calcMode) {
    case 'sqft':
      return {
        calcMode: 'sqft',
        width: type.defaults.width ?? 8,
        height: type.defaults.height ?? 7,
      };
    case 'runft':
      return { calcMode: 'runft', length: type.defaults.length ?? 6 };
    case 'fixed':
      return { calcMode: 'fixed', quantity: type.defaults.quantity ?? 1 };
  }
}

function genId(): string {
  if (typeof crypto !== 'undefined' && 'randomUUID' in crypto) {
    return (crypto as Crypto).randomUUID();
  }
  return `li_${Date.now()}_${Math.random().toString(36).slice(2, 8)}`;
}

function formatSignedINR(n: number): string {
  if (n === 0) return 'Included';
  const sign = n > 0 ? '+' : '-';
  return `${sign}${formatINR(Math.abs(n))}`;
}

export default function ConfiguratorPage() {
  const { slug, itemId, typeId } = useParams<{
    slug: string;
    itemId: string;
    typeId: string;
  }>();
  const [params] = useSearchParams();
  const editLineId = params.get('edit');
  const navigate = useNavigate();
  const { saveLineItem, getLineItem } = useQuotation();

  const room = slug ? getRoomBySlug(slug) : undefined;
  const item = room && itemId ? findItem(room.slug as RoomSlug, itemId) : undefined;
  const type = room && itemId && typeId
    ? findItemType(room.slug as RoomSlug, itemId, typeId)
    : undefined;

  const existing = useMemo(() => {
    if (!editLineId || !room) return undefined;
    return getLineItem(room.slug as RoomSlug, editLineId);
  }, [editLineId, room, getLineItem]);

  const [tier, setTier] = useState<Tier>(existing?.baseTier ?? 'essential');
  const [dim, setDim] = useState<LineItemDimensions>(() =>
    existing?.dimensions ?? (type ? buildDefaultDimensions(type) : { calcMode: 'fixed', quantity: 1 }),
  );
  const [materialId, setMaterialId] = useState<MaterialId>(
    existing?.materialId ?? TIER_DEFAULT_MATERIAL.essential,
  );
  const [finishId, setFinishId] = useState<FinishId>(
    existing?.finishId ?? TIER_DEFAULT_FINISH.essential,
  );
  const [hardwareId, setHardwareId] = useState<HardwareId>(
    existing?.hardwareId ?? TIER_DEFAULT_HARDWARE.essential,
  );
  const [addOns, setAddOns] = useState<AddOnSelection[]>(existing?.addOns ?? []);
  const [notes, setNotes] = useState<string>(existing?.notes ?? '');
  const [justSaved, setJustSaved] = useState(false);

  useEffect(() => {
    if (!type || existing) return;
    setDim(buildDefaultDimensions(type));
  }, [type, existing]);

  if (!room || !item || !type) {
    return (
      <div className="sq-empty sq-glass">
        <p>This configuration is no longer available.</p>
        <Link to="/" className="sq-link">Back to rooms</Link>
      </div>
    );
  }

  const handleTierChange = (next: Tier) => {
    setTier(next);
    setMaterialId(TIER_DEFAULT_MATERIAL[next]);
    setFinishId(TIER_DEFAULT_FINISH[next]);
    setHardwareId(TIER_DEFAULT_HARDWARE[next]);
  };

  const availableAddOns = availableAddOnsForTier(ADD_ONS, type, tier);
  const availableAddOnIds = new Set(availableAddOns.map((a) => a.id));
  const chargeableAddOns = addOns.filter((addOn) => availableAddOnIds.has(addOn.id));

  const breakdown = computePrice({
    type,
    tier,
    dim,
    materialId,
    finishId,
    hardwareId,
    addOns: chargeableAddOns,
  });

  const defaultPriceForTier = defaultBasePrice(type, tier);
  const includedMaterial = getMaterial(TIER_DEFAULT_MATERIAL[tier]);
  const includedFinish = getFinish(TIER_DEFAULT_FINISH[tier]);
  const includedHardware = getHardware(TIER_DEFAULT_HARDWARE[tier]);
  const isCustom =
    breakdown.materialImpact !== 0 ||
    breakdown.finishImpact !== 0 ||
    breakdown.hardwareImpact !== 0 ||
    breakdown.addOnsTotal !== 0 ||
    (type.calcMode === 'sqft' &&
      (dim.calcMode === 'sqft' &&
        (dim.width !== type.defaults.width || dim.height !== type.defaults.height))) ||
    (type.calcMode === 'runft' &&
      dim.calcMode === 'runft' &&
      dim.length !== type.defaults.length) ||
    (type.calcMode === 'fixed' && dim.calcMode === 'fixed' && dim.quantity !== 1);

  const packageName = isCustom ? `Custom ${TIER_LABEL[tier]}` : TIER_LABEL[tier];
  const alert = tierAlert({
    type,
    currentTier: tier,
    customFinalPrice: breakdown.finalPrice,
    dim,
  });

  const setAddOnUnits = (id: string, units: number) => {
    setAddOns((prev) => {
      const def = getAddOn(id);
      if (!def) return prev;
      const idx = prev.findIndex((a) => a.id === id);
      if (units <= 0) {
        if (idx === -1) return prev;
        const next = [...prev];
        next.splice(idx, 1);
        return next;
      }
      if (idx === -1) return [...prev, { id, units }];
      const next = [...prev];
      next[idx] = { id, units };
      return next;
    });
  };

  const toggleAddOn = (id: string, on: boolean) => {
    const def = getAddOn(id);
    if (!def) return;
    setAddOnUnits(id, on ? def.defaultUnits : 0);
  };

  const handleSave = () => {
    const li: LineItem = {
      id: existing?.id ?? genId(),
      roomSlug: room.slug as RoomSlug,
      itemId: item.id,
      itemTypeId: type.id,
      itemLabel: item.label,
      itemTypeLabel: type.label,
      baseTier: tier,
      packageName,
      dimensions: dim,
      materialId,
      finishId,
      hardwareId,
      addOns: chargeableAddOns,
      notes,
      basePrice: breakdown.basePrice,
      materialImpact: breakdown.materialImpact,
      finishImpact: breakdown.finishImpact,
      hardwareImpact: breakdown.hardwareImpact,
      addOnsTotal: breakdown.addOnsTotal,
      finalPrice: breakdown.finalPrice,
      surfaceSqft: breakdown.surfaceSqft,
      savedAt: Date.now(),
    };
    saveLineItem(li);
    setJustSaved(true);
    window.setTimeout(() => navigate(`/room/${room.slug}`), 350);
  };

  const surface = surfaceSqftOf(type, dim);
  const dimSlot = type.editable.find(
    (s) => s.kind === 'dim' || s.kind === 'length' || s.kind === 'quantity',
  );

  return (
    <div className="sq-configurator">
      <header className="sq-configurator__head sq-glass">
        <span className="sq-configurator__icon" aria-hidden>
          <ComponentIcon iconKey={item.iconKey} size={28} />
        </span>
        <div className="sq-configurator__head-body">
          <p className="sq-eyebrow">
            {room.name} · {item.label}
          </p>
          <h2 className="sq-configurator__title">{type.label}</h2>
          <p className="sq-configurator__sub">{type.description}</p>
        </div>
        <Link
          to={`/room/${room.slug}/items/${item.id}`}
          className="sq-link sq-configurator__back"
        >
          ← Change variant
        </Link>
      </header>

      <section className="sq-tier-row" aria-label="Pick a tier">
        {TIER_ORDER.map((t) => {
          const isActive = t === tier;
          const price = defaultBasePrice(type, t);
          return (
            <button
              key={t}
              type="button"
              className={`sq-tier-card sq-tier-card--${t}` + (isActive ? ' sq-tier-card--active' : '')}
              onClick={() => handleTierChange(t)}
            >
              <span className="sq-tier-card__label">{TIER_LABEL[t]}</span>
              <span className="sq-tier-card__config">{type.tierPricing[t].defaultConfig}</span>
              <span className="sq-tier-card__price sq-price">{formatINR(price)}</span>
            </button>
          );
        })}
      </section>

      <div className="sq-configurator__columns">
        <section className="sq-config-form sq-glass">
          <header className="sq-config-form__head">
            <h3 className="sq-config-form__title">Edit options</h3>
            <p className="sq-config-form__hint">
              Every change reprices instantly. Click save when the client is happy.
            </p>
          </header>

          {/* Size */}
          <div className="sq-form-block">
            <div className="sq-form-block__title">Size</div>
            {dimSlot && dim.calcMode === 'sqft' && dimSlot.kind === 'dim' && (
              <div className="sq-form-grid">
                <NumberField
                  label="Width (ft)"
                  value={dim.width}
                  min={3}
                  max={24}
                  step={0.5}
                  onChange={(v) => setDim({ calcMode: 'sqft', width: v, height: dim.height })}
                />
                <NumberField
                  label="Height (ft)"
                  value={dim.height}
                  min={6}
                  max={10}
                  step={0.5}
                  onChange={(v) => setDim({ calcMode: 'sqft', width: dim.width, height: v })}
                />
                <div className="sq-form-derived">
                  <span className="sq-form-derived__label">Area</span>
                  <span className="sq-form-derived__value">
                    {(dim.width * dim.height).toFixed(1)} sq.ft
                  </span>
                </div>
              </div>
            )}
            {dim.calcMode === 'runft' && (
              <div className="sq-form-grid">
                <NumberField
                  label="Length (ft)"
                  value={dim.length}
                  min={4}
                  max={30}
                  step={0.5}
                  onChange={(v) => setDim({ calcMode: 'runft', length: v })}
                />
                <div className="sq-form-derived">
                  <span className="sq-form-derived__label">Approx surface</span>
                  <span className="sq-form-derived__value">{surface.toFixed(1)} sq.ft</span>
                </div>
              </div>
            )}
            {dim.calcMode === 'fixed' && (
              <div className="sq-form-grid">
                <NumberField
                  label="Quantity"
                  value={dim.quantity}
                  min={1}
                  max={10}
                  step={1}
                  onChange={(v) => setDim({ calcMode: 'fixed', quantity: Math.max(1, Math.round(v)) })}
                />
                {type.fixedSurfaceSqft ? (
                  <div className="sq-form-derived">
                    <span className="sq-form-derived__label">Reference surface</span>
                    <span className="sq-form-derived__value">{surface.toFixed(0)} sq.ft</span>
                  </div>
                ) : null}
              </div>
            )}
          </div>

          {/* Material / Finish / Hardware */}
          {!type.hideBuildOptions && (
            <>
              <div className="sq-form-block">
                <div className="sq-form-block__title">Material</div>
                <div className="sq-swatch-grid">
                  {MATERIAL_OPTIONS.map((opt) => {
                    const delta = opt.sqftDelta - includedMaterial.sqftDelta;
                    return (
                      <button
                        key={opt.id}
                        type="button"
                        className={
                          'sq-swatch' + (materialId === opt.id ? ' sq-swatch--active' : '')
                        }
                        onClick={() => setMaterialId(opt.id)}
                      >
                        <span className={`sq-swatch__chip sq-swatch__chip--${opt.swatch}`} aria-hidden />
                        <span className="sq-swatch__body">
                          <span className="sq-swatch__label">{opt.label}</span>
                          <span className="sq-swatch__hint">{opt.hint}</span>
                          <span className="sq-swatch__delta">
                            {formatSignedINR(delta)} / sq.ft
                          </span>
                        </span>
                      </button>
                    );
                  })}
                </div>
              </div>

              <div className="sq-form-block">
                <div className="sq-form-block__title">Finish</div>
                <div className="sq-swatch-grid">
                  {FINISH_OPTIONS.map((opt) => {
                    const delta = opt.sqftDelta - includedFinish.sqftDelta;
                    return (
                      <button
                        key={opt.id}
                        type="button"
                        className={'sq-swatch' + (finishId === opt.id ? ' sq-swatch--active' : '')}
                        onClick={() => setFinishId(opt.id)}
                      >
                        <span className={`sq-swatch__chip sq-swatch__chip--${opt.swatch}`} aria-hidden />
                        <span className="sq-swatch__body">
                          <span className="sq-swatch__label">{opt.label}</span>
                          <span className="sq-swatch__hint">{opt.hint}</span>
                          <span className="sq-swatch__delta">
                            {formatSignedINR(delta)} / sq.ft
                          </span>
                        </span>
                      </button>
                    );
                  })}
                </div>
              </div>

              <div className="sq-form-block">
                <div className="sq-form-block__title">Hardware</div>
                <div className="sq-swatch-grid">
                  {HARDWARE_OPTIONS.map((opt) => {
                    const delta = opt.pieceDelta - includedHardware.pieceDelta;
                    return (
                      <button
                        key={opt.id}
                        type="button"
                        className={'sq-swatch' + (hardwareId === opt.id ? ' sq-swatch--active' : '')}
                        onClick={() => setHardwareId(opt.id)}
                      >
                        <span className="sq-swatch__chip sq-swatch__chip--hardware" aria-hidden />
                        <span className="sq-swatch__body">
                          <span className="sq-swatch__label">{opt.label}</span>
                          <span className="sq-swatch__hint">{opt.hint}</span>
                          <span className="sq-swatch__delta">
                            {formatSignedINR(delta)} / item
                          </span>
                        </span>
                      </button>
                    );
                  })}
                </div>
              </div>
            </>
          )}

          {/* Add-ons */}
          <div className="sq-form-block">
            <div className="sq-form-block__title">Add-ons</div>
            <ul className="sq-addons">
              {availableAddOns.map((a) => {
                const sel = addOns.find((s) => s.id === a.id);
                const on = Boolean(sel);
                const unitPrice = getAddOnUnitPrice(a, tier);
                return (
                  <li key={a.id} className={'sq-addon' + (on ? ' sq-addon--on' : '')}>
                    <label className="sq-addon__toggle">
                      <input
                        type="checkbox"
                        checked={on}
                        onChange={(e) => toggleAddOn(a.id, e.target.checked)}
                      />
                      <span className="sq-addon__name">{a.label}</span>
                      <span className="sq-addon__hint">
                        Optional extra · {formatINR(unitPrice)}
                        {a.kind === 'piece' ? ' each' : a.kind === 'sqft' ? ' / sq.ft' : ' / running ft'}
                      </span>
                    </label>
                    {on && (
                      <div className="sq-addon__qty">
                        <label>
                          <span>
                            {a.kind === 'piece' && 'Quantity'}
                            {a.kind === 'sqft' && 'Area (sq.ft)'}
                            {a.kind === 'runft' && 'Length (ft)'}
                          </span>
                          <input
                            type="number"
                            min={a.minUnits}
                            step={a.step}
                            value={sel?.units ?? a.defaultUnits}
                            onChange={(e) =>
                              setAddOnUnits(a.id, Number(e.target.value) || 0)
                            }
                          />
                        </label>
                        <span className="sq-addon__line sq-price">
                          {formatINR((sel?.units ?? 0) * unitPrice)}
                        </span>
                      </div>
                    )}
                  </li>
                );
              })}
            </ul>
          </div>

          <div className="sq-form-block">
            <div className="sq-form-block__title">Notes</div>
            <textarea
              className="sq-textarea"
              placeholder="Internal layout, theme, specific brands, etc."
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
              rows={3}
            />
          </div>
        </section>

        <aside className="sq-price-card sq-glass" aria-live="polite">
          <header className="sq-price-card__head">
            <p className="sq-eyebrow">Live price</p>
            <h3 className="sq-price-card__title">{packageName}</h3>
            <p className="sq-price-card__sub">
              Base tier{' '}
              <strong className={`sq-tier-pill sq-tier-pill--${tier}`}>
                {TIER_LABEL[tier]}
              </strong>{' '}
              · package base {formatINR(defaultPriceForTier)} includes default material,
              finish and hardware.
            </p>
          </header>

          <dl className="sq-price-breakdown">
            <Row label="Base" value={breakdown.basePrice} />
            <Row label="Material upgrade" value={breakdown.materialImpact} />
            <Row label="Finish upgrade" value={breakdown.finishImpact} />
            <Row label="Hardware upgrade" value={breakdown.hardwareImpact} />
            <Row label="Add-ons" value={breakdown.addOnsTotal} />
          </dl>
          <div className="sq-price-card__total">
            <span>Final price</span>
            <span className="sq-price-card__total-value sq-price" key={breakdown.finalPrice}>
              {formatINR(breakdown.finalPrice)}
            </span>
          </div>

          {alert && (
            <div
              className={`sq-tier-alert sq-tier-alert--${alert.level}`}
              role="status"
              aria-live="polite"
            >
              <div className="sq-tier-alert__head">
                <strong>
                  {alert.level === 'crossed'
                    ? 'You have crossed the next tier'
                    : 'Close to the next tier'}
                </strong>
                <span>
                  {TIER_LABEL[alert.nextTier]} default ≈ {formatINR(alert.nextTierBasePrice)}
                </span>
              </div>
              <p className="sq-tier-alert__msg">
                {alert.level === 'crossed'
                  ? 'You can keep this custom package or switch to the next tier for better value.'
                  : 'This custom configuration is close to the next tier. Do you want to compare?'}
              </p>
              <div className="sq-tier-alert__actions">
                <button
                  type="button"
                  className="sq-btn sq-btn--ghost"
                  onClick={() => {/* keep */}}
                >
                  Keep custom
                </button>
                <button
                  type="button"
                  className="sq-btn sq-btn--primary"
                  onClick={() => handleTierChange(alert.nextTier)}
                >
                  Switch to {TIER_LABEL[alert.nextTier]}
                </button>
              </div>
            </div>
          )}

          <div className="sq-price-card__actions">
            <button
              type="button"
              className="sq-btn sq-btn--primary sq-btn--lg"
              onClick={handleSave}
            >
              {justSaved ? 'Saved' : existing ? 'Update item' : 'Save item'}
            </button>
            <Link to={`/room/${room.slug}`} className="sq-btn sq-btn--ghost sq-btn--lg">
              Cancel
            </Link>
          </div>
        </aside>
      </div>
    </div>
  );
}

function Row({ label, value }: { label: string; value: number }) {
  if (value === 0) return null;
  return (
    <div className="sq-price-breakdown__row">
      <dt>{label}</dt>
      <dd className="sq-price">{formatINR(value)}</dd>
    </div>
  );
}

function NumberField({
  label,
  value,
  min,
  max,
  step,
  onChange,
}: {
  label: string;
  value: number;
  min: number;
  max: number;
  step: number;
  onChange: (v: number) => void;
}) {
  return (
    <label className="sq-number-field">
      <span className="sq-number-field__label">{label}</span>
      <input
        type="number"
        value={value}
        min={min}
        max={max}
        step={step}
        onChange={(e) => onChange(Number(e.target.value) || 0)}
      />
    </label>
  );
}
