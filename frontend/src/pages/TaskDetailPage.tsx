import { useParams, useNavigate } from 'react-router-dom'
import { useT } from '../i18n/useT'
import { useTask, useRetryTask } from '../hooks/useTask'
import TaskStatusCard from '../components/TaskStatusCard'

export default function TaskDetailPage() {
  const { t } = useT()
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const { data: task, isLoading, isError } = useTask(id)
  const retryTask = useRetryTask()

  const handleRetry = () => {
    if (!task) return
    retryTask.mutate(task.id, {
      onSuccess: (newTask) => {
        navigate(`/tasks/${newTask.id}`)
      },
    })
  }

  if (isLoading) {
    return (
      <div className="py-12 text-center text-slate-500">
        {t('common.loading')}
      </div>
    )
  }

  if (isError || !task) {
    return (
      <div className="rounded-lg border border-slate-200 bg-white py-12 text-center shadow-sm">
        <h2 className="mb-2 text-xl font-semibold text-slate-950">{t('task.notFound')}</h2>
        <p className="mb-4 text-slate-500">{t('task.notFoundDesc')}</p>
        <a href="/" className="text-sm font-medium text-emerald-700 hover:underline">{t('common.backHome')}</a>
      </div>
    )
  }

  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-semibold text-slate-950">{t('task.detail')}</h1>
          <p className="mt-1 truncate text-sm text-slate-500">{task.repo_url}</p>
        </div>
        {task.status === 'completed' && (
          <a
            href={`/tasks/${task.id}/report`}
            className="inline-flex min-h-10 items-center justify-center rounded-md bg-emerald-600 px-5 py-2 text-sm font-semibold text-white transition hover:bg-emerald-700"
          >
            {t('task.viewReport')}
          </a>
        )}
      </div>
      <TaskStatusCard
        task={task}
        onRetry={handleRetry}
        isRetrying={retryTask.isPending}
      />
      {task.previous_task_id && (
        <p className="text-center text-sm text-slate-500">
          {t('common.thisIsRetry')}
          <a
            href={`/tasks/${task.previous_task_id}`}
            className="ml-1 text-emerald-700 hover:underline"
          >
            {t('common.viewOriginal')}
          </a>
        </p>
      )}
    </div>
  )
}
