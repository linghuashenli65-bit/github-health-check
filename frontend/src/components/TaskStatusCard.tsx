import type { Task } from '../types'
import { useT } from '../i18n/useT'
import ProgressBar from './ProgressBar'

interface Props {
  task: Task
  onRetry?: () => void
  isRetrying?: boolean
}

export default function TaskStatusCard({ task, onRetry, isRetrying }: Props) {
  const { t } = useT()
  const isFinished = task.status === 'completed' || task.status === 'failed'

  return (
    <div className="bg-white rounded-xl shadow-sm border p-6 space-y-4">
      <div className="flex items-start justify-between">
        <div className="space-y-1">
          <h2 className="text-lg font-semibold text-gray-900 break-all">
            {task.repo_url}
          </h2>
          <p className="text-sm text-gray-500">
            Task ID: {task.id}
          </p>
        </div>
        <span className={`px-3 py-1 rounded-full text-xs font-medium ${
          task.status === 'completed' ? 'bg-green-100 text-green-800' :
          task.status === 'failed' ? 'bg-red-100 text-red-800' :
          task.status === 'pending' ? 'bg-gray-100 text-gray-800' :
          'bg-blue-100 text-blue-800'
        }`}>
          {task.status}
        </span>
      </div>

      {!isFinished && (
        <ProgressBar
          progress={task.progress}
          currentStep={task.current_step}
          status={task.status}
        />
      )}

      {task.status === 'completed' && (
        <div className="bg-green-50 border border-green-200 rounded-lg p-4 text-green-700 text-sm">
          {t('common.viewReportComingSoon')}
        </div>
      )}

      {task.error_message && (
        <div className="bg-red-50 border border-red-200 rounded-lg p-4 text-red-700 text-sm">
          <p className="font-medium mb-1">{t('common.errorInfo')}</p>
          <p>{task.error_message}</p>
        </div>
      )}

      {task.status === 'failed' && onRetry && (
        <button
          onClick={onRetry}
          disabled={isRetrying}
          className="w-full py-2 px-4 bg-orange-600 text-white rounded-lg font-medium hover:bg-orange-700 disabled:opacity-50 transition-colors"
        >
          {isRetrying ? t('common.retrying') : t('common.retryBtn')}
        </button>
      )}
    </div>
  )
}
