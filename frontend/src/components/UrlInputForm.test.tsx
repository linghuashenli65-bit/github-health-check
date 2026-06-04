import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, it, expect, vi } from 'vitest'
import { I18nProvider } from '../i18n/context'
import UrlInputForm from './UrlInputForm'

function renderWithI18n(ui: React.ReactElement) {
  return render(<I18nProvider initialLocale="en">{ui}</I18nProvider>)
}

describe('UrlInputForm', () => {
  it('renders input and submit button', () => {
    renderWithI18n(<UrlInputForm onSubmit={() => {}} isLoading={false} />)
    expect(screen.getByLabelText('GitHub URL')).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Start Analysis' })).toBeInTheDocument()
  })

  it('shows error when submitting empty input', async () => {
    const user = userEvent.setup()
    renderWithI18n(<UrlInputForm onSubmit={() => {}} isLoading={false} />)
    await user.click(screen.getByRole('button', { name: 'Start Analysis' }))
    expect(screen.getByText('Please enter a GitHub repository URL')).toBeInTheDocument()
  })

  it('shows error for invalid github URL', async () => {
    const user = userEvent.setup()
    renderWithI18n(<UrlInputForm onSubmit={() => {}} isLoading={false} />)
    await user.type(screen.getByLabelText('GitHub URL'), 'not-a-url')
    await user.click(screen.getByRole('button', { name: 'Start Analysis' }))
    expect(screen.getByText(/please enter a valid github url/i)).toBeInTheDocument()
  })

  it('calls onSubmit with valid github URL', async () => {
    const onSubmit = vi.fn()
    const user = userEvent.setup()
    renderWithI18n(<UrlInputForm onSubmit={onSubmit} isLoading={false} />)
    await user.type(screen.getByLabelText('GitHub URL'), 'https://github.com/owner/repo')
    await user.click(screen.getByRole('button', { name: 'Start Analysis' }))
    expect(onSubmit).toHaveBeenCalledWith('https://github.com/owner/repo')
  })

  it('shows loading state', () => {
    renderWithI18n(<UrlInputForm onSubmit={() => {}} isLoading={true} />)
    expect(screen.getByRole('button', { name: /creating analysis task/i })).toBeDisabled()
  })

  it('clears error on input change', async () => {
    const user = userEvent.setup()
    renderWithI18n(<UrlInputForm onSubmit={() => {}} isLoading={false} />)
    await user.click(screen.getByRole('button', { name: 'Start Analysis' }))
    expect(screen.getByText('Please enter a GitHub repository URL')).toBeInTheDocument()
    await user.type(screen.getByLabelText('GitHub URL'), 'https://')
    expect(screen.queryByText('Please enter a GitHub repository URL')).not.toBeInTheDocument()
  })

  it('trims whitespace from URL', async () => {
    const onSubmit = vi.fn()
    const user = userEvent.setup()
    renderWithI18n(<UrlInputForm onSubmit={onSubmit} isLoading={false} />)
    await user.type(screen.getByLabelText('GitHub URL'), '  https://github.com/owner/repo  ')
    await user.click(screen.getByRole('button', { name: 'Start Analysis' }))
    expect(onSubmit).toHaveBeenCalledWith('https://github.com/owner/repo')
  })
})
