'use client'

import { useState } from 'react'
import { ProtocolWizard } from '@/components/protocol-wizard'
import { ValidationDashboard } from '@/components/validation-dashboard'
import { ProtocolData } from '@/types/protocol'

export default function Home() {
  const [protocolData, setProtocolData] = useState<ProtocolData | null>(null)
  const [validationReport, setValidationReport] = useState(null)

  return (
    <main className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      <div className="container mx-auto py-8">
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-gray-900 mb-4">
            Clinical Trial Protocol AI Designer
          </h1>
          <p className="text-xl text-gray-600 max-w-3xl mx-auto">
            Generate professional-grade clinical trial protocols with AI-powered validation, 
            regulatory compliance checking, and industry-standard formatting.
          </p>
        </div>

        {!protocolData ? (
          <ProtocolWizard 
            onComplete={setProtocolData}
          />
        ) : (
          <div className="space-y-8">
            <ValidationDashboard 
              protocolData={protocolData}
              onValidationComplete={setValidationReport}
            />
            
            {validationReport && (
              <div className="bg-white rounded-lg shadow-lg p-6">
                <h2 className="text-2xl font-bold mb-4">Protocol Ready for Export</h2>
                <p className="text-gray-600 mb-4">
                  Your protocol has been validated and is ready for professional export.
                </p>
                <div className="flex gap-4">
                  <button className="bg-blue-600 text-white px-6 py-2 rounded-lg hover:bg-blue-700">
                    Export PDF
                  </button>
                  <button className="bg-green-600 text-white px-6 py-2 rounded-lg hover:bg-green-700">
                    Export NIH Template
                  </button>
                  <button className="bg-purple-600 text-white px-6 py-2 rounded-lg hover:bg-purple-700">
                    Export Registry XML
                  </button>
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </main>
  )
}