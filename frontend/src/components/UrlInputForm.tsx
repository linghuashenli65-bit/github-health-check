import { useState } from 'react'

interface Props {
  onSubmit: (url: string) => void
  isLoading: boolean
}

const GITHUB_URL_REGEX = /^https?:\/\/github\.com\/[^/]+\/[^/]+/

export default function UrlInputForm({ onSubmit, isLoading }: Props) {
  const [url, setUrl] = useState('')
  const [error, setError] = useState<string | null>(null)

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    setError(null)

    if (!url.trim()) {
      setError('请输入 GitHub 仓库地址')
      return
    }

    if (!GITHUB_URL_REGEX.test(url.trim())) {
      setError('请输入有效的 GitHub 仓库地址，例如：https://github.com/owner/repo')
      return
    }

    onSubmit(url.trim())
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div>
        <label htmlFor="repo-url" className="block text-sm font-medium text-gray-700 mb-1">
          GitHub 仓库地址
        </label>
        <input
          id="repo-url"
          type="text"
          value={url}
          onChange={(e) => { setUrl(e.target.value); setError(null) }}
          placeholder="https://github.com/owner/repo"
          className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none text-base"
          disabled={isLoading}
        />
        {error && (
          <p className="mt-2 text-sm text-red-600">{error}</p>
        )}
      </div>
      <button
        type="submit"
        disabled={isLoading}
        className="w-full bg-blue-600 text-white py-3 px-6 rounded-lg font-medium hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
      >
        {isLoading ? '正在创建分析任务...' : '开始体检'}
      </button>
    </form>
  )
}
