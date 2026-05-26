"use client"

import { useEffect } from "react"
import { useRouter } from "next/navigation"
import { useQuoteWizardStore } from "@/store/quote-wizard-store"
import { useCatalogPricing } from "@/hooks/use-catalog-pricing"
import { WizardStepper } from "./wizard-stepper"
import { StartScreen } from "./start-screen"
import StepProject from "./steps/step-project"
import StepRooms from "./steps/step-rooms"
import StepItems from "./steps/step-items"
import { StepGenerate } from "./steps/step-generate"
import RoomBuilderPage from "./room-builder-modal"
import { Button } from "@/components/ui/button"
import { useToast } from "@/components/ui/use-toast"
import {
  ArrowLeft,
  ArrowRight,
  Check,
  Loader2,
  Save,
} from "lucide-react"

function StepContent({ step }: { step: number }) {
  switch (step) {
    case 0: return <StartScreen />
    case 1: return <StepProject />
    case 2: return <StepRooms />
    case 3: return <StepItems />
    case 4: return <StepGenerate />
    default: return null
  }
}

const STEP_TITLES = [
  "",
  "Step 1 of 4 — Client & project details",
  "Step 2 of 4 — Select rooms to design",
  "Step 3 of 4 — Configure rooms with Room Builder",
  "Step 4 of 4 — Review & export final quotation",
]

export function WizardShell() {
  const router = useRouter()
  const { toast } = useToast()
  const {
    currentStep,
    goToStep,
    nextStep,
    prevStep,
    resetWizard,
    activeBuilderRoomKey,
    closeRoomBuilder,
    rooms,
    roomBuilderData,
    updateRoomBuilder,
    saveDraft,
    draftSaveStatus,
    setCatalogPricing,
  } = useQuoteWizardStore()

  const { data: pricingData } = useCatalogPricing()

  useEffect(() => {
    if (pricingData?.pricing_map) {
      setCatalogPricing(pricingData.pricing_map)
    }
  }, [pricingData, setCatalogPricing])

  function handleNextClick() {
    const s = useQuoteWizardStore.getState()
    if (s.currentStep === 1) {
      if (!s.projectDetails.clientName.trim()) {
        toast({ title: "Required", description: "Enter client name" })
        return
      }
      if (!s.projectDetails.propertyType) {
        toast({ title: "Required", description: "Select property type" })
        return
      }
      if (!s.projectDetails.packageType) {
        toast({ title: "Required", description: "Select a package" })
        return
      }
    }
    if (s.currentStep === 2) {
      if (s.rooms.length === 0) {
        toast({ title: "Required", description: "Select at least one room" })
        return
      }
    }
    if (s.currentStep === 3) {
      const hasConfig = s.rooms.some(
        (r) => r.selectedItemKeys.length > 0 || !!s.roomBuilderData[r.key]
      )
      if (!hasConfig) {
        toast({
          title: "Configure at least one room",
          description: "Open Room Builder for any room to add items and pricing.",
        })
        return
      }
    }
    nextStep()
    if (s.currentStep >= 1) saveDraft()
  }

  useEffect(() => {
    resetWizard()
  }, [resetWizard])

  const isStartScreen = currentStep === 0
  const isLastStep = currentStep === 4

  // ── Room Builder full-page takeover ──
  if (activeBuilderRoomKey) {
    const activeRoom = rooms.find((r) => r.key === activeBuilderRoomKey)
    if (activeRoom) {
      return (
        <div className="-m-6 overflow-hidden" style={{ height: "calc(100vh - 4rem)" }}>
          <RoomBuilderPage
            room={activeRoom}
            initialConfig={roomBuilderData[activeBuilderRoomKey]}
            onSave={(config) => {
              updateRoomBuilder(activeBuilderRoomKey, config)
              closeRoomBuilder()
            }}
            onClose={closeRoomBuilder}
          />
        </div>
      )
    }
  }

  return (
    <div className="min-h-[calc(100vh-4rem)]">
      {/* Top Header */}
      <div className="flex items-center justify-between border-b px-1 py-3">
        <div className="flex items-center gap-3">
          <Button
            variant="ghost"
            size="icon"
            onClick={() => {
              if (currentStep > 0) prevStep()
              else router.push("/dashboard/sales/quotes")
            }}
          >
            <ArrowLeft className="h-5 w-5" />
          </Button>
          <div>
            <h1 className="text-lg font-bold">New Smart Quotation</h1>
            <p className="text-xs text-muted-foreground">
              {isStartScreen ? "Choose how to start" : STEP_TITLES[currentStep]}
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2">
          {!isStartScreen && (
            <Button
              variant="outline"
              size="sm"
              disabled={draftSaveStatus === "saving"}
              onClick={() => saveDraft()}
            >
              {draftSaveStatus === "saving" && <Loader2 className="mr-2 h-4 w-4 animate-spin" />}
              {draftSaveStatus === "saved" && <Check className="mr-2 h-4 w-4 text-green-600" />}
              {draftSaveStatus !== "saving" && draftSaveStatus !== "saved" && (
                <Save className="mr-2 h-4 w-4" />
              )}
              {draftSaveStatus === "saving"
                ? "Saving…"
                : draftSaveStatus === "saved"
                  ? "Saved"
                  : draftSaveStatus === "error"
                    ? "Save Failed"
                    : "Save Draft"}
            </Button>
          )}
        </div>
      </div>

      {/* Stepper */}
      {!isStartScreen && (
        <div className="border-b px-4 py-2">
          <WizardStepper currentStep={currentStep} onStepClick={goToStep} />
        </div>
      )}

      {/* Main Content */}
      <div className="flex">
        <div className="flex-1 min-w-0">
          <div className={`mx-auto ${isStartScreen ? "max-w-3xl py-12" : "max-w-4xl p-6"}`}>
            <StepContent step={currentStep} />
          </div>

          {/* Footer Nav */}
          {!isStartScreen && (
            <div className="sticky bottom-0 border-t bg-white px-6 py-3">
              <div className="mx-auto flex max-w-4xl items-center justify-between">
                <Button variant="outline" onClick={prevStep} disabled={currentStep <= 1}>
                  Previous
                </Button>
                {!isLastStep && (
                  <Button onClick={handleNextClick}>
                    Next Step
                    <ArrowRight className="ml-2 h-4 w-4" />
                  </Button>
                )}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
