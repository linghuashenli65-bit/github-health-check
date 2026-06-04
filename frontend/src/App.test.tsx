import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { describe, it, expect } from 'vitest'
import { I18nProvider } from './i18n/context'
import App from './App'

function renderApp(initialEntries = ['/']) {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  })
  return render(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter initialEntries={initialEntries}>
        <I18nProvider>
          <App />
        </I18nProvider>
      </MemoryRouter>
    </QueryClientProvider>,
  )
}

describe('App', () => {
  it('renders the header', () => {
    renderApp()
    expect(screen.getByText('GitHub Health Check')).toBeInTheDocument()
  })

  it('renders navigation links', () => {
    renderApp()
    expect(screen.getByText('首页')).toBeInTheDocument()
    expect(screen.getByText('历史记录')).toBeInTheDocument()
  })

  it('renders home page content at root', () => {
    renderApp()
    expect(screen.getByText('GitHub 仓库健康体检')).toBeInTheDocument()
  })

  it('renders history page at /history', () => {
    renderApp(['/history'])
    expect(screen.getByRole('heading', { name: '历史记录' })).toBeInTheDocument()
  })
})
