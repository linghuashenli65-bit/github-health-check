import { useParams, useNavigate } from 'react-router-dom'
import { useTask, useRetryTask } from '../hooks/useTask'
import TaskStatusCard from '../components/TaskStatusCard'

export default function TaskDetailPage() {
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
      <div className="text-center py-12 text-gray-500">
        加载中...
      </div>
    )
  }

  if (isError || !task) {
    return (
      <div className="text-center py-12">
        <h2 className="text-xl font-semibold text-gray-900 mb-2">任务不存在</h2>
        <p className="text-gray-500 mb-4">请检查任务 ID 是否正确</p>
        <a href="/" className="text-blue-600 hover:underline">返回首页</a>
      </div>
    )
  }

  return (
    <div className="max-w-2xl mx-auto py-8 space-y-6">
      <h1 className="text-2xl font-bold text-gray-900">分析任务详情</h1>
      <TaskStatusCard
        task={task}
        onRetry={handleRetry}
        isRetrying={retryTask.isPending}
      />
      {task.previous_task_id && (
        <p className="text-sm text-gray-500 text-center">
          这是重新分析的任务。
          <a
            href={`/tasks/${task.previous_task_id}`}
            className="text-blue-600 hover:underline ml-1"
          >
            查看原始任务
          </a>
        </p>
      )}
    </div>
  )
}
