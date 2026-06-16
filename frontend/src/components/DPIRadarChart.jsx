import { RadarChart, PolarGrid, PolarAngleAxis, Radar, ResponsiveContainer, Tooltip } from 'recharts'

const DIMENSION_LABELS = {
  strategic_alignment: 'Strategic\nAlignment',
  financial_value: 'Financial\nValue',
  risk_impact: 'Risk\nImpact',
  urgency: 'Urgency',
  resource_feasibility: 'Resource\nFeasibility',
  technical_feasibility: 'Technical\nFeasibility',
}

export default function DPIRadarChart({ score }) {
  if (!score) return null

  const data = Object.entries(DIMENSION_LABELS).map(([key, label]) => ({
    dimension: label,
    score: score[key] || 0,
    fullMark: 10,
  }))

  return (
    <ResponsiveContainer width="100%" height={280}>
      <RadarChart data={data} margin={{ top: 10, right: 30, bottom: 10, left: 30 }}>
        <PolarGrid stroke="#e5e7eb" />
        <PolarAngleAxis
          dataKey="dimension"
          tick={{ fontSize: 11, fill: '#747480' }}
        />
        <Radar
          name="DPI Score"
          dataKey="score"
          stroke="#E50019"
          fill="#E50019"
          fillOpacity={0.25}
          strokeWidth={2}
        />
        <Tooltip
          formatter={(value) => [`${value}/10`, 'Score']}
          contentStyle={{
            background: '#1B1E3D',
            border: 'none',
            borderRadius: '8px',
            color: '#fff',
            fontSize: '12px',
          }}
        />
      </RadarChart>
    </ResponsiveContainer>
  )
}
