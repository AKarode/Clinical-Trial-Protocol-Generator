'use client'

import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { ChevronRight, ChevronLeft, CheckCircle, AlertCircle } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Progress } from '@/components/ui/progress'
import { ConfigStep } from './wizard-steps/config-step'
import { DesignStep } from './wizard-steps/design-step'
import { BudgetStep } from './wizard-steps/budget-step'
import { ReviewStep } from './wizard-steps/review-step'
import { ProtocolData } from '@/types/protocol'

interface ProtocolWizardProps {
  onComplete: (data: ProtocolData) => void
}

const steps = [
  { id: 'config', title: 'Study Configuration', description: 'Define disease, intervention, and basic parameters' },
  { id: 'design', title: 'Study Design', description: 'Set phase, allocation, timeline, and statistics' },
  { id: 'budget', title: 'Budget & Monitoring', description: 'Configure enrollment, monitoring, and constraints' },
  { id: 'review', title: 'Review & Generate', description: 'Review protocol and select generation mode' }
]

export function ProtocolWizard({ onComplete }: ProtocolWizardProps) {
  const [currentStep, setCurrentStep] = useState(0)
  const [wizardData, setWizardData] = useState<Partial<ProtocolData>>({})
  const [stepValidation, setStepValidation] = useState<Record<number, boolean>>({})
  const [isGenerating, setIsGenerating] = useState(false)

  const updateWizardData = (stepData: Partial<ProtocolData>) => {
    setWizardData(prev => ({ ...prev, ...stepData }))
  }

  const validateCurrentStep = (isValid: boolean) => {
    setStepValidation(prev => ({ ...prev, [currentStep]: isValid }))
  }

  const nextStep = () => {
    if (currentStep < steps.length - 1) {
      setCurrentStep(currentStep + 1)
    }
  }

  const prevStep = () => {
    if (currentStep > 0) {
      setCurrentStep(currentStep - 1)
    }
  }

  const handleGenerate = async () => {
    setIsGenerating(true)
    
    try {
      // Simulate API call to backend
      await new Promise(resolve => setTimeout(resolve, 3000))
      
      // Complete protocol data
      const completeData: ProtocolData = {
        ...wizardData as ProtocolData,
        id: `PROT-${Date.now()}`,
        createdAt: new Date().toISOString(),
        status: 'draft'
      }
      
      onComplete(completeData)
    } catch (error) {
      console.error('Protocol generation failed:', error)
    } finally {
      setIsGenerating(false)
    }
  }

  const isCurrentStepValid = stepValidation[currentStep] || false
  const progress = ((currentStep + 1) / steps.length) * 100

  return (
    <Card className="w-full max-w-4xl mx-auto">
      <CardHeader>
        <div className="flex items-center justify-between mb-4">
          <div>
            <CardTitle className="text-2xl">Protocol Wizard</CardTitle>
            <CardDescription>
              Step {currentStep + 1} of {steps.length}: {steps[currentStep].title}
            </CardDescription>
          </div>
          <div className="text-right">
            <div className="text-sm text-gray-500 mb-1">Progress</div>
            <Progress value={progress} className="w-32" />
          </div>
        </div>

        {/* Step indicator */}
        <div className="flex items-center space-x-4 mb-6">
          {steps.map((step, index) => (
            <div key={step.id} className="flex items-center">
              <div className={`
                flex items-center justify-center w-8 h-8 rounded-full text-sm font-medium
                ${index <= currentStep 
                  ? 'bg-blue-600 text-white' 
                  : 'bg-gray-200 text-gray-500'
                }
                ${index < currentStep ? 'bg-green-600' : ''}
              `}>
                {index < currentStep ? (
                  <CheckCircle className="w-5 h-5" />
                ) : (
                  index + 1
                )}
              </div>
              
              {index < steps.length - 1 && (
                <div className={`
                  w-16 h-1 mx-2
                  ${index < currentStep ? 'bg-green-600' : 'bg-gray-200'}
                `} />
              )}
            </div>
          ))}
        </div>
      </CardHeader>

      <CardContent>
        <AnimatePresence mode="wait">
          <motion.div
            key={currentStep}
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -20 }}
            transition={{ duration: 0.3 }}
          >
            {currentStep === 0 && (
              <ConfigStep 
                data={wizardData}
                onUpdate={updateWizardData}
                onValidate={validateCurrentStep}
              />
            )}
            
            {currentStep === 1 && (
              <DesignStep 
                data={wizardData}
                onUpdate={updateWizardData}
                onValidate={validateCurrentStep}
              />
            )}
            
            {currentStep === 2 && (
              <BudgetStep 
                data={wizardData}
                onUpdate={updateWizardData}
                onValidate={validateCurrentStep}
              />
            )}
            
            {currentStep === 3 && (
              <ReviewStep 
                data={wizardData}
                onUpdate={updateWizardData}
                onValidate={validateCurrentStep}
              />
            )}
          </motion.div>
        </AnimatePresence>

        {/* Navigation */}
        <div className="flex items-center justify-between mt-8 pt-6 border-t">
          <Button 
            variant="outline" 
            onClick={prevStep}
            disabled={currentStep === 0}
          >
            <ChevronLeft className="w-4 h-4 mr-2" />
            Previous
          </Button>

          <div className="flex items-center space-x-2">
            {!isCurrentStepValid && currentStep < steps.length - 1 && (
              <div className="flex items-center text-amber-600 text-sm">
                <AlertCircle className="w-4 h-4 mr-1" />
                Complete required fields
              </div>
            )}
            
            {currentStep < steps.length - 1 ? (
              <Button 
                onClick={nextStep}
                disabled={!isCurrentStepValid}
              >
                Next
                <ChevronRight className="w-4 h-4 ml-2" />
              </Button>
            ) : (
              <Button 
                onClick={handleGenerate}
                disabled={!isCurrentStepValid || isGenerating}
                className="bg-green-600 hover:bg-green-700"
              >
                {isGenerating ? 'Generating...' : 'Generate Protocol'}
              </Button>
            )}
          </div>
        </div>
      </CardContent>
    </Card>
  )
}