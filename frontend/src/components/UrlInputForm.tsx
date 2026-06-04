import { useState } from 'react'
import { useT } from '../i18n/useT'

interface Props {
  onSubmit: (url: string) => void
  isLoading: boolean
}

const GITHUB_URL_REGEX = /^https?:\/\/github\.com\/[^/]+\/[^/]+/

export default function UrlInputForm({ onSubmit, isLoading }: Props) {
  const { t } = useT()
  const [url, setUrl] = useState('')
  const [error, setError] = useState<string | null>(null)

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    setError(null)

    if (!url.trim()) {
      setError(t('input.emptyError'))
      return
    }

    if (!GITHUB_URL_REGEX.test(url.trim())) {
      setError(t('input.invalidError'))
      return
    }

    onSubmit(url.trim())
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div>
        <label htmlFor="repo-url" className="mb-2 block text-sm font-medium text-slate-700">
          GitHub URL
        </label>
        <div className="flex flex-col gap-3 sm:flex-row">
          <input
            id="repo-url"
            type="text"
            value={url}
            onChange={(e) => { setUrl(e.target.value); setError(null) }}
            placeholder={t('input.placeholder')}
            className="min-h-12 flex-1 rounded-md border border-slate-300 bg-white px-4 py-3 text-base text-slate-950 outline-none transition focus:border-emerald-500 focus:ring-3 focus:ring-emerald-100"
            disabled={isLoading}
          />
          <button
            type="submit"
            disabled={isLoading}
            className="min-h-12 rounded-md bg-emerald-600 px-6 py-3 text-sm font-semibold text-white transition hover:bg-emerald-700 disabled:cursor-not-allowed disabled:opacity-60 sm:w-56"
          >
            {isLoading ? t('input.submittingBtn') : t('input.submitBtn')}
          </button>
        </div>
        {error && (
          <p className="mt-2 text-sm text-red-600">{error}</p>
        )}
      </div>
    </form>
  )
}
