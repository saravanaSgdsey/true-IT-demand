import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { createDemand } from '../services/api'
import toast from 'react-hot-toast'
import { PlusCircle, ChevronRight, Info } from 'lucide-react'

const DEPARTMENTS = ['Finance', 'HR', 'IT', 'Operations', 'Sales', 'Legal & Compliance', 'Supply Chain', 'Customer Experience', 'Marketing', 'Risk & Compliance']
const PROJECT_TYPES = ['New System', 'Enhancement', 'Integration', 'Compliance', 'Infrastructure', 'Analytics', 'Migration', 'Other']
const BUSINESS_UNITS = ['Corporate', 'APAC', 'EMEA', 'Americas', 'Digital', 'Shared Services']

const INITIAL = {
  title: '', description: '', requestor_name: '', requestor_email: '',
  department: '', business_unit: '', project_type: '',
  estimated_budget: '', estimated_effort_days: '',
  expected_start_date: '', expected_completion_date: '',
  business_problem: '', expected_outcome: '', affected_users: ''
}

function Field({ label, required, hint, children }) {
  return (
    <div>
      <label className="label">
        {label} {required && <span className="text-red-500">*</span>}
        {hint && <span className="text-gray-400 font-normal ml-1">· {hint}</span>}
      </label>
      {children}
    </div>
  )
}

export default function DemandIntake() {
  const [form, setForm] = useState(INITIAL)
  const [submitting, setSubmitting] = useState(false)
  const [step, setStep] = useState(1)
  const navigate = useNavigate()

  const set = (k) => (e) => setForm(f => ({ ...f, [k]: e.target.value }))

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!form.title || !form.description || !form.requestor_name || !form.requestor_email || !form.department) {
      toast.error('Please fill in all required fields.')
      return
    }
    setSubmitting(true)
    try {
      const payload = {
        ...form,
        estimated_budget: form.estimated_budget ? parseFloat(form.estimated_budget) : null,
        estimated_effort_days: form.estimated_effort_days ? parseInt(form.estimated_effort_days) : null,
        affected_users: form.affected_users ? parseInt(form.affected_users) : null,
      }
      const res = await createDemand(payload)
      toast.success(`Demand ${res.data.demand_id} submitted successfully!`)
      navigate('/deduplication')
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Failed to submit demand.')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="p-8 max-w-4xl mx-auto space-y-6">
      {/* Header */}
      <div>
        <div className="flex items-center gap-2 text-xs text-ey-gray-mid mb-2">
          <span className="w-5 h-5 rounded-full bg-ey-yellow text-white font-bold text-[10px] flex items-center justify-center">01</span>
          Use Case 1 · Demand Intake
        </div>
        <h1 className="text-2xl font-bold text-ey-gray">Submit New IT Demand</h1>
        <p className="text-sm text-ey-gray-mid mt-1">
          Provide comprehensive details about your IT demand. The AI agent will analyze it for deduplication and scoring.
        </p>
      </div>

      {/* Step indicator */}
      <div className="flex items-center gap-2">
        {[
          { n: 1, label: 'Basic Info' },
          { n: 2, label: 'Business Case' },
          { n: 3, label: 'Estimates' },
        ].map((s, i) => (
          <div key={s.n} className="flex items-center gap-2">
            <button
              onClick={() => setStep(s.n)}
              className={`flex items-center gap-2 px-3 py-1.5 rounded-lg text-sm font-medium transition-colors ${
                step === s.n ? 'bg-ey-gray text-white' : step > s.n ? 'bg-green-100 text-green-700' : 'bg-gray-100 text-gray-400'
              }`}
            >
              <span className="w-4 h-4 rounded-full text-[10px] font-bold flex items-center justify-center bg-white/20">{s.n}</span>
              {s.label}
            </button>
            {i < 2 && <ChevronRight size={14} className="text-gray-300" />}
          </div>
        ))}
      </div>

      <form onSubmit={handleSubmit} className="space-y-6">
        {/* Step 1: Basic Info */}
        {step === 1 && (
          <div className="card">
            <div className="card-header flex items-center gap-2">
              <span className="w-6 h-6 rounded-full bg-ey-yellow text-white font-bold text-xs flex items-center justify-center">1</span>
              <h2 className="font-semibold text-ey-gray">Basic Information</h2>
            </div>
            <div className="card-body space-y-4">
              <Field label="Demand Title" required hint="Concise, descriptive title">
                <input className="input-field" value={form.title} onChange={set('title')} placeholder="e.g., Automated Invoice Processing System" />
              </Field>
              <Field label="Detailed Description" required hint="Minimum 20 characters">
                <textarea className="textarea-field" rows={4} value={form.description} onChange={set('description')}
                  placeholder="Describe the IT solution or capability being requested..." />
              </Field>
              <div className="grid grid-cols-2 gap-4">
                <Field label="Requestor Name" required>
                  <input className="input-field" value={form.requestor_name} onChange={set('requestor_name')} placeholder="Full name" />
                </Field>
                <Field label="Requestor Email" required>
                  <input className="input-field" type="email" value={form.requestor_email} onChange={set('requestor_email')} placeholder="email@company.com" />
                </Field>
              </div>
              <div className="grid grid-cols-2 gap-4">
                <Field label="Department" required>
                  <select className="select-field" value={form.department} onChange={set('department')}>
                    <option value="">Select department</option>
                    {DEPARTMENTS.map(d => <option key={d}>{d}</option>)}
                  </select>
                </Field>
                <Field label="Business Unit">
                  <select className="select-field" value={form.business_unit} onChange={set('business_unit')}>
                    <option value="">Select business unit</option>
                    {BUSINESS_UNITS.map(b => <option key={b}>{b}</option>)}
                  </select>
                </Field>
              </div>
              <Field label="Project Type">
                <select className="select-field" value={form.project_type} onChange={set('project_type')}>
                  <option value="">Select type</option>
                  {PROJECT_TYPES.map(t => <option key={t}>{t}</option>)}
                </select>
              </Field>
              <div className="flex justify-end">
                <button type="button" onClick={() => setStep(2)} className="btn-secondary">
                  Next: Business Case <ChevronRight size={16} />
                </button>
              </div>
            </div>
          </div>
        )}

        {/* Step 2: Business Case */}
        {step === 2 && (
          <div className="card">
            <div className="card-header flex items-center gap-2">
              <span className="w-6 h-6 rounded-full bg-ey-yellow text-white font-bold text-xs flex items-center justify-center">2</span>
              <h2 className="font-semibold text-ey-gray">Business Case</h2>
              <p className="text-xs text-gray-400 ml-auto">This information feeds into the DPI Scoring AI Agent</p>
            </div>
            <div className="card-body space-y-4">
              <div className="bg-ey-yellow/10 border border-ey-yellow/30 rounded-lg p-3 flex gap-2">
                <Info size={16} className="text-ey-gray flex-shrink-0 mt-0.5" />
                <p className="text-xs text-ey-gray">
                  The AI agent will use the business problem and expected outcome to score this demand on all six DPI dimensions. 
                  Provide as much detail as possible for accurate prioritization.
                </p>
              </div>
              <Field label="Business Problem" required hint="What problem are you trying to solve?">
                <textarea className="textarea-field" rows={4} value={form.business_problem} onChange={set('business_problem')}
                  placeholder="Describe the current pain point, its impact on operations, cost of inaction..." />
              </Field>
              <Field label="Expected Outcome" required hint="What does success look like?">
                <textarea className="textarea-field" rows={4} value={form.expected_outcome} onChange={set('expected_outcome')}
                  placeholder="Describe measurable outcomes, KPIs, ROI expectations..." />
              </Field>
              <Field label="Number of Affected Users">
                <input className="input-field" type="number" min="0" value={form.affected_users} onChange={set('affected_users')} placeholder="e.g., 500" />
              </Field>
              <div className="flex justify-between">
                <button type="button" onClick={() => setStep(1)} className="btn-ghost">← Back</button>
                <button type="button" onClick={() => setStep(3)} className="btn-secondary">
                  Next: Estimates <ChevronRight size={16} />
                </button>
              </div>
            </div>
          </div>
        )}

        {/* Step 3: Estimates */}
        {step === 3 && (
          <div className="card">
            <div className="card-header flex items-center gap-2">
              <span className="w-6 h-6 rounded-full bg-ey-yellow text-white font-bold text-xs flex items-center justify-center">3</span>
              <h2 className="font-semibold text-ey-gray">Estimates & Timeline</h2>
            </div>
            <div className="card-body space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <Field label="Estimated Budget (USD)" hint="Optional">
                  <input className="input-field" type="number" min="0" step="1000" value={form.estimated_budget} onChange={set('estimated_budget')} placeholder="e.g., 500000" />
                </Field>
                <Field label="Estimated Effort (Days)" hint="Working days">
                  <input className="input-field" type="number" min="1" value={form.estimated_effort_days} onChange={set('estimated_effort_days')} placeholder="e.g., 120" />
                </Field>
                <Field label="Expected Start Date">
                  <input className="input-field" value={form.expected_start_date} onChange={set('expected_start_date')} placeholder="e.g., Q3 2025 or 2025-07-01" />
                </Field>
                <Field label="Expected Completion Date">
                  <input className="input-field" value={form.expected_completion_date} onChange={set('expected_completion_date')} placeholder="e.g., Q1 2026 or 2026-03-31" />
                </Field>
              </div>

              {/* Summary Preview */}
              {form.title && (
                <div className="bg-gray-50 border border-gray-200 rounded-lg p-4 space-y-2">
                  <p className="text-xs font-semibold text-gray-500 uppercase tracking-wide">Submission Summary</p>
                  <p className="font-semibold text-ey-gray">{form.title}</p>
                  <div className="flex flex-wrap gap-2 text-xs">
                    {form.department && <span className="bg-blue-50 text-blue-700 px-2 py-0.5 rounded">{form.department}</span>}
                    {form.project_type && <span className="bg-purple-50 text-purple-700 px-2 py-0.5 rounded">{form.project_type}</span>}
                    {form.estimated_budget && <span className="bg-green-50 text-green-700 px-2 py-0.5 rounded">${Number(form.estimated_budget).toLocaleString()}</span>}
                  </div>
                </div>
              )}

              <div className="flex justify-between">
                <button type="button" onClick={() => setStep(2)} className="btn-ghost">← Back</button>
                <button type="submit" disabled={submitting} className="btn-primary">
                  {submitting ? (
                    <><span className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" /> Submitting...</>
                  ) : (
                    <><PlusCircle size={16} /> Submit Demand</>
                  )}
                </button>
              </div>
            </div>
          </div>
        )}
      </form>
    </div>
  )
}
