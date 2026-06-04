import { useNavigate } from 'react-router-dom'
import { useT } from '../i18n/useT'
import { useLocale } from '../i18n/context'
import UrlInputForm from '../components/UrlInputForm'
import { useCreateTask } from '../hooks/useTask'

export default function HomePage() {
  const { t } = useT()
  const { locale } = useLocale()
  const navigate = useNavigate()
  const createTask = useCreateTask()
  const signals = locale === 'zh'
    ? [
        { value: '6', label: '评分维度' },
        { value: 'AI', label: '招聘评估' },
        { value: 'PDF', label: '报告导出' },
      ]
    : [
        { value: '6', label: 'Score dimensions' },
        { value: 'AI', label: 'Hiring review' },
        { value: 'PDF', label: 'Export ready' },
      ]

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
    <div className="grid gap-6 lg:grid-cols-[minmax(0,1fr)_340px]">
      <section className="rounded-lg border border-slate-200 bg-white p-6 shadow-sm sm:p-8">
        <div className="mb-8 max-w-3xl">
          <p className="mb-3 text-sm font-medium uppercase tracking-wide text-emerald-700">
            {locale === 'zh' ? '仓库评估' : 'Repository assessment'}
          </p>
          <h1 className="text-3xl font-semibold text-slate-950 sm:text-4xl">
            {t('home.title')}
          </h1>
          <p className="mt-4 max-w-2xl text-base leading-7 text-slate-600">
            {t('home.subtitle')}
          </p>
        </div>
        <UrlInputForm
          onSubmit={handleSubmit}
          isLoading={createTask.isPending}
        />
        {createTask.isError && (
          <div className="mt-4 rounded-md border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
            {createTask.error?.message || t('common.createFailed')}
          </div>
        )}
      </section>

      <aside className="space-y-4">
        <div className="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
          <h2 className="text-sm font-semibold text-slate-900">
            {locale === 'zh' ? '分析范围' : 'Analysis profile'}
          </h2>
          <div className="mt-4 grid grid-cols-3 gap-3 lg:grid-cols-1">
            {signals.map((item) => (
              <div key={item.label} className="rounded-md border border-slate-200 bg-slate-50 p-3">
                <p className="text-lg font-semibold text-slate-950">{item.value}</p>
                <p className="mt-1 text-xs text-slate-500">{item.label}</p>
              </div>
            ))}
          </div>
        </div>
        <a
          href="/history"
          className="block rounded-lg border border-emerald-200 bg-emerald-50 p-5 text-sm font-medium text-emerald-900 hover:border-emerald-300 hover:bg-emerald-100"
        >
          {t('nav.history')}
          <span className="mt-1 block text-xs font-normal text-emerald-700">
            {locale === 'zh' ? '查看以往仓库体检结果' : 'Review previous repository checks'}
          </span>
        </a>
      </aside>
    </div>
  )
}
