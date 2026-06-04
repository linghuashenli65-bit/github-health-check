import { useT } from '../i18n/useT'
import type { Suggestion } from '../types'

export default function ReportSuggestions({ suggestions }: { suggestions: Suggestion[] }) {
  const { t } = useT()
  if (suggestions.length === 0) return null

  const priorityStyles: Record<string, { border: string; bg: string; dot: string; label: string }> = {
    critical: { border: 'border-red-200', bg: 'bg-red-50', dot: 'bg-red-600', label: t('priority.critical') },
    high: { border: 'border-orange-200', bg: 'bg-orange-50', dot: 'bg-orange-600', label: t('priority.high') },
    medium: { border: 'border-yellow-200', bg: 'bg-yellow-50', dot: 'bg-yellow-600', label: t('priority.medium') },
    low: { border: 'border-gray-200', bg: 'bg-gray-50', dot: 'bg-gray-400', label: t('priority.low') },
  }
  const categoryLabels: Record<string, string> = {
    security: t('report.security'), community: 'Community', engineering: t('report.engineeringStandards'),
    code_quality: t('report.codeQuality'), ai: 'AI',
  }

  return (
    <div className="bg-white rounded-xl border border-gray-200 p-6">
      <h2 className="text-lg font-semibold text-gray-900 mb-4">{t('report.suggestions')}</h2>
      <div className="space-y-3">
        {suggestions.map((s, i) => {
          const ps = priorityStyles[s.priority] || priorityStyles.low
          return (
            <div key={i} className={`border ${ps.border} rounded-lg p-4 ${ps.bg}`}>
              <div className="flex items-center gap-2 mb-1.5">
                <span className={`inline-flex items-center gap-1 ${ps.dot} text-white text-xs px-2 py-0.5 rounded-full font-medium`}>
                  <span className="w-1.5 h-1.5 rounded-full bg-white inline-block" />
                  {ps.label}
                </span>
                <span className="text-xs text-gray-500 bg-white/80 px-2 py-0.5 rounded-full">
                  {categoryLabels[s.category] || s.category}
                </span>
              </div>
              <p className="text-sm font-semibold text-gray-900 mb-0.5">{s.title}</p>
              <p className="text-xs text-gray-600 mb-1.5 leading-relaxed">{s.description}</p>
              <p className="text-xs text-gray-500">
                <span className="font-medium">{t('report.suggestionsImpact')}: </span>{s.impact}
              </p>
            </div>
          )
        })}
      </div>
    </div>
  )
}
