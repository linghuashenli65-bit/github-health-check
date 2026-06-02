interface Props {
  progress: number
  currentStep: string | null
  status: string
}

const STATUS_LABELS: Record<string, string> = {
  pending: '等待中',
  fetching: '获取仓库信息',
  analyzing: '分析代码中',
  ai_reviewing: 'AI 评审中',
  scoring: '评分计算中',
  reporting: '生成报告中',
  completed: '分析完成',
  failed: '分析失败',
}

const STATUS_COLORS: Record<string, string> = {
  pending: 'bg-gray-400',
  fetching: 'bg-blue-500',
  analyzing: 'bg-blue-500',
  ai_reviewing: 'bg-purple-500',
  scoring: 'bg-orange-500',
  reporting: 'bg-orange-500',
  completed: 'bg-green-500',
  failed: 'bg-red-500',
}

export default function ProgressBar({ progress, currentStep, status }: Props) {
  const barColor = STATUS_COLORS[status] || 'bg-blue-500'

  return (
    <div className="space-y-2">
      <div className="flex justify-between text-sm text-gray-600">
        <span>{currentStep || STATUS_LABELS[status] || status}</span>
        <span className="font-medium">{progress}%</span>
      </div>
      <div className="w-full bg-gray-200 rounded-full h-2.5 overflow-hidden">
        <div
          className={`h-full rounded-full transition-all duration-500 ${barColor}`}
          style={{ width: `${Math.max(progress, 5)}%` }}
        />
      </div>
    </div>
  )
}
