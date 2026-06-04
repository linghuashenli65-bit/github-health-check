export function MetricBar({ label, value, max, color }: { label: string; value: number; max: number; color: string }) {
  const pct = max > 0 ? Math.round((value / max) * 100) : 0
  return (
    <div className="flex items-center gap-3">
      <span className="text-sm text-gray-600 w-24 shrink-0">{label}</span>
      <div className="flex-1 bg-gray-100 rounded-full h-4 overflow-hidden">
        <div
          className="h-full rounded-full transition-all duration-500"
          style={{ width: `${Math.min(pct, 100)}%`, backgroundColor: color }}
        />
      </div>
      <span className="text-sm font-semibold text-gray-900 w-16 text-right">{value.toLocaleString()}</span>
    </div>
  )
}

export function StatCard({ label, value, icon }: { label: string; value: string | number; icon: string }) {
  return (
    <div className="bg-white rounded-xl border border-gray-200 p-4 flex items-center gap-3">
      <span className="text-2xl">{icon}</span>
      <div>
        <p className="text-xs text-gray-500 uppercase tracking-wide">{label}</p>
        <p className="text-lg font-bold text-gray-900">{value}</p>
      </div>
    </div>
  )
}

export function LanguageBar({ name, percentage }: { name: string; percentage: number }) {
  return (
    <div className="flex items-center gap-2">
      <span className="text-sm text-gray-700 w-28 shrink-0">{name}</span>
      <div className="flex-1 bg-gray-100 rounded-full h-3 overflow-hidden">
        <div
          className="h-full rounded-full bg-blue-500"
          style={{ width: `${Math.min(percentage, 100)}%` }}
        />
      </div>
      <span className="text-xs text-gray-500 w-10 text-right">{percentage}%</span>
    </div>
  )
}

export function Tag({ label }: { label: string }) {
  return (
    <span className="inline-block bg-gray-100 text-gray-700 text-xs px-2.5 py-1 rounded-full">
      {label}
    </span>
  )
}

export function CheckItem({ checked, label }: { checked: boolean; label: string }) {
  return (
    <div className="flex items-center gap-2 text-sm">
      <span className={`${checked ? 'text-green-600' : 'text-red-400'}`}>
        {checked ? '\u2713' : '\u2717'}
      </span>
      <span className={checked ? 'text-gray-900' : 'text-gray-400'}>{label}</span>
    </div>
  )
}
