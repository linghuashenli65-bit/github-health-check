import { useParams, Link } from 'react-router-dom'
import { useTask } from '../hooks/useTask'
import { useRepository } from '../hooks/useRepository'
import { useAnalysis } from '../hooks/useAnalysis'
import { useScore } from '../hooks/useScore'
import { useAIReview } from '../hooks/useAIReview'
import { useReport } from '../hooks/useReport'
import { api } from '../services/api'
import type { Suggestion } from '../types'
import { useT } from '../i18n/useT'
import { MetricBar, StatCard, LanguageBar, Tag, CheckItem } from '../components/ReportComponents'
import ReportSuggestions from '../components/ReportSuggestions'

export default function ReportPage() {
  const { t } = useT()
  const { id } = useParams<{ id: string }>()
  const { data: task, isLoading: taskLoading, isError: taskError } = useTask(id)
  const { data: repo, isLoading: repoLoading, isError: repoError } = useRepository(id)
  const { data: analysis, isLoading: analysisLoading, isError: analysisError } = useAnalysis(id)
  const { data: score, isLoading: scoreLoading } = useScore(id)
  const { data: aiReview, isLoading: aiReviewLoading } = useAIReview(id)
  const { data: report } = useReport(id)

  const loading = taskLoading || repoLoading || analysisLoading || scoreLoading || aiReviewLoading
  const hasError = taskError || !task

  if (loading) {
    return (
      <div className="text-center py-12 text-gray-500">
        {t('common.loading')}
      </div>
    )
  }

  if (hasError) {
    return (
      <div className="text-center py-12">
        <h2 className="text-xl font-semibold text-gray-900 mb-2">{t('common.notFound')}</h2>
        <p className="text-gray-500 mb-4">{t('common.notFoundDesc')}</p>
        <Link to="/" className="text-blue-600 hover:underline">{t('common.backHome')}</Link>
      </div>
    )
  }

  const hasRepo = repo && !repoError
  const hasAnalysis = analysis && !analysisError
  const reportSuggestions = Array.isArray(report?.report_data?.suggestions)
    ? report.report_data.suggestions as Suggestion[]
    : []

  const maxMetric = hasRepo
    ? Math.max(repo.stars, repo.forks, repo.watchers, repo.open_issues, 1)
    : 1

  const repoAge = hasRepo && repo.repo_created_at
    ? Math.floor((Date.now() - new Date(repo.repo_created_at).getTime()) / (365.25 * 24 * 60 * 60 * 1000))
    : null

  const languages = hasAnalysis ? Object.entries(analysis.tech_stack.languages).sort((a, b) => b[1] - a[1]) : []
  const maxLangPct = languages.length > 0 ? Math.max(...languages.map(([, p]) => p)) : 100

  return (
    <div className="max-w-4xl mx-auto py-8 space-y-8">
      {/* Header */}
      <div>
        <div className="flex items-center justify-between mb-2">
          <Link to={`/tasks/${id}`} className="text-sm text-blue-600 hover:underline inline-block">
            &larr; {t('common.backToTask')}
          </Link>
          <div className="flex items-center gap-2">
            <a
              href={api.getReportDownloadUrl(id!)}
              download
              className="inline-flex items-center gap-1.5 px-3 py-2 bg-white text-gray-700 text-sm font-medium rounded-lg border border-gray-300 hover:bg-gray-50 transition-colors"
            >
              <span>HTML</span>
              <span className="text-lg">&#8595;</span>
            </a>
            <a
              href={api.getReportPdfDownloadUrl(id!)}
              download
              className="inline-flex items-center gap-1.5 px-3 py-2 bg-blue-600 text-white text-sm font-medium rounded-lg hover:bg-blue-700 transition-colors"
            >
              <span>PDF</span>
              <span className="text-lg">&#8595;</span>
            </a>
          </div>
        </div>
        <h1 className="text-2xl font-bold text-gray-900">
          {hasRepo ? repo.full_name : (task?.repo_url || '')}
        </h1>
        {hasRepo && repo.description && (
          <p className="text-gray-600 mt-1">{repo.description}</p>
        )}
      </div>

      {/* Repository Overview */}
      {hasRepo && (
        <>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <StatCard label="Stars" value={repo.stars.toLocaleString()} icon="\u2605" />
            <StatCard label="Forks" value={repo.forks.toLocaleString()} icon="\u2691" />
            <StatCard label="Watchers" value={repo.watchers.toLocaleString()} icon="\u{1F441}" />
            <StatCard label="Open Issues" value={repo.open_issues.toLocaleString()} icon="\u26A0" />
          </div>

          <div className="bg-white rounded-xl border border-gray-200 p-6">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">{t('report.repoDetails')}</h2>
            <div className="grid grid-cols-2 md:grid-cols-3 gap-4 text-sm">
              <div>
                <span className="text-gray-500">{t('report.defaultBranch')}</span>
                <p className="font-medium text-gray-900">{repo.default_branch}</p>
              </div>
              <div>
                <span className="text-gray-500">{t('report.language')}</span>
                <p className="font-medium text-gray-900">{repo.language || 'N/A'}</p>
              </div>
              <div>
                <span className="text-gray-500">{t('report.license')}</span>
                <p className="font-medium text-gray-900">{repo.license_name || t('report.noLicense')}</p>
              </div>
              {repoAge !== null && (
                <div>
                  <span className="text-gray-500">{t('report.repoAge')}</span>
                  <p className="font-medium text-gray-900">{repoAge} {t('report.years')}</p>
                </div>
              )}
              {repo.repo_created_at && (
                <div>
                  <span className="text-gray-500">{t('report.createdAt')}</span>
                  <p className="font-medium text-gray-900">
                    {new Date(repo.repo_created_at).toLocaleDateString()}
                  </p>
                </div>
              )}
              {repo.repo_updated_at && (
                <div>
                  <span className="text-gray-500">{t('report.updatedAt')}</span>
                  <p className="font-medium text-gray-900">
                    {new Date(repo.repo_updated_at).toLocaleDateString()}
                  </p>
                </div>
              )}
            </div>
          </div>

          <div className="bg-white rounded-xl border border-gray-200 p-6">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">{t('report.communityActivity')}</h2>
            <div className="space-y-3">
              <MetricBar label="Stars" value={repo.stars} max={maxMetric} color="#f59e0b" />
              <MetricBar label="Forks" value={repo.forks} max={maxMetric} color="#3b82f6" />
              <MetricBar label="Watchers" value={repo.watchers} max={maxMetric} color="#10b981" />
              <MetricBar label="Open Issues" value={repo.open_issues} max={maxMetric} color="#ef4444" />
            </div>
          </div>
        </>
      )}

      {/* Tech Stack Analysis */}
      {hasAnalysis && (
        <div className="bg-white rounded-xl border border-gray-200 p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">{t('report.techStack')}</h2>

          {/* Languages */}
          {languages.length > 0 && (
            <div className="mb-6">
              <h3 className="text-sm font-medium text-gray-700 mb-3">{t('report.languages')}</h3>
              <div className="space-y-2">
                {languages.map(([lang, pct]) => (
                  <LanguageBar key={lang} name={lang} percentage={pct} />
                ))}
              </div>
            </div>
          )}

          {/* Frameworks */}
          {analysis.tech_stack.frameworks.length > 0 && (
            <div className="mb-6">
              <h3 className="text-sm font-medium text-gray-700 mb-2">{t('report.frameworks')}</h3>
              <div className="flex flex-wrap gap-2">
                {analysis.tech_stack.frameworks.map((fw) => (
                  <Tag key={fw} label={fw} />
                ))}
              </div>
            </div>
          )}

          {/* Build Tools & Package Managers */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {analysis.tech_stack.build_tools.length > 0 && (
              <div>
                <h3 className="text-sm font-medium text-gray-700 mb-2">{t('report.buildTools')}</h3>
                <div className="flex flex-wrap gap-2">
                  {analysis.tech_stack.build_tools.map((tool) => (
                    <Tag key={tool} label={tool} />
                  ))}
                </div>
              </div>
            )}
            {analysis.tech_stack.package_managers.length > 0 && (
              <div>
                <h3 className="text-sm font-medium text-gray-700 mb-2">{t('report.packageManagers')}</h3>
                <div className="flex flex-wrap gap-2">
                  {analysis.tech_stack.package_managers.map((pm) => (
                    <Tag key={pm} label={pm} />
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Engineering Standards */}
      {hasAnalysis && (
        <div className="bg-white rounded-xl border border-gray-200 p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">{t('report.engineeringStandards')}</h2>

          <div className="grid grid-cols-2 md:grid-cols-3 gap-6">
            {/* Documentation */}
            <div>
              <h3 className="text-sm font-medium text-gray-700 mb-3">{t('report.documentation')}</h3>
              <div className="space-y-1.5">
                <CheckItem checked={analysis.engineering.has_readme} label="README" />
                <CheckItem checked={analysis.engineering.has_contributing} label="CONTRIBUTING" />
                <CheckItem checked={analysis.engineering.has_changelog} label="CHANGELOG" />
                <CheckItem checked={analysis.engineering.has_license} label="LICENSE" />
                <CheckItem checked={analysis.engineering.has_code_of_conduct} label="CODE_OF_CONDUCT" />
              </div>
            </div>

            {/* Testing */}
            <div>
              <h3 className="text-sm font-medium text-gray-700 mb-3">{t('report.testing')}</h3>
              <CheckItem checked={!!analysis.engineering.test_framework} label={t('report.testFramework')} />
              {analysis.engineering.test_framework && (
                <p className="text-xs text-gray-500 mt-1 ml-5">{analysis.engineering.test_framework}</p>
              )}
              <div className="mt-2">
                <CheckItem checked={!!analysis.engineering.test_coverage_tool} label={t('report.coverageTool')} />
              </div>
            </div>

            {/* CI/CD & Docker */}
            <div>
              <h3 className="text-sm font-medium text-gray-700 mb-3">CI/CD &amp; Docker</h3>
              <div className="space-y-1.5">
                {analysis.engineering.ci_cd.length > 0 ? (
                  analysis.engineering.ci_cd.map((ci) => (
                    <CheckItem key={ci} checked={true} label={ci} />
                  ))
                ) : (
                  <CheckItem checked={false} label="CI/CD" />
                )}
                <CheckItem checked={analysis.engineering.has_dockerfile} label="Dockerfile" />
                <CheckItem checked={analysis.engineering.has_docker_compose} label="Docker Compose" />
              </div>
            </div>
          </div>

          {/* Code Style */}
          {analysis.engineering.code_style.length > 0 && (
            <div className="mt-6 pt-4 border-t border-gray-100">
              <h3 className="text-sm font-medium text-gray-700 mb-2">{t('report.codeStyle')}</h3>
              <div className="flex flex-wrap gap-2">
                {analysis.engineering.code_style.map((tool) => (
                  <Tag key={tool} label={tool} />
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      {/* No analysis available */}
      {!hasAnalysis && !loading && !hasError && (
        <div className="bg-white rounded-xl border border-gray-200 p-6 text-center">
          <p className="text-gray-500">{t('report.noAnalysis')}</p>
          <Link to={`/tasks/${id}`} className="text-blue-600 hover:underline text-sm mt-2 inline-block">
            {t('report.viewTaskProgress')}
          </Link>
        </div>
      )}

      {/* Code Quality Analysis */}
      {hasAnalysis && analysis.code_quality && (
        <div className="bg-white rounded-xl border border-gray-200 p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">{t('report.codeQuality')}</h2>

          {/* Quality Score */}
          <div className="mb-6">
            <div className="flex items-center justify-between mb-2">
              <span className="text-sm font-medium text-gray-700">{t('report.qualityScore')}</span>
              <span className={`text-lg font-bold ${analysis.code_quality.overall_score >= 70 ? 'text-green-600' : analysis.code_quality.overall_score >= 40 ? 'text-yellow-600' : 'text-red-600'}`}>
                {analysis.code_quality.overall_score}/100
              </span>
            </div>
            <div className="w-full bg-gray-100 rounded-full h-3 overflow-hidden">
              <div
                className="h-full rounded-full transition-all duration-500"
                style={{
                  width: `${Math.min(analysis.code_quality.overall_score, 100)}%`,
                  backgroundColor: analysis.code_quality.overall_score >= 70 ? '#16a34a' : analysis.code_quality.overall_score >= 40 ? '#ca8a04' : '#dc2626',
                }}
              />
            </div>
          </div>

          {/* File Size Distribution */}
          {analysis.code_quality.file_sizes && (
            <div className="mb-6">
              <h3 className="text-sm font-medium text-gray-700 mb-3">{t('report.fileDistribution')}</h3>
              <div className="grid grid-cols-2 md:grid-cols-5 gap-3">
                <div className="bg-gray-50 rounded-lg p-3 text-center">
                  <p className="text-lg font-bold text-gray-900">{analysis.code_quality.file_sizes.small_files}</p>
                  <p className="text-xs text-gray-500">{t('report.smallFiles')}</p>
                </div>
                <div className="bg-gray-50 rounded-lg p-3 text-center">
                  <p className="text-lg font-bold text-gray-900">{analysis.code_quality.file_sizes.medium_files}</p>
                  <p className="text-xs text-gray-500">{t('report.mediumFiles')}</p>
                </div>
                <div className="bg-gray-50 rounded-lg p-3 text-center">
                  <p className="text-lg font-bold text-gray-900">{analysis.code_quality.file_sizes.large_files}</p>
                  <p className="text-xs text-gray-500">{t('report.largeFiles')}</p>
                </div>
                <div className="bg-gray-50 rounded-lg p-3 text-center">
                  <p className="text-lg font-bold text-yellow-600">{analysis.code_quality.file_sizes.very_large_files}</p>
                  <p className="text-xs text-gray-500">{t('report.veryLargeFiles')}</p>
                </div>
                <div className="bg-gray-50 rounded-lg p-3 text-center">
                  <p className="text-lg font-bold text-gray-900">{analysis.code_quality.file_sizes.total_files}</p>
                  <p className="text-xs text-gray-500">{t('report.totalFiles')}</p>
                </div>
              </div>
            </div>
          )}

          {/* Code Organization */}
          {analysis.code_quality.code_organization && (
            <div className="mb-6">
              <h3 className="text-sm font-medium text-gray-700 mb-3">{t('report.codeOrganization')}</h3>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-3 text-sm">
                <div>
                  <span className="text-gray-500">{t('report.directoryCount')}</span>
                  <p className="font-medium text-gray-900">{analysis.code_quality.code_organization.total_directories}</p>
                </div>
                <div>
                  <span className="text-gray-500">{t('report.maxDepth')}</span>
                  <p className="font-medium text-gray-900">{analysis.code_quality.code_organization.max_depth}</p>
                </div>
                <div>
                  <span className="text-gray-500">{t('report.avgDepth')}</span>
                  <p className="font-medium text-gray-900">{analysis.code_quality.code_organization.average_depth}</p>
                </div>
                <div>
                  <span className="text-gray-500">{t('report.testDirectories')}</span>
                  <p className="font-medium text-gray-900">{analysis.code_quality.code_organization.test_directory_count}</p>
                </div>
              </div>
              {analysis.code_quality.code_organization.crowded_directories.length > 0 && (
                <div className="mt-3">
                  <p className="text-xs text-yellow-600 mb-2">{t('report.crowdedDirs')}</p>
                  <div className="space-y-1">
                    {analysis.code_quality.code_organization.crowded_directories.map((d) => (
                      <div key={d.path} className="flex items-center gap-2 text-xs">
                        <span className="text-gray-600">{d.path}</span>
                        <span className="text-red-500">{d.file_count} files</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}

          {/* Technical Debt */}
          {analysis.code_quality.technical_debt && analysis.code_quality.technical_debt.total_count > 0 && (
            <div>
              <h3 className="text-sm font-medium text-gray-700 mb-3">
                {t('report.techDebt')}
                <span className="ml-2 text-xs text-yellow-600">({analysis.code_quality.technical_debt.total_count} {t('report.techDebtCount')})</span>
              </h3>

              {/* Pattern breakdown */}
              {analysis.code_quality.technical_debt.by_pattern && (
                <div className="flex flex-wrap gap-2 mb-3">
                  {Object.entries(analysis.code_quality.technical_debt.by_pattern).map(([pattern, count]) => (
                    <span key={pattern} className="inline-flex items-center gap-1 bg-yellow-50 text-yellow-700 text-xs px-2 py-1 rounded-full">
                      {pattern}
                      <span className="font-bold">{count}</span>
                    </span>
                  ))}
                </div>
              )}

              {/* Items list (first 10) */}
              <div className="space-y-1 max-h-48 overflow-y-auto">
                {analysis.code_quality.technical_debt.items.slice(0, 10).map((item, i) => (
                  <div key={i} className="text-xs text-gray-600 flex gap-2">
                    <span className="text-yellow-500 shrink-0">{item.pattern}</span>
                    <span className="text-gray-400 shrink-0">{item.file}:{item.line}</span>
                    <span className="truncate">{item.text}</span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      {/* AI Project Analysis */}
      {hasAnalysis && analysis.ai_analysis && analysis.ai_analysis.has_ai_components && (
        <div className="bg-white rounded-xl border border-gray-200 p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">{t('report.aiAnalysis')}</h2>

          {/* AI Readiness Score */}
          <div className="mb-6">
            <div className="flex items-center justify-between mb-2">
              <span className="text-sm font-medium text-gray-700">{t('report.aiReadiness')}</span>
              <span className={`text-lg font-bold ${analysis.ai_analysis.ai_readiness_score >= 60 ? 'text-purple-600' : analysis.ai_analysis.ai_readiness_score >= 30 ? 'text-yellow-600' : 'text-gray-500'}`}>
                {analysis.ai_analysis.ai_readiness_score}/100
              </span>
            </div>
            <div className="w-full bg-gray-100 rounded-full h-3 overflow-hidden">
              <div
                className="h-full rounded-full transition-all duration-500"
                style={{
                  width: `${Math.min(analysis.ai_analysis.ai_readiness_score, 100)}%`,
                  backgroundColor: analysis.ai_analysis.ai_readiness_score >= 60 ? '#9333ea' : analysis.ai_analysis.ai_readiness_score >= 30 ? '#ca8a04' : '#9ca3af',
                }}
              />
            </div>
          </div>

          {/* Capabilities */}
          {analysis.ai_analysis.capabilities.length > 0 && (
            <div className="mb-6">
              <h3 className="text-sm font-medium text-gray-700 mb-3">{t('report.aiCapabilities')}</h3>
              <div className="flex flex-wrap gap-2">
                {analysis.ai_analysis.capabilities.map((cap) => (
                  <span key={cap} className="inline-block bg-purple-50 text-purple-700 text-xs px-3 py-1.5 rounded-full font-medium">
                    {cap}
                  </span>
                ))}
              </div>
            </div>
          )}

          {/* Frameworks */}
          {analysis.ai_analysis.frameworks.length > 0 && (
            <div className="mb-6">
              <h3 className="text-sm font-medium text-gray-700 mb-3">{t('report.aiFrameworks')}</h3>
              <div className="grid grid-cols-2 md:grid-cols-3 gap-2">
                {analysis.ai_analysis.frameworks.map((fw, i) => (
                  <div key={i} className="bg-gray-50 rounded-lg p-2.5 text-sm">
                    <p className="font-medium text-gray-900">{fw.name}</p>
                    <p className="text-xs text-gray-500">{fw.category} {fw.version ? `(${fw.version})` : ''}</p>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Source Code Patterns */}
          {analysis.ai_analysis.source_patterns && analysis.ai_analysis.source_patterns.total_matches > 0 && (
            <div className="mb-6">
              <h3 className="text-sm font-medium text-gray-700 mb-3">
                {t('report.codePatterns')}
                <span className="ml-2 text-xs text-gray-500">({analysis.ai_analysis.source_patterns.total_matches} {t('report.matchCount')})</span>
              </h3>
              <div className="space-y-2">
                {Object.entries(analysis.ai_analysis.source_patterns.categories).map(([category, items]) =>
                  items.length > 0 && (
                    <div key={category}>
                      <p className="text-xs text-gray-500 mb-1 capitalize">{category.replace('_', ' ')}</p>
                      <div className="flex flex-wrap gap-1.5">
                        {items.map((item, i) => (
                          <span key={i} className="inline-block bg-blue-50 text-blue-700 text-xs px-2 py-0.5 rounded">
                            {item.pattern_name}
                          </span>
                        ))}
                      </div>
                    </div>
                  )
                )}
              </div>
            </div>
          )}

          {/* Model Files */}
          {analysis.ai_analysis.model_files && analysis.ai_analysis.model_files.count > 0 && (
            <div className="mb-6">
              <h3 className="text-sm font-medium text-gray-700 mb-2">{t('report.modelFiles')} ({analysis.ai_analysis.model_files.count})</h3>
              <div className="text-xs text-gray-500">
                {t('report.totalSize')} {(analysis.ai_analysis.model_files.total_size_bytes / 1024 / 1024).toFixed(1)} MB
              </div>
            </div>
          )}

          {/* Config Files */}
          {analysis.ai_analysis.ai_config && analysis.ai_analysis.ai_config.config_files.length > 0 && (
            <div>
              <h3 className="text-sm font-medium text-gray-700 mb-2">{t('report.aiConfig')}</h3>
              <div className="flex flex-wrap gap-2">
                {analysis.ai_analysis.ai_config.config_files.map((f) => (
                  <Tag key={f} label={f} />
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      {/* Score Summary */}
      {score && (
        <div className="bg-white rounded-xl border border-gray-200 p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">{t('report.overallScore')}</h2>

          {/* Overall Score */}
          <div className="mb-6">
            <div className="flex items-center justify-between mb-2">
              <span className="text-sm font-medium text-gray-700">{t('report.overallScore')}</span>
              <span className={`text-lg font-bold ${
                score.overall_score >= 70 ? 'text-green-600' :
                score.overall_score >= 50 ? 'text-yellow-600' :
                score.overall_score >= 30 ? 'text-orange-600' : 'text-red-600'
              }`}>
                {score.overall_score}/100
              </span>
            </div>
            <div className="w-full bg-gray-100 rounded-full h-4 overflow-hidden">
              <div
                className="h-full rounded-full transition-all duration-500"
                style={{
                  width: `${Math.min(score.overall_score, 100)}%`,
                  backgroundColor: score.overall_score >= 70 ? '#16a34a' : score.overall_score >= 50 ? '#ca8a04' : score.overall_score >= 30 ? '#ea580c' : '#dc2626',
                }}
              />
            </div>
          </div>

          {/* Maturity Level */}
          <div className="mb-6">
            <span className="text-sm text-gray-500">{t('report.maturityLevel')}</span>
            <p className="text-lg font-bold text-gray-900">
              {score.maturity_level === 'excellent' && t('maturity.excellent')}
              {score.maturity_level === 'advanced' && t('maturity.advanced')}
              {score.maturity_level === 'maturing' && t('maturity.maturing')}
              {score.maturity_level === 'developing' && t('maturity.developing')}
              {score.maturity_level === 'initial' && t('maturity.initial')}
            </p>
          </div>

          {/* Dimension Scores */}
          <h3 className="text-sm font-medium text-gray-700 mb-3">{t('report.dimensionScores')}</h3>
          <div className="space-y-3">
            {score.dimensions.map((dim) => (
              <div key={dim.name}>
                <div className="flex items-center justify-between mb-1">
                  <span className="text-sm text-gray-600">
                    {dim.name === 'community_activity' ? t('dimension.community_activity') :
                     dim.name === 'tech_stack' ? t('dimension.tech_stack') :
                     dim.name === 'engineering_standards' ? t('dimension.engineering_standards') :
                     dim.name === 'code_quality' ? t('dimension.code_quality') :
                     dim.name === 'security' ? t('dimension.security') :
                     dim.name === 'ai_readiness' ? t('dimension.ai_readiness') : dim.name}
                  </span>
                  <span className="text-sm font-semibold text-gray-900">{dim.score}</span>
                </div>
                <div className="w-full bg-gray-100 rounded-full h-2.5 overflow-hidden">
                  <div
                    className="h-full rounded-full transition-all duration-500"
                    style={{
                      width: `${Math.min(dim.score, 100)}%`,
                      backgroundColor: dim.score >= 70 ? '#16a34a' : dim.score >= 40 ? '#ca8a04' : '#ef4444',
                    }}
                  />
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Optimization Suggestions */}
      <ReportSuggestions suggestions={reportSuggestions} />

      {/* AI Review - Recruitment Evaluation */}
      {aiReview && aiReview.recruitment_evaluation && (
        <div className="bg-white rounded-xl border border-gray-200 p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">{t('report.recruitmentEval')}</h2>

          {/* Overall Recommendation */}
          <div className="mb-6 p-4 rounded-lg bg-gradient-to-r from-blue-50 to-indigo-50 border border-blue-100">
            <p className="text-sm text-blue-800 leading-relaxed">
              {aiReview.recruitment_evaluation.overall_recommendation}
            </p>
          </div>

          {/* Technical Summary */}
          <div className="mb-6">
            <h3 className="text-sm font-medium text-gray-700 mb-2">{t('report.technicalOverview')}</h3>
            <p className="text-sm text-gray-600 leading-relaxed">
              {aiReview.recruitment_evaluation.technical_summary}
            </p>
          </div>

          {/* Skill Scores */}
          {aiReview.recruitment_evaluation.skill_scores.length > 0 && (
            <div className="mb-6">
              <h3 className="text-sm font-medium text-gray-700 mb-3">{t('report.skillScores')}</h3>
              <div className="space-y-3">
                {aiReview.recruitment_evaluation.skill_scores.map((skill) => (
                  <div key={skill.skill}>
                    <div className="flex items-center justify-between mb-1">
                      <span className="text-sm text-gray-600">{skill.skill}</span>
                      <span className="text-sm font-semibold text-gray-900">{skill.score}/100</span>
                    </div>
                    <div className="w-full bg-gray-100 rounded-full h-2.5 overflow-hidden">
                      <div
                        className="h-full rounded-full transition-all duration-500"
                        style={{
                          width: `${Math.min(skill.score, 100)}%`,
                          backgroundColor: skill.score >= 70 ? '#16a34a' : skill.score >= 40 ? '#ca8a04' : '#ef4444',
                        }}
                      />
                    </div>
                    <p className="text-xs text-gray-400 mt-0.5">{skill.description}</p>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Strengths & Concerns */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
            {aiReview.recruitment_evaluation.strengths.length > 0 && (
              <div>
                <h3 className="text-sm font-medium text-green-700 mb-3">{t('report.strengths')}</h3>
                <ul className="space-y-1.5">
                  {aiReview.recruitment_evaluation.strengths.map((s, i) => (
                    <li key={i} className="flex items-start gap-2 text-sm">
                      <span className="text-green-500 mt-0.5">+</span>
                      <span className="text-gray-700">{s}</span>
                    </li>
                  ))}
                </ul>
              </div>
            )}
            {aiReview.recruitment_evaluation.concerns.length > 0 && (
              <div>
                <h3 className="text-sm font-medium text-red-700 mb-3">{t('report.concerns')}</h3>
                <ul className="space-y-1.5">
                  {aiReview.recruitment_evaluation.concerns.map((c, i) => (
                    <li key={i} className="flex items-start gap-2 text-sm">
                      <span className="text-red-500 mt-0.5">-</span>
                      <span className="text-gray-700">{c}</span>
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>

          {/* Role Fit & Recommended Roles */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
            {aiReview.recruitment_evaluation.role_fit.length > 0 && (
              <div>
                <h3 className="text-sm font-medium text-gray-700 mb-2">{t('report.roleFit')}</h3>
                <div className="space-y-1.5">
                  {aiReview.recruitment_evaluation.role_fit.map((fit, i) => (
                    <p key={i} className="text-sm text-gray-600 flex items-start gap-2">
                      <span className="text-blue-500 mt-0.5">&bull;</span>
                      {fit}
                    </p>
                  ))}
                </div>
              </div>
            )}
            {aiReview.recruitment_evaluation.recommended_roles.length > 0 && (
              <div>
                <h3 className="text-sm font-medium text-gray-700 mb-2">{t('report.recommendedRoles')}</h3>
                <div className="flex flex-wrap gap-2">
                  {aiReview.recruitment_evaluation.recommended_roles.map((role, i) => (
                    <span key={i} className="inline-block bg-indigo-50 text-indigo-700 text-xs px-3 py-1.5 rounded-full font-medium">
                      {role}
                    </span>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* AI Review - Interview Questions */}
      {aiReview && aiReview.interview_questions.length > 0 && (
        <div className="bg-white rounded-xl border border-gray-200 p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">{t('report.interviewQuestions')}</h2>
          <div className="space-y-4">
            {aiReview.interview_questions.map((q, i) => (
              <div key={i} className="border border-gray-100 rounded-lg p-4 hover:border-gray-200 transition-colors">
                <div className="flex items-start gap-3">
                  <span className="text-sm font-bold text-gray-400 mt-0.5">{i + 1}.</span>
                  <div className="flex-1">
                    <p className="text-sm text-gray-900 leading-relaxed">{q.question}</p>
                    <div className="flex flex-wrap gap-2 mt-2">
                      <span className="inline-block bg-gray-100 text-gray-600 text-xs px-2 py-0.5 rounded">
                        {q.category}
                      </span>
                      <span className={`inline-block text-xs px-2 py-0.5 rounded ${
                        q.difficulty === 'hard' ? 'bg-red-50 text-red-600' :
                        q.difficulty === 'medium' ? 'bg-yellow-50 text-yellow-600' :
                        'bg-green-50 text-green-600'
                      }`}>
                        {q.difficulty === 'hard' ? t('difficulty.hard') : q.difficulty === 'medium' ? t('difficulty.medium') : t('difficulty.easy')}
                      </span>
                      <span className="inline-block bg-blue-50 text-blue-600 text-xs px-2 py-0.5 rounded">
                        {q.relevance}
                      </span>
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Security Analysis */}
      {hasAnalysis && analysis.security && (
        <div className="bg-white rounded-xl border border-gray-200 p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">{t('report.security')}</h2>

          {/* Security Score */}
          <div className="mb-6">
            <div className="flex items-center justify-between mb-2">
              <span className="text-sm font-medium text-gray-700">{t('report.securityScore')}</span>
              <span className={`text-lg font-bold ${analysis.security.overall_score >= 80 ? 'text-green-600' : analysis.security.overall_score >= 50 ? 'text-yellow-600' : 'text-red-600'}`}>
                {analysis.security.overall_score}/100
              </span>
            </div>
            <div className="w-full bg-gray-100 rounded-full h-3 overflow-hidden">
              <div
                className="h-full rounded-full transition-all duration-500"
                style={{
                  width: `${Math.min(analysis.security.overall_score, 100)}%`,
                  backgroundColor: analysis.security.overall_score >= 80 ? '#16a34a' : analysis.security.overall_score >= 50 ? '#ca8a04' : '#dc2626',
                }}
              />
            </div>
          </div>

          {/* Summary Cards */}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mb-6">
            <div className="bg-red-50 rounded-lg p-3 text-center">
              <p className={`text-lg font-bold ${analysis.security.secrets_count > 0 ? 'text-red-600' : 'text-green-600'}`}>
                {analysis.security.secrets_count}
              </p>
              <p className="text-xs text-gray-500">{t('report.hardcodedSecrets')}</p>
            </div>
            <div className={`rounded-lg p-3 text-center ${analysis.security.dangerous_patterns && analysis.security.dangerous_patterns.total > 0 ? 'bg-red-50' : 'bg-green-50'}`}>
              <p className={`text-lg font-bold ${analysis.security.dangerous_patterns && analysis.security.dangerous_patterns.total > 0 ? 'text-red-600' : 'text-green-600'}`}>
                {analysis.security.dangerous_patterns?.total || 0}
              </p>
              <p className="text-xs text-gray-500">{t('report.dangerousPatterns')}</p>
            </div>
            <div className={`rounded-lg p-3 text-center ${analysis.security.dependency_issues_count > 0 ? 'bg-yellow-50' : 'bg-green-50'}`}>
              <p className={`text-lg font-bold ${analysis.security.dependency_issues_count > 0 ? 'text-yellow-600' : 'text-green-600'}`}>
                {analysis.security.dependency_issues_count}
              </p>
              <p className="text-xs text-gray-500">{t('report.dependencyVulns')}</p>
            </div>
            <div className={`rounded-lg p-3 text-center ${analysis.security.security_config?.has_security_config ? 'bg-green-50' : 'bg-gray-50'}`}>
              <p className={`text-lg font-bold ${analysis.security.security_config?.has_security_config ? 'text-green-600' : 'text-gray-400'}`}>
                {analysis.security.security_config?.has_security_config ? '\u2713' : '\u2717'}
              </p>
              <p className="text-xs text-gray-500">{t('report.securityConfig')}</p>
            </div>
          </div>

          {/* Dangerous Patterns */}
          {analysis.security.dangerous_patterns && analysis.security.dangerous_patterns.high_risk.length > 0 && (
            <div className="mb-6">
              <h3 className="text-sm font-medium text-red-700 mb-3">{t('report.highRisk')}</h3>
              <div className="space-y-2">
                {analysis.security.dangerous_patterns.high_risk.map((item, i) => (
                  <div key={i} className="flex items-start gap-2 text-sm bg-red-50 rounded-lg p-3">
                    <span className="text-red-500 mt-0.5">\u26A0</span>
                    <div>
                      <p className="font-medium text-red-800">{item.description}</p>
                      <p className="text-xs text-red-600 mt-0.5">
                        {item.file}:{item.line} - <code className="bg-red-100 px-1 rounded">{item.type}</code>
                      </p>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {analysis.security.dangerous_patterns && analysis.security.dangerous_patterns.medium_risk.length > 0 && (
            <div className="mb-6">
              <h3 className="text-sm font-medium text-yellow-700 mb-3">{t('report.mediumRisk')}</h3>
              <div className="space-y-1 max-h-40 overflow-y-auto">
                {analysis.security.dangerous_patterns.medium_risk.map((item, i) => (
                  <div key={i} className="flex items-start gap-2 text-xs bg-yellow-50 rounded p-2">
                    <span className="text-yellow-500 mt-0.5">\u26A0</span>
                    <div>
                      <p className="text-yellow-800">{item.description}</p>
                      <p className="text-yellow-600">{item.file}:{item.line}</p>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Dependency Issues */}
          {analysis.security.dependency_issues.length > 0 && (
            <div className="mb-6">
              <h3 className="text-sm font-medium text-gray-700 mb-3">{t('report.dependencyVulns')}</h3>
              <div className="space-y-2">
                {analysis.security.dependency_issues.map((dep, i) => (
                  <div key={i} className="flex items-center gap-3 text-sm bg-gray-50 rounded-lg p-3">
                    <span className={`px-2 py-0.5 rounded text-xs font-medium ${
                      dep.severity === 'high' ? 'bg-red-100 text-red-700' :
                      dep.severity === 'medium' ? 'bg-yellow-100 text-yellow-700' :
                      'bg-gray-200 text-gray-600'
                    }`}>
                      {dep.severity}
                    </span>
                    <div>
                      <p className="font-medium text-gray-900">{dep.package} <span className="text-gray-400">{dep.current_version}</span></p>
                      <p className="text-xs text-gray-500">{dep.vulnerability}</p>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Security Config */}
          {analysis.security.security_config && analysis.security.security_config.files_found.length > 0 && (
            <div>
              <h3 className="text-sm font-medium text-gray-700 mb-2">{t('report.securityConfig')}</h3>
              <div className="flex flex-wrap gap-2">
                {analysis.security.security_config.files_found.map((f) => (
                  <Tag key={f} label={f} />
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
