import { useT } from '../i18n/useT'

interface Props {
  progress: number
  currentStep: string | null
  status: string
}

export default function ProgressBar({ progress, currentStep, status }: Props) {
  const { t } = useT()

  const STATUS_LABELS: Record<string, string> = {
    pending: t('status.pending'),
    fetching: t('status.fetching'),
    analyzing: t('status.analyzing'),
    ai_reviewing: t('status.ai_reviewing'),
    scoring: t('status.scoring'),
    reporting: t('status.reporting'),
    completed: t('status.completed'),
    failed: t('status.failed'),
  }

  const STATUS_COLORS: Record<string, string> = {
    pending: 'bg-slate-400',
    fetching: 'bg-sky-500',
    analyzing: 'bg-sky-500',
    ai_reviewing: 'bg-violet-500',
    scoring: 'bg-amber-500',
    reporting: 'bg-amber-500',
    completed: 'bg-emerald-500',
    failed: 'bg-red-500',
  }

  const barColor = STATUS_COLORS[status] || 'bg-sky-500'
  const boundedProgress = Math.min(Math.max(progress, 0), 100)

  return (
    <div className="space-y-2">
      <div className="flex justify-between gap-4 text-sm text-slate-600">
        <span className="truncate">{currentStep || STATUS_LABELS[status] || status}</span>
        <span className="shrink-0 font-medium text-slate-900">{Math.round(boundedProgress)}%</span>
      </div>
      <div className="h-2.5 w-full overflow-hidden rounded-full bg-slate-200">
        <div
          className={`h-full rounded-full transition-all duration-500 ${barColor}`}
          style={{ width: `${Math.max(boundedProgress, 5)}%` }}
        />
      </div>
    </div>
  )
}
