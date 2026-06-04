import { useCallback, useMemo } from 'react'
import translations, { type TranslationKey } from './translations'
import { useLocale } from './context'

export function useT() {
  const { locale } = useLocale()

  const t = useCallback(
    (key: TranslationKey): string => {
      return translations[locale][key] ?? key
    },
    [locale],
  )

  return useMemo(() => ({ t, locale }), [t, locale])
}
