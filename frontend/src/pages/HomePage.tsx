import { useNavigate } from 'react-router-dom'
import UrlInputForm from '../components/UrlInputForm'
import { useCreateTask } from '../hooks/useTask'

export default function HomePage() {
  const navigate = useNavigate()
  const createTask = useCreateTask()

  const handleSubmit = (url: string) => {
    createTask.mutate(
      { repo_url: url },
      {
        onSuccess: (task) => {
          navigate(`/tasks/${task.id}`)
        },
      },
    )
  }

  return (
    <div className="max-w-2xl mx-auto text-center py-12">
      <h1 className="text-4xl font-bold text-gray-900 mb-4">
        GitHub 仓库健康体检
      </h1>
      <p className="text-lg text-gray-600 mb-8">
        输入 GitHub 仓库地址，一键分析项目质量、工程成熟度、社区活跃度
      </p>
      <div className="bg-white rounded-xl shadow-sm border p-6">
        <UrlInputForm
          onSubmit={handleSubmit}
          isLoading={createTask.isPending}
        />
      </div>
      {createTask.isError && (
        <div className="mt-4 p-4 bg-red-50 border border-red-200 rounded-lg text-red-700 text-sm">
          {createTask.error?.message || '创建任务失败，请稍后重试'}
        </div>
      )}
    </div>
  )
}
