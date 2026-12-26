// Mock数据 - 个人信息表单
export const profileFormData = {
  name: '',
  school: '示例大学',
  college: '计算机学院',
  major: '计算机科学与技术',
  grade: '大一',
  semester: '2026-2027-1',
  gpa: '',
  totalCredits: '',
  targetGpa: 3.8,
  postGradPlan: '保研',
  targetSchool: '浙江大学',
  targetMajor: '人工智能',
  interests: [],
  skills: '',
  bio: ''
}

// Mock数据 - 学业规划报告
export const reportData = {
  user: {
    name: '张同学',
    school: '示例大学',
    major: '计算机科学与技术',
    grade: '大二'
  },
  currentGpa: 3.42,
  targetGpa: 3.80,
  gap: 0.38,
  semesters: [
    {
      grade: '大二下',
      focus: '专业核心课攻坚',
      courses: [
        { name: '数据结构', credit: 4, targetScore: 90, importance: '高' },
        { name: '操作系统', credit: 3, targetScore: 88, importance: '高' },
        { name: '计算机网络', credit: 3, targetScore: 85, importance: '中' }
      ],
      competitions: [
        { name: '全国大学生程序设计竞赛', level: '国家级', time: '2027年4月' }
      ],
      gpaTarget: 3.60
    },
    {
      grade: '大三上',
      focus: '深入专业方向',
      courses: [
        { name: '机器学习', credit: 3, targetScore: 92, importance: '高' },
        { name: '数据库系统', credit: 4, targetScore: 88, importance: '高' },
        { name: '软件工程', credit: 3, targetScore: 85, importance: '中' }
      ],
      competitions: [
        { name: '中国高校计算机大赛', level: '国家级', time: '2027年6月' }
      ],
      gpaTarget: 3.70
    },
    {
      grade: '大三下',
      focus: '保研冲刺与科研',
      courses: [
        { name: '深度学习', credit: 3, targetScore: 90, importance: '高' },
        { name: '分布式系统', credit: 3, targetScore: 87, importance: '中' }
      ],
      competitions: [
        { name: '挑战杯创业计划竞赛', level: '国家级', time: '2028年3月' }
      ],
      gpaTarget: 3.80
    }
  ],
  risks: [
    { level: '高', text: '当前GPA(3.42)低于目标(3.80)，差距0.38，需每学期提升0.1-0.15' },
    { level: '中', text: '数据结构、操作系统为核心课程，必须保证高分' },
    { level: '低', text: '竞赛备赛时间与课业存在冲突，需合理规划' }
  ]
}

// Mock数据 - 竞赛推荐
export const competitionsData = [
  {
    id: 1,
    name: '全国大学生程序设计竞赛（CCPC）',
    organizer: '中国计算机学会',
    level: '国家级',
    difficulty: 4,
    valueScore: 5,
    category: '算法与编程',
    matchScore: 92,
    teamSize: '3人',
    registerTime: '每年3-4月',
    competitionTime: '每年5月',
    description: '面向全国高校学生的算法程序设计竞赛，重点考察数据结构与算法设计能力。',
    preparation: '建议提前3个月开始刷题，重点掌握动态规划、图论、字符串等算法',
    awards: '金奖5% | 银奖10% | 铜奖15%'
  },
  {
    id: 2,
    name: '中国高校计算机大赛（团体程序设计天梯赛）',
    organizer: '教育部高等学校计算机类专业教学指导委员会',
    level: '国家级',
    difficulty: 3,
    valueScore: 4,
    category: '算法与编程',
    matchScore: 88,
    teamSize: '10人',
    registerTime: '每年1-2月',
    competitionTime: '每年4月',
    description: '以团队形式参赛的编程竞赛，侧重基础算法和数据结构的掌握。',
    preparation: '建议组队练习，每周至少完成2套模拟题，重点练习基础算法',
    awards: '全国一等奖10% | 二等奖20% | 三等奖30%'
  },
  {
    id: 3,
    name: '全国大学生数学建模竞赛',
    organizer: '中国工业与应用数学学会',
    level: '国家级',
    difficulty: 4,
    valueScore: 5,
    category: '数学应用',
    matchScore: 85,
    teamSize: '3人',
    registerTime: '每年5-6月',
    competitionTime: '每年9月（72小时）',
    description: '三人组队在72小时内完成实际问题的数学建模与求解，要求提交论文。',
    preparation: '建议学习MATLAB/Python建模，掌握优化、统计、预测等常用模型',
    awards: '国家一等奖2% | 国家二等奖5% | 省级奖30%'
  },
  {
    id: 4,
    name: '"互联网+"大学生创新创业大赛',
    organizer: '教育部',
    level: '国家级',
    difficulty: 5,
    valueScore: 5,
    category: '创新创业',
    matchScore: 82,
    teamSize: '3-15人',
    registerTime: '每年4-6月',
    competitionTime: '每年6-10月',
    description: '国内影响力最大的创新创业赛事，需要有明确的商业模式和可行的产品原型。',
    preparation: '需有明确的市场需求分析，建议从真实痛点出发，避免"为比赛而比赛"',
    awards: '金奖0.5% | 银奖1% | 铜奖2% | 省级奖20%'
  },
  {
    id: 5,
    name: '全国大学生电子设计竞赛',
    organizer: '教育部',
    level: '国家级',
    difficulty: 4,
    valueScore: 4,
    category: '电子设计',
    matchScore: 78,
    teamSize: '3人',
    registerTime: '每年5月',
    competitionTime: '每年8月（4天3夜）',
    description: '四天三夜完成电子系统设计与制作，考察电路设计、嵌入式开发、调试能力。',
    preparation: '需扎实的模电、数电基础，建议提前练习单片机、FPGA等嵌入式开发',
    awards: '国家一等奖2% | 国家二等奖5% | 省级奖25%'
  },
  {
    id: 6,
    name: '"挑战杯"全国大学生课外学术科技作品竞赛',
    organizer: '共青团中央',
    level: '国家级',
    difficulty: 5,
    valueScore: 5,
    category: '学术科技',
    matchScore: 80,
    teamSize: '3-5人',
    registerTime: '每年3月、11月',
    competitionTime: '每年6月、12月',
    description: '分为"大挑"（学术作品）和"小挑"（创业计划），要求有学术成果或调研报告。',
    preparation: '大挑需要发表论文或完成科研课题；小挑需要完整的商业计划书和项目演示',
    awards: '特等奖0.1% | 一等奖0.5% | 二等奖1% | 三等奖2%'
  }
]

// Mock数据 - AI问答预设
export const quickQuestions = [
  '保研需要多少绩点？',
  '大二应该参加什么竞赛？',
  '如何平衡课业和竞赛？',
  '机器学习方向怎么规划？',
  '考研还是保研？'
]
