import { useT } from '../i18n/useT'
import { useLocale } from '../i18n/context'
import type { Task } from '../types'

interface Props {
  tasks: Task[]
  page: number
  total: number
  perPage: number
  onPageChange: (page: number) => void
}

export default function HistoryList({ tasks, page, total, perPage, onPageChange }: Props) {
  const { locale } = useLocale()
  const { t } = useT()
  const totalPages = Math.ceil(total / perPage)

  if (tasks.length === 0) {
    return (
      <div className="rounded-lg border border-dashed border-slate-300 bg-white py-12 text-center text-slate-500">
        {t('common.noRecords')}
      </div>
    )
  }

  return (
    <div className="space-y-4">
      <div className="overflow-hidden rounded-lg border border-slate-200 bg-white shadow-sm">
        {tasks.map((task) => (
          <a
            key={task.id}
            href={`/tasks/${task.id}`}
            className="block border-b border-slate-100 p-4 transition last:border-b-0 hover:bg-slate-50"
          >
            <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
              <div className="flex-1 min-w-0 mr-4">
                <p className="truncate text-sm font-medium text-slate-950">
                  {task.repo_url}
                </p>
                <p className="mt-1 text-xs text-slate-500">
                  {new Date(task.created_at).toLocaleString(locale === 'zh' ? 'zh-CN' : 'en-US')}
                </p>
              </div>
              <div className="flex items-center gap-3">
                <span className="text-xs text-slate-500">{Math.round(task.progress)}%</span>
                <span className={`shrink-0 rounded-full px-2.5 py-1 text-xs font-medium ${
                task.status === 'completed' ? 'bg-emerald-100 text-emerald-800' :
                task.status === 'failed' ? 'bg-red-100 text-red-800' :
                'bg-amber-100 text-amber-800'
              }`}>
                {task.status === 'completed' ? t('task.status.completed') :
                 task.status === 'failed' ? t('task.status.failed') : t('task.status.inProgress')}
              </span>
              </div>
            </div>
          </a>
        ))}
      </div>

      {totalPages > 1 && (
        <div className="flex items-center justify-center gap-2 pt-4">
          <button
            onClick={() => onPageChange(page - 1)}
            disabled={page <= 1}
            className="rounded-md border border-slate-300 bg-white px-3 py-1.5 text-sm text-slate-700 hover:bg-slate-50 disabled:opacity-50"
          >
            {t('common.previousPage')}
          </button>
          <span className="text-sm text-slate-600">
            {page} / {totalPages}
          </span>
          <button
            onClick={() => onPageChange(page + 1)}
            disabled={page >= totalPages}
            className="rounded-md border border-slate-300 bg-white px-3 py-1.5 text-sm text-slate-700 hover:bg-slate-50 disabled:opacity-50"
          >
            {t('common.nextPage')}
          </button>
        </div>
      )}
    </div>
  )
}
