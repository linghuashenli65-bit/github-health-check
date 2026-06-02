import type { Task } from '../types'

interface Props {
  tasks: Task[]
  page: number
  total: number
  perPage: number
  onPageChange: (page: number) => void
}

export default function HistoryList({ tasks, page, total, perPage, onPageChange }: Props) {
  const totalPages = Math.ceil(total / perPage)

  if (tasks.length === 0) {
    return (
      <div className="text-center py-12 text-gray-500">
        暂无分析记录
      </div>
    )
  }

  return (
    <div className="space-y-4">
      <div className="space-y-3">
        {tasks.map((task) => (
          <a
            key={task.id}
            href={`/tasks/${task.id}`}
            className="block bg-white border rounded-lg p-4 hover:shadow-md transition-shadow"
          >
            <div className="flex items-center justify-between">
              <div className="flex-1 min-w-0 mr-4">
                <p className="text-sm font-medium text-gray-900 truncate">
                  {task.repo_url}
                </p>
                <p className="text-xs text-gray-500 mt-1">
                  {new Date(task.created_at).toLocaleString('zh-CN')}
                </p>
              </div>
              <span className={`shrink-0 px-2.5 py-0.5 rounded-full text-xs font-medium ${
                task.status === 'completed' ? 'bg-green-100 text-green-800' :
                task.status === 'failed' ? 'bg-red-100 text-red-800' :
                'bg-blue-100 text-blue-800'
              }`}>
                {task.status === 'completed' ? '已完成' :
                 task.status === 'failed' ? '失败' : '分析中'}
              </span>
            </div>
          </a>
        ))}
      </div>

      {totalPages > 1 && (
        <div className="flex items-center justify-center gap-2 pt-4">
          <button
            onClick={() => onPageChange(page - 1)}
            disabled={page <= 1}
            className="px-3 py-1.5 text-sm border rounded-md disabled:opacity-50 hover:bg-gray-50"
          >
            上一页
          </button>
          <span className="text-sm text-gray-600">
            {page} / {totalPages}
          </span>
          <button
            onClick={() => onPageChange(page + 1)}
            disabled={page >= totalPages}
            className="px-3 py-1.5 text-sm border rounded-md disabled:opacity-50 hover:bg-gray-50"
          >
            下一页
          </button>
        </div>
      )}
    </div>
  )
}
