"use client"

import { useMemo, useState } from "react"
import { useRouter } from "next/navigation"
import { useMutation } from "@tanstack/react-query"
import {
  Download, Send, ArrowRightCircle, Loader2,
  CheckCircle2, Printer,
} from "lucide-react"
import { useQuoteWizardStore } from "@/store/quote-wizard-store"
import { buildQuotePayload } from "@/lib/quote-wizard-calc"
import { PACKAGES } from "@/lib/quote-wizard-constants"
import api from "@/lib/api"
import { Button } from "@/components/ui/button"
import { useToast } from "@/components/ui/use-toast"
import type { RoomBuilderSelection } from "@/types/quote-wizard"

// ─── Formatting ───────────────────────────────────────────────────────────────

const fmt = (n: number) =>
  new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR", maximumFractionDigits: 0 }).format(n)

const fmtDate = () =>
  new Intl.DateTimeFormat("en-IN", { day: "2-digit", month: "long", year: "numeric" }).format(new Date())

const tierColor = (tier: string) => {
  if (tier === "essential") return "#475569"
  if (tier === "standard")  return "#2563eb"
  if (tier === "premium")   return "#d97706"
  return "#7c3aed"
}

const tierBg = (tier: string) => {
  if (tier === "essential") return "bg-slate-600"
  if (tier === "standard")  return "bg-blue-600"
  if (tier === "premium")   return "bg-amber-500"
  return "bg-violet-600"
}

// ─── PDF export — generates a standalone HTML document ────────────────────────

function generatePDF(data: {
  quoteNumber: string
  clientName: string
  clientPhone: string
  clientEmail: string
  projectName: string
  propertyType: string
  flatSizeSqft: string
  city: string
  packageLabel: string
  rooms: { label: string; dims: string; items: RoomBuilderSelection[]; total: number }[]
  grandTotal: number
  gst: number
  finalTotal: number
  validUntil: string
}) {
  const roomsHTML = data.rooms.map(r => {
    const itemsHTML = r.items.length === 0
      ? `<tr><td colspan="3" style="padding:10px 16px;font-size:11px;color:#94a3b8;font-style:italic;">No items configured for this room.</td></tr>`
      : r.items.map(item => `
        <tr>
          <td style="padding:8px 16px;border-bottom:1px solid #f1f5f9;">
            <div style="font-size:12px;color:#334155;font-weight:600;">${item.itemName}</div>
            <div style="font-size:10px;color:#94a3b8;margin-top:2px;font-family:Arial,sans-serif;">${item.variantName}${item.width ? ` · ${item.width}W × ${item.height}H ft` : ""}</div>
          </td>
          <td style="padding:8px 16px;border-bottom:1px solid #f1f5f9;vertical-align:middle;">
            <span style="background:${tierColor(item.tier)};color:white;font-size:9px;font-weight:700;padding:2px 7px;border-radius:3px;font-family:Arial,sans-serif;text-transform:uppercase;letter-spacing:0.5px;">${item.tier}</span>
          </td>
          <td style="padding:8px 16px;border-bottom:1px solid #f1f5f9;text-align:right;font-weight:700;font-size:12px;color:#1e293b;font-family:Arial,sans-serif;">${fmt(item.price)}</td>
        </tr>`).join("")
    return `
      <div style="margin-bottom:20px;">
        <div style="background:#f8fafc;padding:9px 16px;display:flex;justify-content:space-between;align-items:center;border-left:3px solid #d4af37;margin-bottom:0;">
          <span style="font-size:13px;font-weight:700;color:#1e293b;font-family:Arial,sans-serif;letter-spacing:0.3px;">${r.label}</span>
          ${r.dims ? `<span style="font-size:10px;color:#94a3b8;font-family:Arial,sans-serif;">${r.dims}</span>` : ""}
        </div>
        <table style="width:100%;border-collapse:collapse;">
          <tbody>${itemsHTML}</tbody>
          ${r.total > 0 ? `
          <tfoot>
            <tr style="background:#f8fafc;">
              <td colspan="2" style="padding:7px 16px;font-size:11px;color:#64748b;font-family:Arial,sans-serif;font-weight:600;">Room Total</td>
              <td style="padding:7px 16px;text-align:right;font-weight:800;font-size:13px;color:#1e293b;font-family:Arial,sans-serif;">${fmt(r.total)}</td>
            </tr>
          </tfoot>` : ""}
        </table>
      </div>`
  }).join("")

  const milestones = [
    { pct: 30, label: "Upon Agreement / Signing" },
    { pct: 40, label: "Commencement of Carpentry Work" },
    { pct: 30, label: "Final Completion & Handover" },
  ]

  return `<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8"/>
  <title>Quotation ${data.quoteNumber} — Igolo Interior</title>
  <style>
    @page { size: A4; margin: 12mm 15mm; }
    * { margin: 0; padding: 0; box-sizing: border-box; }
    body { font-family: Georgia, 'Times New Roman', serif; color: #1a1a2e; background: white; font-size: 13px; }
    a { color: inherit; text-decoration: none; }
  </style>
</head>
<body>

<!-- HEADER -->
<div style="background:#0f172a;padding:22px 32px;display:flex;justify-content:space-between;align-items:center;">
  <div>
    <div style="font-size:26px;letter-spacing:5px;color:#d4af37;font-weight:900;font-family:Arial,sans-serif;">IGOLO</div>
    <div style="font-size:9px;letter-spacing:3px;color:#94a3b8;margin-top:3px;font-family:Arial,sans-serif;text-transform:uppercase;">Interior Design Studio</div>
  </div>
  <div style="text-align:right;">
    <div style="font-size:9px;letter-spacing:3px;color:#64748b;font-family:Arial,sans-serif;text-transform:uppercase;">Design Quotation</div>
    <div style="font-size:15px;color:#d4af37;font-weight:700;font-family:'Courier New',monospace;margin-top:5px;">${data.quoteNumber}</div>
    <div style="font-size:10px;color:#64748b;font-family:Arial,sans-serif;margin-top:3px;">${fmtDate()}</div>
  </div>
</div>

<!-- GOLD STRIP -->
<div style="height:3px;background:linear-gradient(to right,#b8860b,#d4af37,#f0c040,#d4af37,#b8860b);"></div>

<!-- BODY -->
<div style="padding:24px 32px;">

  <!-- CLIENT + PROJECT -->
  <div style="display:grid;grid-template-columns:1fr 1fr;gap:28px;margin-bottom:24px;">
    <div>
      <div style="font-size:8px;letter-spacing:2.5px;text-transform:uppercase;color:#94a3b8;font-family:Arial,sans-serif;margin-bottom:10px;border-bottom:1px solid #e2e8f0;padding-bottom:5px;">Prepared For</div>
      <div style="font-size:17px;font-weight:700;color:#0f172a;margin-bottom:8px;">${data.clientName || "—"}</div>
      ${data.clientPhone ? `<div style="font-size:11px;color:#475569;font-family:Arial,sans-serif;margin-bottom:3px;">📞 ${data.clientPhone}</div>` : ""}
      ${data.clientEmail ? `<div style="font-size:11px;color:#475569;font-family:Arial,sans-serif;">✉ ${data.clientEmail}</div>` : ""}
    </div>
    <div>
      <div style="font-size:8px;letter-spacing:2.5px;text-transform:uppercase;color:#94a3b8;font-family:Arial,sans-serif;margin-bottom:10px;border-bottom:1px solid #e2e8f0;padding-bottom:5px;">Project Details</div>
      ${data.projectName ? `<div style="font-size:14px;font-weight:700;color:#0f172a;margin-bottom:8px;">${data.projectName}</div>` : ""}
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:6px;font-family:Arial,sans-serif;">
        ${data.propertyType ? `<div><span style="font-size:9px;color:#94a3b8;display:block;text-transform:uppercase;letter-spacing:1px;">Property</span><span style="font-size:12px;font-weight:600;color:#334155;">${data.propertyType}</span></div>` : ""}
        ${data.flatSizeSqft ? `<div><span style="font-size:9px;color:#94a3b8;display:block;text-transform:uppercase;letter-spacing:1px;">Area</span><span style="font-size:12px;font-weight:600;color:#334155;">${data.flatSizeSqft} sqft</span></div>` : ""}
        ${data.city ? `<div><span style="font-size:9px;color:#94a3b8;display:block;text-transform:uppercase;letter-spacing:1px;">City</span><span style="font-size:12px;font-weight:600;color:#334155;">${data.city}</span></div>` : ""}
        ${data.packageLabel ? `<div><span style="font-size:9px;color:#94a3b8;display:block;text-transform:uppercase;letter-spacing:1px;">Package</span><span style="font-size:12px;font-weight:600;color:#334155;">${data.packageLabel}</span></div>` : ""}
      </div>
    </div>
  </div>

  <!-- DIVIDER -->
  <div style="border-top:1px solid #e2e8f0;margin-bottom:20px;"></div>

  <!-- SCOPE OF WORK -->
  <div style="margin-bottom:24px;">
    <div style="font-size:8px;letter-spacing:2.5px;text-transform:uppercase;color:#94a3b8;font-family:Arial,sans-serif;margin-bottom:14px;border-bottom:1px solid #e2e8f0;padding-bottom:5px;">Scope of Work</div>
    ${roomsHTML}
  </div>

  <!-- DIVIDER -->
  <div style="border-top:1px solid #e2e8f0;margin-bottom:20px;"></div>

  <!-- PAYMENT + COST SIDE BY SIDE -->
  <div style="display:grid;grid-template-columns:1fr 1fr;gap:28px;margin-bottom:24px;">

    <!-- Payment Schedule -->
    <div>
      <div style="font-size:8px;letter-spacing:2.5px;text-transform:uppercase;color:#94a3b8;font-family:Arial,sans-serif;margin-bottom:12px;border-bottom:1px solid #e2e8f0;padding-bottom:5px;">Payment Schedule</div>
      ${milestones.map(m => `
        <div style="display:flex;justify-content:space-between;align-items:center;padding:9px 0;border-bottom:1px solid #f8fafc;">
          <div>
            <div style="font-size:14px;font-weight:800;color:#d4af37;font-family:Arial,sans-serif;">${m.pct}%</div>
            <div style="font-size:10px;color:#64748b;font-family:Arial,sans-serif;margin-top:1px;">${m.label}</div>
          </div>
          <div style="font-size:13px;font-weight:700;color:#1e293b;font-family:Arial,sans-serif;">${fmt(Math.round(data.finalTotal * m.pct / 100))}</div>
        </div>`).join("")}
    </div>

    <!-- Cost Summary -->
    <div style="background:#f8fafc;border-radius:8px;padding:18px;">
      <div style="font-size:8px;letter-spacing:2.5px;text-transform:uppercase;color:#94a3b8;font-family:Arial,sans-serif;margin-bottom:12px;border-bottom:1px solid #e2e8f0;padding-bottom:5px;">Cost Summary</div>
      <div style="display:flex;justify-content:space-between;padding:6px 0;border-bottom:1px solid #f1f5f9;">
        <span style="font-size:12px;color:#475569;">Works &amp; Interiors</span>
        <span style="font-size:12px;font-weight:600;color:#1e293b;font-family:Arial,sans-serif;">${fmt(data.grandTotal)}</span>
      </div>
      <div style="display:flex;justify-content:space-between;padding:6px 0;border-bottom:1px solid #f1f5f9;">
        <span style="font-size:12px;color:#475569;">GST @ 18%</span>
        <span style="font-size:12px;font-weight:600;color:#1e293b;font-family:Arial,sans-serif;">${fmt(data.gst)}</span>
      </div>
      <div style="display:flex;justify-content:space-between;padding:12px 0 4px;border-top:2px solid #1e293b;margin-top:6px;">
        <span style="font-size:14px;font-weight:700;color:#0f172a;">Total Amount</span>
        <span style="font-size:16px;font-weight:800;color:#d4af37;font-family:Arial,sans-serif;">${fmt(data.finalTotal)}</span>
      </div>
    </div>
  </div>

  <!-- TERMS -->
  <div style="margin-bottom:20px;">
    <div style="font-size:8px;letter-spacing:2.5px;text-transform:uppercase;color:#94a3b8;font-family:Arial,sans-serif;margin-bottom:10px;border-bottom:1px solid #e2e8f0;padding-bottom:5px;">Terms &amp; Conditions</div>
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:3px 24px;">
      ${[
        "Quotation valid for 30 days from date of issue.",
        "Prices include GST as mentioned in the cost summary.",
        "Any changes post-signing will be billed as Variation Orders.",
        "Timelines are subject to client-provided site access.",
        "Materials as specified; alternatives subject to mutual agreement.",
        "50% of material cost to be paid prior to procurement.",
      ].map(t => `<div style="font-size:10px;color:#64748b;font-family:Arial,sans-serif;padding:2px 0;line-height:1.5;">• ${t}</div>`).join("")}
    </div>
  </div>

</div>

<!-- FOOTER -->
<div style="background:#0f172a;padding:14px 32px;display:flex;justify-content:space-between;align-items:center;margin-top:8px;">
  <div>
    <div style="font-size:11px;color:#d4af37;font-weight:700;font-family:Arial,sans-serif;letter-spacing:1px;">IGOLO INTERIOR</div>
    <div style="font-size:9px;color:#475569;font-family:Arial,sans-serif;margin-top:2px;">Crafted with precision · Delivered with care</div>
  </div>
  <div style="text-align:right;">
    <div style="font-size:9px;color:#64748b;font-family:Arial,sans-serif;">Quotation valid until ${data.validUntil}</div>
    <div style="font-size:9px;color:#475569;font-family:Arial,sans-serif;margin-top:2px;">This is a computer-generated quotation</div>
  </div>
</div>

</body>
</html>`
}

// ─── Main Component ────────────────────────────────────────────────────────────

export function StepGenerate() {
  const router = useRouter()
  const { toast } = useToast()
  const state = useQuoteWizardStore()
  const { projectDetails, rooms, roomBuilderData, updateProjectDetails, resetWizard } = state

  const [savedQuoteId, setSavedQuoteId] = useState<string | null>(null)

  const pkg = PACKAGES.find((p) => p.key === projectDetails.packageType)

  const quoteNumber = useMemo(
    () => `QT-${Date.now().toString(36).toUpperCase()}`,
    // eslint-disable-next-line react-hooks/exhaustive-deps
    []
  )

  const validUntil = useMemo(() => {
    const d = new Date()
    d.setDate(d.getDate() + 30)
    return new Intl.DateTimeFormat("en-IN", { day: "2-digit", month: "long", year: "numeric" }).format(d)
  }, [])

  // Build per-room breakdowns
  const roomBreakdowns = useMemo(() => rooms.map(room => {
    const cfg = roomBuilderData[room.key]
    const items: RoomBuilderSelection[] = cfg?.builderSelections
      ? Object.values(cfg.builderSelections)
      : []
    const total = cfg?.builderTotal ?? 0
    const { length: L, breadth: B } = room.dimensions
    const dims = L && B ? `${L} × ${B} ft` : ""
    return { room, items, total, dims }
  }), [rooms, roomBuilderData])

  const grandTotal = roomBreakdowns.reduce((s, r) => s + r.total, 0)
  const gst = Math.round(grandTotal * 0.18)
  const finalTotal = grandTotal + gst

  // ── PDF export ──

  const handleExportPDF = () => {
    const html = generatePDF({
      quoteNumber,
      clientName: projectDetails.clientName,
      clientPhone: projectDetails.clientPhone,
      clientEmail: projectDetails.clientEmail,
      projectName: projectDetails.projectName,
      propertyType: projectDetails.propertyType,
      flatSizeSqft: projectDetails.flatSizeSqft,
      city: projectDetails.city,
      packageLabel: pkg?.label ?? "",
      rooms: roomBreakdowns.map(r => ({
        label: r.room.label,
        dims: r.dims,
        items: r.items,
        total: r.total,
      })),
      grandTotal,
      gst,
      finalTotal,
      validUntil,
    })
    const w = window.open("", "_blank")
    if (!w) { toast({ title: "Popup blocked", description: "Please allow popups for this site.", variant: "destructive" }); return }
    w.document.write(html)
    w.document.close()
    // slight delay so browser renders styles before print dialog
    setTimeout(() => { w.focus(); w.print() }, 600)
  }

  // ── Save quotation ──

  const mapPropertyType = (t: string) => {
    if (["1BHK","2BHK","3BHK","4BHK"].includes(t)) return "APARTMENT"
    if (t === "COMMERCIAL") return "COMMERCIAL"
    return t || undefined
  }

  async function ensureLeadId(): Promise<string> {
    if (projectDetails.leadId) return projectDetails.leadId
    if (!projectDetails.clientName.trim()) throw new Error("Client name is required.")
    if (!projectDetails.clientPhone.trim()) throw new Error("Client phone is required.")
    const res = await api.post("/crm/leads", {
      name: projectDetails.clientName.trim(),
      contact_number: projectDetails.clientPhone.trim(),
      email: projectDetails.clientEmail.trim() || undefined,
      source: "Quotation Wizard",
      location: projectDetails.city.trim() || undefined,
      property_type: mapPropertyType(projectDetails.propertyType),
      carpet_area: projectDetails.flatSizeSqft ? Number(projectDetails.flatSizeSqft) : undefined,
      budget_range: projectDetails.budgetRange || undefined,
    })
    const id = res.data?.id
    if (!id) throw new Error("Lead creation returned no ID.")
    updateProjectDetails({ leadId: id })
    return id
  }

  const saveMutation = useMutation({
    mutationFn: async () => {
      const leadId = await ensureLeadId()
      const payload = { ...buildQuotePayload(useQuoteWizardStore.getState()), lead_id: leadId }
      return (await api.post("/quotes", payload)).data
    },
    onSuccess: (data) => {
      const id = data?.id ?? data?.data?.id
      setSavedQuoteId(id)
      toast({ title: "Quotation saved", description: `Quote ${id ? `#${id.slice(0,8)}` : ""} created.` })
    },
    onError: (err: any) => {
      const detail = err?.response?.data?.detail
      toast({
        title: "Failed to save",
        description: typeof detail === "string" ? detail : err?.message ?? "Please try again.",
        variant: "destructive",
      })
    },
  })

  const handleConvertToProject = async () => {
    if (!savedQuoteId) return
    try {
      const start = new Date(); start.setDate(start.getDate() + 7)
      await api.post(`/projects/convert/${savedQuoteId}`, { start_date: start.toISOString().split("T")[0] })
      toast({ title: "Project created" })
      resetWizard()
      router.push("/dashboard/projects")
    } catch {
      toast({ title: "Conversion failed", variant: "destructive" })
    }
  }

  // ─── UI ────────────────────────────────────────────────────────────────────

  return (
    <div className="space-y-5">

      {/* ── Action strip ── */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-lg font-bold text-slate-900">Final Quotation</h2>
          <p className="text-sm text-muted-foreground">Review below, then export or save.</p>
        </div>
        <div className="flex items-center gap-2">
          <Button variant="outline" size="sm" onClick={handleExportPDF}>
            <Printer className="mr-1.5 h-4 w-4" />
            Export PDF
          </Button>
          <Button
            size="sm"
            disabled={saveMutation.isPending || !!savedQuoteId}
            onClick={() => saveMutation.mutate()}
            className="bg-slate-900 hover:bg-slate-800"
          >
            {saveMutation.isPending ? (
              <><Loader2 className="mr-1.5 h-4 w-4 animate-spin" />Saving…</>
            ) : savedQuoteId ? (
              <><CheckCircle2 className="mr-1.5 h-4 w-4 text-green-400" />Saved</>
            ) : (
              <><Download className="mr-1.5 h-4 w-4" />Save Quotation</>
            )}
          </Button>
          {savedQuoteId && (
            <Button size="sm" variant="outline" onClick={handleConvertToProject}>
              <ArrowRightCircle className="mr-1.5 h-4 w-4 text-emerald-600" />
              Convert to Project
            </Button>
          )}
        </div>
      </div>

      {/* ── Quotation Document ── */}
      <div className="rounded-xl border shadow-md overflow-hidden select-none" style={{ fontFamily: "Georgia, serif" }}>

        {/* Dark header */}
        <div className="bg-slate-900 px-8 py-6 flex items-center justify-between">
          {/* Logo */}
          <div>
            <div className="flex items-center gap-2">
              {/* Diamond mark */}
              <svg width="28" height="28" viewBox="0 0 28 28" fill="none">
                <path d="M14 2 L26 14 L14 26 L2 14 Z" fill="none" stroke="#d4af37" strokeWidth="1.5"/>
                <path d="M14 7 L21 14 L14 21 L7 14 Z" fill="#d4af37" opacity="0.3"/>
                <path d="M14 10 L18 14 L14 18 L10 14 Z" fill="#d4af37"/>
              </svg>
              <span className="text-2xl font-black tracking-[5px] text-amber-400" style={{ fontFamily: "Arial, sans-serif" }}>
                IGOLO
              </span>
            </div>
            <p className="text-[9px] tracking-[3px] text-slate-400 uppercase mt-1 ml-9" style={{ fontFamily: "Arial, sans-serif" }}>
              Interior Design Studio
            </p>
          </div>
          {/* Quote ref */}
          <div className="text-right">
            <p className="text-[8px] tracking-[3px] text-slate-500 uppercase" style={{ fontFamily: "Arial, sans-serif" }}>Design Quotation</p>
            <p className="text-base font-bold text-amber-400 mt-1 font-mono">{quoteNumber}</p>
            <p className="text-xs text-slate-500 mt-1" style={{ fontFamily: "Arial, sans-serif" }}>{fmtDate()}</p>
          </div>
        </div>

        {/* Gold gradient strip */}
        <div className="h-[3px]" style={{ background: "linear-gradient(to right, #b8860b, #d4af37, #f0c040, #d4af37, #b8860b)" }} />

        {/* White body */}
        <div className="bg-white px-8 py-7 space-y-7">

          {/* Client + Project */}
          <div className="grid grid-cols-2 gap-8">
            <div>
              <p className="text-[8px] tracking-[3px] uppercase text-slate-400 mb-3 border-b border-slate-100 pb-2" style={{ fontFamily: "Arial, sans-serif" }}>
                Prepared For
              </p>
              <p className="text-xl font-bold text-slate-900">{projectDetails.clientName || "—"}</p>
              {projectDetails.clientPhone && (
                <p className="text-xs text-slate-500 mt-1.5" style={{ fontFamily: "Arial, sans-serif" }}>
                  📞 {projectDetails.clientPhone}
                </p>
              )}
              {projectDetails.clientEmail && (
                <p className="text-xs text-slate-500 mt-0.5" style={{ fontFamily: "Arial, sans-serif" }}>
                  ✉ {projectDetails.clientEmail}
                </p>
              )}
            </div>
            <div>
              <p className="text-[8px] tracking-[3px] uppercase text-slate-400 mb-3 border-b border-slate-100 pb-2" style={{ fontFamily: "Arial, sans-serif" }}>
                Project Details
              </p>
              {projectDetails.projectName && (
                <p className="text-base font-bold text-slate-900 mb-2">{projectDetails.projectName}</p>
              )}
              <div className="grid grid-cols-2 gap-x-4 gap-y-2" style={{ fontFamily: "Arial, sans-serif" }}>
                {projectDetails.propertyType && (
                  <div><p className="text-[9px] text-slate-400 uppercase tracking-wider">Property</p><p className="text-sm font-semibold text-slate-700">{projectDetails.propertyType}</p></div>
                )}
                {projectDetails.flatSizeSqft && (
                  <div><p className="text-[9px] text-slate-400 uppercase tracking-wider">Area</p><p className="text-sm font-semibold text-slate-700">{projectDetails.flatSizeSqft} sqft</p></div>
                )}
                {projectDetails.city && (
                  <div><p className="text-[9px] text-slate-400 uppercase tracking-wider">City</p><p className="text-sm font-semibold text-slate-700">{projectDetails.city}</p></div>
                )}
                {pkg && (
                  <div><p className="text-[9px] text-slate-400 uppercase tracking-wider">Package</p><p className="text-sm font-semibold text-slate-700">{pkg.label}</p></div>
                )}
              </div>
            </div>
          </div>

          {/* Divider */}
          <div className="border-t border-slate-100" />

          {/* Scope of Work */}
          <div>
            <p className="text-[8px] tracking-[3px] uppercase text-slate-400 mb-4 border-b border-slate-100 pb-2" style={{ fontFamily: "Arial, sans-serif" }}>
              Scope of Work
            </p>

            {roomBreakdowns.map(({ room, items, total, dims }) => (
              <div key={room.key} className="mb-5">
                {/* Room header */}
                <div className="flex items-center justify-between bg-slate-50 px-4 py-2.5 border-l-[3px] border-amber-400">
                  <span className="text-sm font-bold text-slate-800" style={{ fontFamily: "Arial, sans-serif" }}>
                    {room.label}
                  </span>
                  {dims && (
                    <span className="text-[10px] text-slate-400" style={{ fontFamily: "Arial, sans-serif" }}>{dims}</span>
                  )}
                </div>

                {items.length === 0 ? (
                  <p className="px-4 py-3 text-xs text-slate-400 italic" style={{ fontFamily: "Arial, sans-serif" }}>
                    No items configured for this room.
                  </p>
                ) : (
                  <table className="w-full">
                    <tbody>
                      {items.map(item => (
                        <tr key={item.itemId} className="border-b border-slate-50">
                          <td className="py-2.5 px-4">
                            <p className="text-sm text-slate-700 font-semibold">{item.itemName}</p>
                            <p className="text-[10px] text-slate-400 mt-0.5" style={{ fontFamily: "Arial, sans-serif" }}>
                              {item.variantName}
                              {item.width ? ` · ${item.width}W × ${item.height}H ft` : ""}
                              {item.qty > 1 ? ` · Qty ${item.qty}` : ""}
                            </p>
                          </td>
                          <td className="py-2.5 px-4 w-24">
                            <span className={`inline-block rounded px-2 py-0.5 text-[9px] font-bold text-white uppercase ${tierBg(item.tier)}`} style={{ fontFamily: "Arial, sans-serif", letterSpacing: "0.5px" }}>
                              {item.tier}
                            </span>
                          </td>
                          <td className="py-2.5 px-4 text-right w-28">
                            <span className="text-sm font-bold text-slate-800" style={{ fontFamily: "Arial, sans-serif" }}>
                              {fmt(item.price)}
                            </span>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                    {total > 0 && (
                      <tfoot>
                        <tr className="bg-slate-50">
                          <td colSpan={2} className="px-4 py-2 text-xs font-semibold text-slate-500" style={{ fontFamily: "Arial, sans-serif" }}>
                            Room Total
                          </td>
                          <td className="px-4 py-2 text-right text-sm font-bold text-slate-800" style={{ fontFamily: "Arial, sans-serif" }}>
                            {fmt(total)}
                          </td>
                        </tr>
                      </tfoot>
                    )}
                  </table>
                )}
              </div>
            ))}
          </div>

          {/* Divider */}
          <div className="border-t border-slate-100" />

          {/* Payment + Cost Summary */}
          <div className="grid grid-cols-2 gap-8 items-start">

            {/* Payment Schedule */}
            <div>
              <p className="text-[8px] tracking-[3px] uppercase text-slate-400 mb-4 border-b border-slate-100 pb-2" style={{ fontFamily: "Arial, sans-serif" }}>
                Payment Schedule
              </p>
              {[
                { pct: 30, label: "Upon Agreement / Signing" },
                { pct: 40, label: "Commencement of Carpentry" },
                { pct: 30, label: "Final Completion & Handover" },
              ].map(m => (
                <div key={m.pct} className="flex items-center justify-between py-3 border-b border-slate-50 last:border-0">
                  <div>
                    <p className="text-base font-black text-amber-500" style={{ fontFamily: "Arial, sans-serif" }}>{m.pct}%</p>
                    <p className="text-[10px] text-slate-400 mt-0.5" style={{ fontFamily: "Arial, sans-serif" }}>{m.label}</p>
                  </div>
                  <p className="text-sm font-bold text-slate-800" style={{ fontFamily: "Arial, sans-serif" }}>
                    {fmt(Math.round(finalTotal * m.pct / 100))}
                  </p>
                </div>
              ))}
            </div>

            {/* Cost Summary */}
            <div className="rounded-xl bg-slate-50 p-5">
              <p className="text-[8px] tracking-[3px] uppercase text-slate-400 mb-4 border-b border-slate-200 pb-2" style={{ fontFamily: "Arial, sans-serif" }}>
                Cost Summary
              </p>
              <div className="space-y-2.5">
                <div className="flex justify-between text-sm">
                  <span className="text-slate-500">Works &amp; Interiors</span>
                  <span className="font-semibold text-slate-800" style={{ fontFamily: "Arial, sans-serif" }}>{fmt(grandTotal)}</span>
                </div>
                <div className="flex justify-between text-sm">
                  <span className="text-slate-500">GST @ 18%</span>
                  <span className="font-semibold text-slate-800" style={{ fontFamily: "Arial, sans-serif" }}>{fmt(gst)}</span>
                </div>
                <div className="border-t-2 border-slate-800 pt-3 mt-1 flex justify-between items-baseline">
                  <span className="font-bold text-slate-900">Total Amount</span>
                  <span className="text-xl font-black text-amber-500" style={{ fontFamily: "Arial, sans-serif" }}>{fmt(finalTotal)}</span>
                </div>
              </div>
            </div>
          </div>

          {/* Terms */}
          <div>
            <p className="text-[8px] tracking-[3px] uppercase text-slate-400 mb-3 border-b border-slate-100 pb-2" style={{ fontFamily: "Arial, sans-serif" }}>
              Terms &amp; Conditions
            </p>
            <div className="grid grid-cols-2 gap-x-6 gap-y-1" style={{ fontFamily: "Arial, sans-serif" }}>
              {[
                "Quotation valid for 30 days from date of issue.",
                "Prices include GST as mentioned in the cost summary.",
                "Any changes post-signing will be billed as Variation Orders.",
                "Timelines are subject to client-provided site access.",
                "Materials as specified; alternatives subject to mutual agreement.",
                "50% of material cost to be paid prior to procurement.",
              ].map(t => (
                <p key={t} className="text-[10px] text-slate-500 leading-relaxed">• {t}</p>
              ))}
            </div>
          </div>
        </div>

        {/* Dark footer */}
        <div className="bg-slate-900 px-8 py-4 flex items-center justify-between">
          <div>
            <p className="text-xs font-bold text-amber-400 tracking-wider" style={{ fontFamily: "Arial, sans-serif" }}>IGOLO INTERIOR</p>
            <p className="text-[9px] text-slate-500 mt-0.5" style={{ fontFamily: "Arial, sans-serif" }}>Crafted with precision · Delivered with care</p>
          </div>
          <div className="text-right">
            <p className="text-[9px] text-slate-500" style={{ fontFamily: "Arial, sans-serif" }}>Valid until {validUntil}</p>
            <p className="text-[9px] text-slate-600 mt-0.5" style={{ fontFamily: "Arial, sans-serif" }}>This is a computer-generated quotation</p>
          </div>
        </div>
      </div>

      {/* Bottom actions */}
      <div className="flex items-center justify-between pt-2 pb-8">
        <p className="text-xs text-muted-foreground">
          {grandTotal === 0
            ? "No items configured yet. Go back to Step 3 to configure rooms."
            : `${roomBreakdowns.filter(r => r.items.length > 0).length} of ${rooms.length} room${rooms.length !== 1 ? "s" : ""} configured.`}
        </p>
        <div className="flex gap-2">
          <Button variant="outline" onClick={handleExportPDF}>
            <Download className="mr-1.5 h-4 w-4" />
            Export PDF
          </Button>
          {savedQuoteId && (
            <Button variant="outline" onClick={() => api.post(`/quotes/${savedQuoteId}/send`)
              .then(() => toast({ title: "Sent to client" }))
              .catch(() => toast({ title: "Send failed", variant: "destructive" }))}>
              <Send className="mr-1.5 h-4 w-4" />
              Send to Client
            </Button>
          )}
        </div>
      </div>
    </div>
  )
}
