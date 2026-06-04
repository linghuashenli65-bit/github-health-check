import { useState } from 'react'
import { useT } from '../i18n/useT'
import { useLocale } from '../i18n/context'
import { useTaskList } from '../hooks/useTask'
import HistoryList from '../components/HistoryList'

const PER_PAGE = 20

export default function HistoryPage() {
  const { t } = useT()
  const { locale } = useLocale()
  const [page, setPage] = useState(1)
  const { data, isLoading, isError } = useTaskList(page)

  return (
    <div className="mx-auto max-w-4xl">
      <div className="mb-6 flex flex-col gap-2 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <h1 className="text-2xl font-semibold text-slate-950">{t('history.title')}</h1>
          <p className="mt-1 text-sm text-slate-500">
            {data ? `${data.total} ${locale === 'zh' ? '条记录' : 'records'}` : ''}
          </p>
        </div>
        <a href="/" className="rounded-md bg-slate-900 px-4 py-2 text-sm font-medium text-white hover:bg-slate-800">
          {t('home.start')}
        </a>
      </div>

      {isLoading && (
        <div className="py-12 text-center text-slate-500">{t('common.loading')}</div>
      )}

      {isError && (
        <div className="rounded-lg border border-red-200 bg-red-50 py-12 text-center">
          <p className="mb-4 text-red-700">{t('history.loadFailed')}</p>
          <button
            onClick={() => setPage(1)}
            className="text-sm font-medium text-red-700 hover:underline"
          >
            {t('common.retry')}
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
