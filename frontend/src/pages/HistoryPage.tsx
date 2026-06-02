import { useState } from 'react'
import { useTaskList } from '../hooks/useTask'
import HistoryList from '../components/HistoryList'

const PER_PAGE = 20

export default function HistoryPage() {
  const [page, setPage] = useState(1)
  const { data, isLoading, isError } = useTaskList(page)

  return (
    <div className="max-w-2xl mx-auto py-8">
      <h1 className="text-2xl font-bold text-gray-900 mb-6">历史记录</h1>

      {isLoading && (
        <div className="text-center py-12 text-gray-500">加载中...</div>
      )}

      {isError && (
        <div className="text-center py-12">
          <p className="text-red-600 mb-4">加载失败</p>
          <button
            onClick={() => setPage(1)}
            className="text-blue-600 hover:underline"
          >
            重试
          </button>
        </div>
      )}

      {data && (
        <HistoryList
          tasks={data.items}
          page={page}
          total={data.total}
          perPage={PER_PAGE}
          onPageChange={setPage}
        />
      )}
    </div>
  )
}
