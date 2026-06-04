export type Locale = 'zh' | 'en'

export type TranslationKey =
  | 'nav.home'
  | 'nav.history'
  | 'home.title'
  | 'home.subtitle'
  | 'home.start'
  | 'home.loading'
  | 'common.loading'
  | 'common.error'
  | 'common.retry'
  | 'common.backHome'
  | 'common.backToTask'
  | 'common.notFound'
  | 'common.notFoundDesc'
  | 'common.thisIsRetry'
  | 'common.viewOriginal'
  | 'task.detail'
  | 'task.viewReport'
  | 'task.notFound'
  | 'task.notFoundDesc'
  | 'history.title'
  | 'history.loadFailed'
  | 'report.title'
  | 'report.repoOverview'
  | 'report.repoDetails'
  | 'report.defaultBranch'
  | 'report.language'
  | 'report.license'
  | 'report.repoAge'
  | 'report.createdAt'
  | 'report.updatedAt'
  | 'report.communityActivity'
  | 'report.techStack'
  | 'report.languages'
  | 'report.frameworks'
  | 'report.buildTools'
  | 'report.packageManagers'
  | 'report.engineeringStandards'
  | 'report.documentation'
  | 'report.testing'
  | 'report.testFramework'
  | 'report.coverageTool'
  | 'report.codeStyle'
  | 'report.codeQuality'
  | 'report.qualityScore'
  | 'report.fileDistribution'
  | 'report.smallFiles'
  | 'report.mediumFiles'
  | 'report.largeFiles'
  | 'report.veryLargeFiles'
  | 'report.totalFiles'
  | 'report.codeOrganization'
  | 'report.directoryCount'
  | 'report.maxDepth'
  | 'report.avgDepth'
  | 'report.testDirectories'
  | 'report.crowdedDirs'
  | 'report.techDebt'
  | 'report.techDebtCount'
  | 'report.security'
  | 'report.securityScore'
  | 'report.hardcodedSecrets'
  | 'report.dangerousPatterns'
  | 'report.dependencyVulns'
  | 'report.securityConfig'
  | 'report.highRisk'
  | 'report.mediumRisk'
  | 'report.highRiskItems'
  | 'report.severity'
  | 'report.noAnalysis'
  | 'report.viewTaskProgress'
  | 'report.aiAnalysis'
  | 'report.aiReadiness'
  | 'report.aiCapabilities'
  | 'report.aiFrameworks'
  | 'report.codePatterns'
  | 'report.modelFiles'
  | 'report.aiConfig'
  | 'report.overallScore'
  | 'report.maturityLevel'
  | 'report.dimensionScores'
  | 'report.suggestions'
  | 'report.suggestionsImpact'
  | 'report.recruitmentEval'
  | 'report.technicalOverview'
  | 'report.skillScores'
  | 'report.strengths'
  | 'report.concerns'
  | 'report.roleFit'
  | 'report.recommendedRoles'
  | 'report.interviewQuestions'
  | 'report.noLicense'
  | 'report.years'
  | 'maturity.excellent'
  | 'maturity.advanced'
  | 'maturity.maturing'
  | 'maturity.developing'
  | 'maturity.initial'
  | 'priority.critical'
  | 'priority.high'
  | 'priority.medium'
  | 'priority.low'
  | 'difficulty.hard'
  | 'difficulty.medium'
  | 'difficulty.easy'
  | 'input.placeholder'
  | 'input.emptyError'
  | 'input.invalidError'
  | 'input.submitBtn'
  | 'input.submittingBtn'
  | 'dimension.community_activity'
  | 'dimension.tech_stack'
  | 'dimension.engineering_standards'
  | 'dimension.code_quality'
  | 'dimension.security'
  | 'dimension.ai_readiness'
  | 'report.matchCount'
  | 'report.totalSize'
  | 'common.noRecords'
  | 'common.previousPage'
  | 'common.nextPage'
  | 'common.errorInfo'
  | 'common.retrying'
  | 'common.retryBtn'
  | 'common.createFailed'
  | 'common.viewReportComingSoon'
  | 'task.status.completed'
  | 'task.status.failed'
  | 'task.status.inProgress'
  | 'status.pending'
  | 'status.fetching'
  | 'status.analyzing'
  | 'status.ai_reviewing'
  | 'status.scoring'
  | 'status.reporting'
  | 'status.completed'
  | 'status.failed'

const translations: Record<Locale, Record<TranslationKey, string>> = {
  zh: {
    'nav.home': '首页',
    'nav.history': '历史记录',
    'home.title': 'GitHub 仓库健康体检',
    'home.subtitle': '输入仓库地址，快速生成代码质量、工程成熟度、安全风险和招聘视角报告',
    'home.start': '开始体检',
    'home.loading': '正在创建分析任务...',
    'common.loading': '加载中...',
    'common.error': '加载失败',
    'common.retry': '重试',
    'common.backHome': '返回首页',
    'common.backToTask': '返回任务',
    'common.notFound': '任务不存在',
    'common.notFoundDesc': '请检查任务 ID 是否正确',
    'common.thisIsRetry': '这是重新分析的任务。',
    'common.viewOriginal': '查看原始任务',
    'task.detail': '分析任务详情',
    'task.viewReport': '查看分析报告',
    'task.notFound': '任务不存在',
    'task.notFoundDesc': '请检查任务 ID 是否正确',
    'history.title': '历史记录',
    'history.loadFailed': '加载失败',
    'report.title': 'GitHub Health Check 报告',
    'report.repoOverview': '仓库概览',
    'report.repoDetails': '仓库详情',
    'report.defaultBranch': '默认分支',
    'report.language': '编程语言',
    'report.license': '许可证',
    'report.repoAge': '仓库年龄',
    'report.createdAt': '创建时间',
    'report.updatedAt': '最近更新',
    'report.communityActivity': '社区活跃度',
    'report.techStack': '技术栈分析',
    'report.languages': '编程语言',
    'report.frameworks': '框架',
    'report.buildTools': '构建工具',
    'report.packageManagers': '包管理器',
    'report.engineeringStandards': '工程规范',
    'report.documentation': '文档',
    'report.testing': '测试',
    'report.testFramework': '测试框架',
    'report.coverageTool': '覆盖率工具',
    'report.codeStyle': '代码风格工具',
    'report.codeQuality': '代码质量分析',
    'report.qualityScore': '质量评分',
    'report.fileDistribution': '文件大小分布',
    'report.smallFiles': '小文件',
    'report.mediumFiles': '中型文件',
    'report.largeFiles': '大型文件',
    'report.veryLargeFiles': '超大文件',
    'report.totalFiles': '文件总数',
    'report.codeOrganization': '代码组织',
    'report.directoryCount': '目录数',
    'report.maxDepth': '最大深度',
    'report.avgDepth': '平均深度',
    'report.testDirectories': '测试目录',
    'report.crowdedDirs': '以下目录文件较多，建议考虑拆分：',
    'report.techDebt': '技术债务',
    'report.techDebtCount': '处',
    'report.security': '安全分析',
    'report.securityScore': '安全评分',
    'report.hardcodedSecrets': '硬编码密钥',
    'report.dangerousPatterns': '危险模式',
    'report.dependencyVulns': '依赖漏洞',
    'report.securityConfig': '安全配置',
    'report.highRisk': '高风险问题',
    'report.mediumRisk': '中风险问题',
    'report.highRiskItems': '高风险项目',
    'report.severity': '严重性',
    'report.noAnalysis': '分析数据暂不可用，任务可能尚未完成分析阶段。',
    'report.viewTaskProgress': '查看任务进度',
    'report.aiAnalysis': 'AI 项目分析',
    'report.aiReadiness': 'AI 成熟度评分',
    'report.aiCapabilities': 'AI 能力',
    'report.aiFrameworks': 'AI 框架与工具',
    'report.codePatterns': '代码模式',
    'report.modelFiles': '模型文件',
    'report.aiConfig': 'AI 配置文件',
    'report.overallScore': '综合评分',
    'report.maturityLevel': '成熟度等级',
    'report.dimensionScores': '维度评分',
    'report.suggestions': '优化建议',
    'report.suggestionsImpact': '预期效果',
    'report.recruitmentEval': '招聘评估',
    'report.technicalOverview': '技术概览',
    'report.skillScores': '技能评分',
    'report.strengths': '优势',
    'report.concerns': '关注点',
    'report.roleFit': '岗位适配',
    'report.recommendedRoles': '推荐岗位',
    'report.interviewQuestions': '面试问题',
    'report.noLicense': '无',
    'report.years': '年',
    'maturity.excellent': '卓越',
    'maturity.advanced': '先进',
    'maturity.maturing': '趋于成熟',
    'maturity.developing': '发展中',
    'maturity.initial': '初始',
    'priority.critical': '紧急',
    'priority.high': '高优先级',
    'priority.medium': '中等',
    'priority.low': '低优先级',
    'difficulty.hard': '困难',
    'difficulty.medium': '中等',
    'difficulty.easy': '简单',
    'input.placeholder': 'https://github.com/owner/repo',
    'input.emptyError': '请输入 GitHub 仓库地址',
    'input.invalidError': '请输入有效的 GitHub 仓库地址，例如：https://github.com/owner/repo',
    'input.submitBtn': '开始分析',
    'input.submittingBtn': '正在创建分析任务...',
    'dimension.community_activity': '社区活跃度',
    'dimension.tech_stack': '技术栈',
    'dimension.engineering_standards': '工程规范',
    'dimension.code_quality': '代码质量',
    'dimension.security': '安全性',
    'dimension.ai_readiness': 'AI 就绪度',
    'report.matchCount': '处匹配',
    'report.totalSize': '总计',
    'common.noRecords': '暂无分析记录',
    'common.previousPage': '上一页',
    'common.nextPage': '下一页',
    'common.errorInfo': '错误信息：',
    'common.retrying': '正在重新分析...',
    'common.retryBtn': '重新分析',
    'common.createFailed': '创建任务失败，请稍后重试',
    'common.viewReportComingSoon': '分析完成，报告功能即将上线',
    'task.status.completed': '已完成',
    'task.status.failed': '失败',
    'task.status.inProgress': '分析中',
    'status.pending': '等待中',
    'status.fetching': '获取仓库信息',
    'status.analyzing': '分析代码',
    'status.ai_reviewing': 'AI 评审',
    'status.scoring': '计算评分',
    'status.reporting': '生成报告',
    'status.completed': '分析完成',
    'status.failed': '分析失败',
  },
  en: {
    'nav.home': 'Home',
    'nav.history': 'History',
    'home.title': 'GitHub Repository Health Check',
    'home.subtitle': 'Enter a repository URL to generate code quality, engineering maturity, security, and hiring-review reports',
    'home.start': 'Start Analysis',
    'home.loading': 'Creating analysis task...',
    'common.loading': 'Loading...',
    'common.error': 'Load failed',
    'common.retry': 'Retry',
    'common.backHome': 'Back to Home',
    'common.backToTask': 'Back to Task',
    'common.notFound': 'Task not found',
    'common.notFoundDesc': 'Please check the task ID',
    'common.thisIsRetry': 'This is a re-analysis task.',
    'common.viewOriginal': 'View original task',
    'task.detail': 'Analysis Task Details',
    'task.viewReport': 'View Report',
    'task.notFound': 'Task not found',
    'task.notFoundDesc': 'Please check the task ID',
    'history.title': 'Analysis History',
    'history.loadFailed': 'Failed to load',
    'report.title': 'GitHub Health Check Report',
    'report.repoOverview': 'Repository Overview',
    'report.repoDetails': 'Repository Details',
    'report.defaultBranch': 'Default Branch',
    'report.language': 'Language',
    'report.license': 'License',
    'report.repoAge': 'Repository Age',
    'report.createdAt': 'Created',
    'report.updatedAt': 'Updated',
    'report.communityActivity': 'Community Activity',
    'report.techStack': 'Tech Stack',
    'report.languages': 'Languages',
    'report.frameworks': 'Frameworks',
    'report.buildTools': 'Build Tools',
    'report.packageManagers': 'Package Managers',
    'report.engineeringStandards': 'Engineering Standards',
    'report.documentation': 'Documentation',
    'report.testing': 'Testing',
    'report.testFramework': 'Test Framework',
    'report.coverageTool': 'Coverage Tool',
    'report.codeStyle': 'Code Style Tools',
    'report.codeQuality': 'Code Quality',
    'report.qualityScore': 'Quality Score',
    'report.fileDistribution': 'File Size Distribution',
    'report.smallFiles': 'Small',
    'report.mediumFiles': 'Medium',
    'report.largeFiles': 'Large',
    'report.veryLargeFiles': 'Very Large',
    'report.totalFiles': 'Total Files',
    'report.codeOrganization': 'Code Organization',
    'report.directoryCount': 'Directories',
    'report.maxDepth': 'Max Depth',
    'report.avgDepth': 'Avg Depth',
    'report.testDirectories': 'Test Dirs',
    'report.crowdedDirs': 'The following directories have many files, consider splitting:',
    'report.techDebt': 'Technical Debt',
    'report.techDebtCount': 'items',
    'report.security': 'Security Analysis',
    'report.securityScore': 'Security Score',
    'report.hardcodedSecrets': 'Hardcoded Secrets',
    'report.dangerousPatterns': 'Dangerous Patterns',
    'report.dependencyVulns': 'Dependency Vulns',
    'report.securityConfig': 'Security Config',
    'report.highRisk': 'High Risk Issues',
    'report.mediumRisk': 'Medium Risk Issues',
    'report.highRiskItems': 'High Risk Items',
    'report.severity': 'Severity',
    'report.noAnalysis': 'Analysis data is not available yet. The task may still be in progress.',
    'report.viewTaskProgress': 'View task progress',
    'report.aiAnalysis': 'AI Project Analysis',
    'report.aiReadiness': 'AI Readiness Score',
    'report.aiCapabilities': 'AI Capabilities',
    'report.aiFrameworks': 'AI Frameworks & Tools',
    'report.codePatterns': 'Code Patterns',
    'report.modelFiles': 'Model Files',
    'report.aiConfig': 'AI Config Files',
    'report.overallScore': 'Overall Score',
    'report.maturityLevel': 'Maturity Level',
    'report.dimensionScores': 'Dimension Scores',
    'report.suggestions': 'Optimization Suggestions',
    'report.suggestionsImpact': 'Expected Impact',
    'report.recruitmentEval': 'Recruitment Evaluation',
    'report.technicalOverview': 'Technical Overview',
    'report.skillScores': 'Skill Scores',
    'report.strengths': 'Strengths',
    'report.concerns': 'Concerns',
    'report.roleFit': 'Role Fit',
    'report.recommendedRoles': 'Recommended Roles',
    'report.interviewQuestions': 'Interview Questions',
    'report.noLicense': 'None',
    'report.years': 'years',
    'maturity.excellent': 'Excellent',
    'maturity.advanced': 'Advanced',
    'maturity.maturing': 'Maturing',
    'maturity.developing': 'Developing',
    'maturity.initial': 'Initial',
    'priority.critical': 'Critical',
    'priority.high': 'High Priority',
    'priority.medium': 'Medium',
    'priority.low': 'Low Priority',
    'difficulty.hard': 'Hard',
    'difficulty.medium': 'Medium',
    'difficulty.easy': 'Easy',
    'input.placeholder': 'https://github.com/owner/repo',
    'input.emptyError': 'Please enter a GitHub repository URL',
    'input.invalidError': 'Please enter a valid GitHub URL, e.g. https://github.com/owner/repo',
    'input.submitBtn': 'Start Analysis',
    'input.submittingBtn': 'Creating analysis task...',
    'dimension.community_activity': 'Community Activity',
    'dimension.tech_stack': 'Tech Stack',
    'dimension.engineering_standards': 'Engineering Standards',
    'dimension.code_quality': 'Code Quality',
    'dimension.security': 'Security',
    'dimension.ai_readiness': 'AI Readiness',
    'report.matchCount': 'matches',
    'report.totalSize': 'Total',
    'common.noRecords': 'No analysis records',
    'common.previousPage': 'Previous',
    'common.nextPage': 'Next',
    'common.errorInfo': 'Error:',
    'common.retrying': 'Retrying...',
    'common.retryBtn': 'Retry',
    'common.createFailed': 'Failed to create task, please try again later',
    'common.viewReportComingSoon': 'Analysis complete. Report view coming soon',
    'task.status.completed': 'Completed',
    'task.status.failed': 'Failed',
    'task.status.inProgress': 'In Progress',
    'status.pending': 'Pending',
    'status.fetching': 'Fetching repository info',
    'status.analyzing': 'Analyzing code',
    'status.ai_reviewing': 'AI Review',
    'status.scoring': 'Calculating score',
    'status.reporting': 'Generating report',
    'status.completed': 'Completed',
    'status.failed': 'Failed',
  },
}

export default translations
