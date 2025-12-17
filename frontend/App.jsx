import React, { useState, useEffect } from 'react';
import { LineChart, Line, AreaChart, Area, BarChart, Bar, PieChart, Pie, Cell,
         XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, ComposedChart } from 'recharts';

// ============================================================================
// Theme & Constants
// ============================================================================

const COLORS = {
  primary: '#6366f1',
  secondary: '#8b5cf6',
  success: '#10b981',
  warning: '#f59e0b',
  danger: '#ef4444',
  info: '#3b82f6',
  chart: ['#6366f1', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#3b82f6', '#ec4899', '#14b8a6']
};

// ============================================================================
// Sample Data
// ============================================================================

const sampleData = {
  core4: {
    speed: { pr_cycle_time_hours: 18.4, pr_throughput: 127, deployment_frequency: 4.2, lead_time_hours: 42.6, true_throughput: 892.5 },
    effectiveness: { dxi_score: 74.2, developer_satisfaction: 78.5 },
    quality: { change_failure_rate: 4.2, pr_revert_rate: 1.8 },
    impact: { feature_development_pct: 62.3 }
  },
  aiUtilization: {
    dau: 145, wau: 312, mau: 428,
    tools_breakdown: { 'GitHub Copilot': 186, 'Claude Code': 142, 'Cursor': 78, 'ChatGPT': 22 },
    cohort_distribution: { heavy: 89, moderate: 156, light: 124, none: 59 },
    ai_assisted_prs_pct: 34.7,
    ai_generated_code_pct: 22.4
  },
  aiImpact: {
    time_savings_hours_weekly: 6.8,
    satisfaction_score: 82.3,
    productivity_lift_pct: 23.5,
    before_after: {
      heavy_users: { throughput: 12.4, cycle_time: 14.2, dxi: 81.2 },
      non_users: { throughput: 8.6, cycle_time: 24.8, dxi: 68.4 }
    }
  },
  dxi: {
    overall: 74.2,
    components: {
      'Ease of Delivery': 76.8,
      'Code Quality': 72.4,
      'Technical Debt': 68.9,
      'Tooling': 78.2,
      'Documentation': 71.5
    },
    trend: [
      { month: 'Jan', dxi: 68.4, benchmark: 72 },
      { month: 'Feb', dxi: 70.2, benchmark: 72 },
      { month: 'Mar', dxi: 71.8, benchmark: 72 },
      { month: 'Apr', dxi: 73.1, benchmark: 72 },
      { month: 'May', dxi: 74.2, benchmark: 72 },
      { month: 'Jun', dxi: 75.8, benchmark: 72 },
      { month: 'Jul', dxi: 76.4, benchmark: 72 },
      { month: 'Aug', dxi: 77.1, benchmark: 72 }
    ],
    benchmark: 72.0
  },
  trends: {
    throughput: [
      { week: 'Week 1', prs: 98, commits: 342, reviews: 156 },
      { week: 'Week 2', prs: 112, commits: 398, reviews: 178 },
      { week: 'Week 3', prs: 108, commits: 367, reviews: 164 },
      { week: 'Week 4', prs: 127, commits: 445, reviews: 198 },
      { week: 'Week 5', prs: 134, commits: 467, reviews: 212 },
      { week: 'Week 6', prs: 142, commits: 512, reviews: 234 }
    ],
    aiAdoption: [
      { week: 'W1', adoption: 28, sessions: 890 },
      { week: 'W2', adoption: 32, sessions: 1024 },
      { week: 'W3', adoption: 38, sessions: 1256 },
      { week: 'W4', adoption: 42, sessions: 1445 },
      { week: 'W5', adoption: 48, sessions: 1678 },
      { week: 'W6', adoption: 52, sessions: 1890 }
    ]
  },
  teams: [
    { id: '1', name: 'Platform', devs: 24, dxi: 78.4, aiAdoption: 68, throughput: 42, cycleTime: 16.2, avatar: '🏗️' },
    { id: '2', name: 'Frontend', devs: 18, dxi: 72.1, aiAdoption: 82, throughput: 38, cycleTime: 14.8, avatar: '🎨' },
    { id: '3', name: 'Backend', devs: 22, dxi: 76.8, aiAdoption: 74, throughput: 45, cycleTime: 18.4, avatar: '⚙️' },
    { id: '4', name: 'Mobile', devs: 12, dxi: 69.2, aiAdoption: 58, throughput: 22, cycleTime: 22.1, avatar: '📱' },
    { id: '5', name: 'DevOps', devs: 8, dxi: 81.4, aiAdoption: 92, throughput: 18, cycleTime: 12.4, avatar: '🚀' },
    { id: '6', name: 'Data', devs: 10, dxi: 74.6, aiAdoption: 78, throughput: 28, cycleTime: 19.2, avatar: '📊' }
  ],
  developers: [
    { id: '1', name: 'Sarah Chen', team: 'Platform', cohort: 'heavy', prs: 18, aiLines: 2840, sat: 92, avatar: 'SC' },
    { id: '2', name: 'Marcus Johnson', team: 'Backend', cohort: 'heavy', prs: 15, aiLines: 2120, sat: 88, avatar: 'MJ' },
    { id: '3', name: 'Emily Davis', team: 'Frontend', cohort: 'moderate', prs: 12, aiLines: 980, sat: 76, avatar: 'ED' },
    { id: '4', name: 'Alex Rivera', team: 'DevOps', cohort: 'heavy', prs: 22, aiLines: 3420, sat: 94, avatar: 'AR' },
    { id: '5', name: 'Jordan Kim', team: 'Mobile', cohort: 'light', prs: 8, aiLines: 340, sat: 68, avatar: 'JK' },
    { id: '6', name: 'Taylor Brown', team: 'Data', cohort: 'moderate', prs: 14, aiLines: 1560, sat: 82, avatar: 'TB' }
  ],
  integrations: [
    { id: '1', name: 'GitHub Enterprise', provider: 'github', status: 'active', lastSync: '2 min ago', repos: 48, health: 100 },
    { id: '2', name: 'Jira Cloud', provider: 'jira', status: 'active', lastSync: '15 min ago', projects: 12, health: 98 },
    { id: '3', name: 'Claude Code CLI', provider: 'claude_code', status: 'active', lastSync: '5 min ago', users: 142, health: 100 },
    { id: '4', name: 'GitLab SaaS', provider: 'gitlab', status: 'paused', lastSync: '2 days ago', repos: 24, health: 0 },
    { id: '5', name: 'Linear', provider: 'linear', status: 'active', lastSync: '8 min ago', projects: 6, health: 95 }
  ],
  recentActivity: [
    { type: 'sync', message: 'GitHub sync completed', time: '2 min ago', icon: '🔄' },
    { type: 'alert', message: 'DXI score increased by 2.3 points', time: '1 hour ago', icon: '📈' },
    { type: 'user', message: '5 new developers onboarded', time: '3 hours ago', icon: '👥' },
    { type: 'milestone', message: 'AI adoption reached 50%', time: '1 day ago', icon: '🎯' }
  ]
};

// ============================================================================
// Utility Components
// ============================================================================

const Card = ({ children, className = '', gradient = false, hover = false, glow = false }) => (
  <div className={`
    bg-slate-900/90 border border-slate-700/50 rounded-2xl p-6 backdrop-blur-xl
    ${gradient ? 'bg-gradient-to-br from-slate-900 via-slate-900 to-indigo-950/30' : ''}
    ${hover ? 'hover:border-indigo-500/30 hover:shadow-lg hover:shadow-indigo-500/5 transition-all duration-300' : ''}
    ${glow ? 'shadow-lg shadow-indigo-500/10' : ''}
    ${className}
  `}>
    {children}
  </div>
);

const GlassCard = ({ children, className = '' }) => (
  <div className={`bg-white/5 backdrop-blur-xl border border-white/10 rounded-2xl p-6 ${className}`}>
    {children}
  </div>
);

const MetricCard = ({ label, value, change, positive = true, format = 'number', icon, color = 'indigo', subtitle, trend }) => {
  const formatValue = (v) => {
    if (format === 'percent') return `${v}%`;
    if (format === 'hours') return `${v}h`;
    if (format === 'currency') return `$${v.toLocaleString()}`;
    if (format === 'decimal') return v.toFixed(1);
    return v.toLocaleString();
  };

  const gradients = {
    indigo: 'from-indigo-500 via-purple-500 to-pink-500',
    green: 'from-emerald-500 via-teal-500 to-cyan-500',
    amber: 'from-amber-500 via-orange-500 to-red-500',
    rose: 'from-rose-500 via-pink-500 to-purple-500',
    blue: 'from-blue-500 via-indigo-500 to-violet-500'
  };

  const iconBg = {
    indigo: 'bg-indigo-500/20 text-indigo-400',
    green: 'bg-emerald-500/20 text-emerald-400',
    amber: 'bg-amber-500/20 text-amber-400',
    rose: 'bg-rose-500/20 text-rose-400',
    blue: 'bg-blue-500/20 text-blue-400'
  };

  return (
    <Card hover className="relative overflow-hidden group">
      <div className={`absolute top-0 left-0 right-0 h-1 bg-gradient-to-r ${gradients[color]} opacity-80`} />
      <div className={`absolute -top-20 -right-20 w-40 h-40 bg-gradient-to-br ${gradients[color]} opacity-5 rounded-full blur-3xl group-hover:opacity-10 transition-opacity`} />

      <div className="flex items-start justify-between relative">
        <div className="flex-1">
          <p className="text-slate-400 text-sm font-medium mb-1">{label}</p>
          {subtitle && <p className="text-slate-500 text-xs mb-2">{subtitle}</p>}
          <p className="text-4xl font-bold text-white font-mono tracking-tight">{formatValue(value)}</p>
          {change !== undefined && (
            <div className={`flex items-center gap-1.5 mt-3 text-sm font-medium ${positive ? 'text-emerald-400' : 'text-rose-400'}`}>
              <span className={`flex items-center justify-center w-5 h-5 rounded-full ${positive ? 'bg-emerald-500/20' : 'bg-rose-500/20'}`}>
                {positive ? '↑' : '↓'}
              </span>
              <span>{Math.abs(change)}%</span>
              <span className="text-slate-500 font-normal">vs last period</span>
            </div>
          )}
        </div>
        {icon && (
          <div className={`w-12 h-12 rounded-xl ${iconBg[color]} flex items-center justify-center text-2xl`}>
            {icon}
          </div>
        )}
      </div>

      {trend && (
        <div className="mt-4 h-12">
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={trend}>
              <defs>
                <linearGradient id={`sparkline-${color}`} x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor={COLORS[color === 'green' ? 'success' : color === 'amber' ? 'warning' : 'primary']} stopOpacity={0.3}/>
                  <stop offset="100%" stopColor={COLORS[color === 'green' ? 'success' : color === 'amber' ? 'warning' : 'primary']} stopOpacity={0}/>
                </linearGradient>
              </defs>
              <Area type="monotone" dataKey="value" stroke={COLORS[color === 'green' ? 'success' : color === 'amber' ? 'warning' : 'primary']} strokeWidth={2} fill={`url(#sparkline-${color})`} />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      )}
    </Card>
  );
};

const Badge = ({ children, variant = 'default', size = 'md' }) => {
  const variants = {
    default: 'bg-slate-700/50 text-slate-300 border-slate-600/50',
    heavy: 'bg-emerald-500/10 text-emerald-400 border-emerald-500/30',
    moderate: 'bg-blue-500/10 text-blue-400 border-blue-500/30',
    light: 'bg-amber-500/10 text-amber-400 border-amber-500/30',
    none: 'bg-slate-500/10 text-slate-400 border-slate-500/30',
    active: 'bg-emerald-500/10 text-emerald-400 border-emerald-500/30',
    paused: 'bg-amber-500/10 text-amber-400 border-amber-500/30',
    error: 'bg-rose-500/10 text-rose-400 border-rose-500/30',
    success: 'bg-emerald-500/10 text-emerald-400 border-emerald-500/30',
    warning: 'bg-amber-500/10 text-amber-400 border-amber-500/30',
    info: 'bg-blue-500/10 text-blue-400 border-blue-500/30'
  };

  const sizes = {
    sm: 'px-2 py-0.5 text-xs',
    md: 'px-3 py-1 text-xs',
    lg: 'px-4 py-1.5 text-sm'
  };

  return (
    <span className={`inline-flex items-center rounded-full font-medium border ${variants[variant]} ${sizes[size]}`}>
      {children}
    </span>
  );
};

const ProgressBar = ({ value, max = 100, color = 'indigo', showLabel = false, height = 'md' }) => {
  const colors = {
    indigo: 'bg-gradient-to-r from-indigo-500 to-purple-500',
    green: 'bg-gradient-to-r from-emerald-500 to-teal-500',
    amber: 'bg-gradient-to-r from-amber-500 to-orange-500',
    rose: 'bg-gradient-to-r from-rose-500 to-pink-500',
    blue: 'bg-gradient-to-r from-blue-500 to-cyan-500'
  };

  const heights = {
    sm: 'h-1.5',
    md: 'h-2',
    lg: 'h-3'
  };

  return (
    <div className="relative">
      <div className={`${heights[height]} bg-slate-700/50 rounded-full overflow-hidden`}>
        <div
          className={`h-full ${colors[color]} rounded-full transition-all duration-700 ease-out`}
          style={{ width: `${Math.min((value / max) * 100, 100)}%` }}
        />
      </div>
      {showLabel && (
        <span className="absolute right-0 -top-5 text-xs text-slate-400">{Math.round((value / max) * 100)}%</span>
      )}
    </div>
  );
};

const Avatar = ({ name, size = 'md', color = 'indigo' }) => {
  const initials = name.split(' ').map(n => n[0]).join('').slice(0, 2);
  const sizes = {
    sm: 'w-8 h-8 text-xs',
    md: 'w-10 h-10 text-sm',
    lg: 'w-12 h-12 text-base'
  };
  const colors = {
    indigo: 'bg-indigo-500/20 text-indigo-400',
    green: 'bg-emerald-500/20 text-emerald-400',
    amber: 'bg-amber-500/20 text-amber-400',
    rose: 'bg-rose-500/20 text-rose-400'
  };

  return (
    <div className={`${sizes[size]} ${colors[color]} rounded-full flex items-center justify-center font-semibold`}>
      {initials}
    </div>
  );
};

const StatHighlight = ({ value, label, icon, trend, color = 'indigo' }) => {
  const bgColors = {
    indigo: 'from-indigo-600/20 to-purple-600/20 border-indigo-500/30',
    green: 'from-emerald-600/20 to-teal-600/20 border-emerald-500/30',
    amber: 'from-amber-600/20 to-orange-600/20 border-amber-500/30',
    rose: 'from-rose-600/20 to-pink-600/20 border-rose-500/30'
  };

  return (
    <div className={`bg-gradient-to-br ${bgColors[color]} border rounded-2xl p-6 text-center`}>
      <div className="text-4xl mb-3">{icon}</div>
      <p className="text-3xl font-bold text-white font-mono">{value}</p>
      <p className="text-slate-400 mt-1 text-sm">{label}</p>
      {trend && (
        <p className={`text-xs mt-2 ${trend > 0 ? 'text-emerald-400' : 'text-rose-400'}`}>
          {trend > 0 ? '↑' : '↓'} {Math.abs(trend)}% this month
        </p>
      )}
    </div>
  );
};

// ============================================================================
// Dashboard Views
// ============================================================================

const OverviewDashboard = () => {
  const sparklineData = [
    { value: 98 }, { value: 112 }, { value: 108 }, { value: 127 }, { value: 134 }, { value: 142 }
  ];

  return (
    <div className="space-y-6">
      {/* Key Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-5">
        <MetricCard
          label="PR Throughput"
          subtitle="Pull requests merged"
          value={127}
          change={12.4}
          icon="📊"
          color="indigo"
          trend={sparklineData}
        />
        <MetricCard
          label="Cycle Time"
          subtitle="Avg time to merge"
          value={18.4}
          change={18.2}
          format="hours"
          icon="⏱️"
          color="green"
          trend={sparklineData.map(d => ({ value: 30 - d.value / 5 }))}
        />
        <MetricCard
          label="DXI Score"
          subtitle="Developer experience"
          value={74.2}
          change={3.2}
          format="decimal"
          icon="🎯"
          color="amber"
          trend={sampleData.dxi.trend.map(d => ({ value: d.dxi }))}
        />
        <MetricCard
          label="AI Adoption"
          subtitle="Active AI users"
          value={52}
          change={8.4}
          format="percent"
          icon="🤖"
          color="rose"
          trend={sampleData.trends.aiAdoption.map(d => ({ value: d.adoption }))}
        />
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <Card className="lg:col-span-2" hover>
          <div className="flex items-center justify-between mb-6">
            <div>
              <h3 className="text-lg font-semibold text-white">Development Activity</h3>
              <p className="text-sm text-slate-400 mt-1">PRs, commits, and reviews over time</p>
            </div>
            <div className="flex gap-4 text-sm">
              <span className="flex items-center gap-2"><span className="w-3 h-3 rounded-full bg-indigo-500"></span> PRs</span>
              <span className="flex items-center gap-2"><span className="w-3 h-3 rounded-full bg-emerald-500"></span> Commits</span>
              <span className="flex items-center gap-2"><span className="w-3 h-3 rounded-full bg-amber-500"></span> Reviews</span>
            </div>
          </div>
          <ResponsiveContainer width="100%" height={300}>
            <ComposedChart data={sampleData.trends.throughput}>
              <defs>
                <linearGradient id="colorPrs" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor={COLORS.primary} stopOpacity={0.2}/>
                  <stop offset="95%" stopColor={COLORS.primary} stopOpacity={0}/>
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="#334155" vertical={false} />
              <XAxis dataKey="week" stroke="#64748b" fontSize={12} tickLine={false} axisLine={false} />
              <YAxis stroke="#64748b" fontSize={12} tickLine={false} axisLine={false} />
              <Tooltip
                contentStyle={{
                  background: 'rgba(15, 23, 42, 0.9)',
                  border: '1px solid rgba(99, 102, 241, 0.2)',
                  borderRadius: '12px',
                  boxShadow: '0 4px 20px rgba(0,0,0,0.3)'
                }}
              />
              <Area type="monotone" dataKey="commits" fill="url(#colorPrs)" stroke={COLORS.success} strokeWidth={2} />
              <Bar dataKey="prs" fill={COLORS.primary} radius={[4, 4, 0, 0]} barSize={20} />
              <Line type="monotone" dataKey="reviews" stroke={COLORS.warning} strokeWidth={2} dot={{ fill: COLORS.warning, strokeWidth: 0, r: 4 }} />
            </ComposedChart>
          </ResponsiveContainer>
        </Card>

        <Card hover>
          <div className="flex items-center justify-between mb-6">
            <div>
              <h3 className="text-lg font-semibold text-white">AI Tools</h3>
              <p className="text-sm text-slate-400 mt-1">Usage distribution</p>
            </div>
          </div>
          <ResponsiveContainer width="100%" height={200}>
            <PieChart>
              <Pie
                data={Object.entries(sampleData.aiUtilization.tools_breakdown).map(([name, value]) => ({ name, value }))}
                cx="50%" cy="50%" innerRadius={50} outerRadius={80} paddingAngle={3} dataKey="value"
              >
                {Object.keys(sampleData.aiUtilization.tools_breakdown).map((_, i) => (
                  <Cell key={i} fill={COLORS.chart[i]} strokeWidth={0} />
                ))}
              </Pie>
              <Tooltip
                contentStyle={{
                  background: 'rgba(15, 23, 42, 0.9)',
                  border: '1px solid rgba(99, 102, 241, 0.2)',
                  borderRadius: '12px'
                }}
              />
            </PieChart>
          </ResponsiveContainer>
          <div className="grid grid-cols-2 gap-2 mt-4">
            {Object.entries(sampleData.aiUtilization.tools_breakdown).map(([name, value], i) => (
              <div key={name} className="flex items-center gap-2 text-sm">
                <span className="w-2.5 h-2.5 rounded-full" style={{ backgroundColor: COLORS.chart[i] }}></span>
                <span className="text-slate-400 truncate">{name}</span>
                <span className="text-white font-mono ml-auto">{value}</span>
              </div>
            ))}
          </div>
        </Card>
      </div>

      {/* Team Performance & Activity */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <Card className="lg:col-span-2" hover>
          <div className="flex items-center justify-between mb-6">
            <div>
              <h3 className="text-lg font-semibold text-white">Team Performance</h3>
              <p className="text-sm text-slate-400 mt-1">Metrics across all teams</p>
            </div>
            <Badge variant="info" size="sm">{sampleData.teams.length} teams</Badge>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b border-slate-700/50">
                  <th className="text-left py-3 px-4 text-slate-400 font-medium text-sm">Team</th>
                  <th className="text-left py-3 px-4 text-slate-400 font-medium text-sm">Members</th>
                  <th className="text-left py-3 px-4 text-slate-400 font-medium text-sm">DXI</th>
                  <th className="text-left py-3 px-4 text-slate-400 font-medium text-sm">AI Adoption</th>
                  <th className="text-left py-3 px-4 text-slate-400 font-medium text-sm">Throughput</th>
                  <th className="text-left py-3 px-4 text-slate-400 font-medium text-sm">Cycle Time</th>
                </tr>
              </thead>
              <tbody>
                {sampleData.teams.map(team => (
                  <tr key={team.id} className="border-b border-slate-800/50 hover:bg-slate-800/30 transition-colors">
                    <td className="py-4 px-4">
                      <div className="flex items-center gap-3">
                        <span className="text-xl">{team.avatar}</span>
                        <span className="font-medium text-white">{team.name}</span>
                      </div>
                    </td>
                    <td className="py-4 px-4 text-slate-300">{team.devs}</td>
                    <td className="py-4 px-4">
                      <div className="flex items-center gap-2">
                        <span className="font-mono text-white">{team.dxi.toFixed(1)}</span>
                        <Badge variant={team.dxi >= 75 ? 'success' : team.dxi >= 70 ? 'info' : 'warning'} size="sm">
                          {team.dxi >= 75 ? 'High' : team.dxi >= 70 ? 'Mid' : 'Low'}
                        </Badge>
                      </div>
                    </td>
                    <td className="py-4 px-4">
                      <div className="flex items-center gap-3">
                        <div className="w-20"><ProgressBar value={team.aiAdoption} color={team.aiAdoption >= 80 ? 'green' : 'indigo'} /></div>
                        <span className="text-slate-400 text-sm font-mono">{team.aiAdoption}%</span>
                      </div>
                    </td>
                    <td className="py-4 px-4 font-mono text-white">{team.throughput}</td>
                    <td className="py-4 px-4 font-mono text-slate-300">{team.cycleTime}h</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Card>

        <Card hover>
          <div className="flex items-center justify-between mb-6">
            <div>
              <h3 className="text-lg font-semibold text-white">Recent Activity</h3>
              <p className="text-sm text-slate-400 mt-1">Latest updates</p>
            </div>
          </div>
          <div className="space-y-4">
            {sampleData.recentActivity.map((activity, i) => (
              <div key={i} className="flex items-start gap-3 p-3 rounded-xl bg-slate-800/30 hover:bg-slate-800/50 transition-colors">
                <span className="text-xl">{activity.icon}</span>
                <div className="flex-1 min-w-0">
                  <p className="text-sm text-white">{activity.message}</p>
                  <p className="text-xs text-slate-500 mt-1">{activity.time}</p>
                </div>
              </div>
            ))}
          </div>
        </Card>
      </div>
    </div>
  );
};

const AIUtilizationDashboard = () => (
  <div className="space-y-6">
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-5">
      <MetricCard label="Daily Active Users" value={sampleData.aiUtilization.dau} change={8.2} icon="👥" color="indigo" />
      <MetricCard label="Weekly Active Users" value={sampleData.aiUtilization.wau} change={12.4} icon="📅" color="green" />
      <MetricCard label="AI-Assisted PRs" value={sampleData.aiUtilization.ai_assisted_prs_pct} format="percent" change={6.8} icon="🔀" color="amber" />
      <MetricCard label="AI-Generated Code" value={sampleData.aiUtilization.ai_generated_code_pct} format="percent" change={4.2} icon="💻" color="rose" />
    </div>

    <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <Card hover>
        <h3 className="text-lg font-semibold text-white mb-2">Usage Cohort Distribution</h3>
        <p className="text-sm text-slate-400 mb-6">Developers segmented by AI tool usage intensity</p>
        <div className="grid grid-cols-4 gap-4 mb-6">
          {Object.entries(sampleData.aiUtilization.cohort_distribution).map(([cohort, count]) => (
            <div key={cohort} className="text-center p-4 bg-slate-800/50 rounded-xl border border-slate-700/50">
              <p className="text-3xl font-bold text-white font-mono">{count}</p>
              <p className="text-sm text-slate-400 capitalize mt-1">{cohort}</p>
              <Badge variant={cohort} size="sm" className="mt-2">{Math.round(count / 4.28)}%</Badge>
            </div>
          ))}
        </div>
        <ResponsiveContainer width="100%" height={200}>
          <BarChart data={Object.entries(sampleData.aiUtilization.cohort_distribution).map(([name, value]) => ({ name, value }))}>
            <CartesianGrid strokeDasharray="3 3" stroke="#334155" vertical={false} />
            <XAxis dataKey="name" stroke="#64748b" fontSize={12} tickLine={false} />
            <YAxis stroke="#64748b" fontSize={12} tickLine={false} />
            <Tooltip contentStyle={{ background: 'rgba(15, 23, 42, 0.9)', border: '1px solid rgba(99, 102, 241, 0.2)', borderRadius: '12px' }} />
            <Bar dataKey="value" radius={[8, 8, 0, 0]}>
              {Object.keys(sampleData.aiUtilization.cohort_distribution).map((_, i) => (
                <Cell key={i} fill={COLORS.chart[i]} />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </Card>

      <Card hover>
        <h3 className="text-lg font-semibold text-white mb-2">AI Adoption Trend</h3>
        <p className="text-sm text-slate-400 mb-6">Percentage of developers using AI tools weekly</p>
        <ResponsiveContainer width="100%" height={300}>
          <AreaChart data={sampleData.trends.aiAdoption}>
            <defs>
              <linearGradient id="aiGrad" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor={COLORS.secondary} stopOpacity={0.3}/>
                <stop offset="95%" stopColor={COLORS.secondary} stopOpacity={0}/>
              </linearGradient>
            </defs>
            <CartesianGrid strokeDasharray="3 3" stroke="#334155" vertical={false} />
            <XAxis dataKey="week" stroke="#64748b" fontSize={12} tickLine={false} />
            <YAxis stroke="#64748b" fontSize={12} tickLine={false} unit="%" />
            <Tooltip contentStyle={{ background: 'rgba(15, 23, 42, 0.9)', border: '1px solid rgba(99, 102, 241, 0.2)', borderRadius: '12px' }} />
            <Area type="monotone" dataKey="adoption" stroke={COLORS.secondary} strokeWidth={3} fill="url(#aiGrad)" />
          </AreaChart>
        </ResponsiveContainer>
      </Card>
    </div>

    <Card hover>
      <div className="flex items-center justify-between mb-6">
        <div>
          <h3 className="text-lg font-semibold text-white">Developer AI Usage</h3>
          <p className="text-sm text-slate-400 mt-1">Individual metrics for top AI users</p>
        </div>
      </div>
      <div className="overflow-x-auto">
        <table className="w-full">
          <thead>
            <tr className="border-b border-slate-700/50">
              <th className="text-left py-3 px-4 text-slate-400 font-medium text-sm">Developer</th>
              <th className="text-left py-3 px-4 text-slate-400 font-medium text-sm">Team</th>
              <th className="text-left py-3 px-4 text-slate-400 font-medium text-sm">Cohort</th>
              <th className="text-left py-3 px-4 text-slate-400 font-medium text-sm">PRs (30d)</th>
              <th className="text-left py-3 px-4 text-slate-400 font-medium text-sm">AI Lines</th>
              <th className="text-left py-3 px-4 text-slate-400 font-medium text-sm">Satisfaction</th>
            </tr>
          </thead>
          <tbody>
            {sampleData.developers.map(dev => (
              <tr key={dev.id} className="border-b border-slate-800/50 hover:bg-slate-800/30 transition-colors">
                <td className="py-4 px-4">
                  <div className="flex items-center gap-3">
                    <Avatar name={dev.name} color={dev.cohort === 'heavy' ? 'green' : dev.cohort === 'moderate' ? 'indigo' : 'amber'} />
                    <span className="font-medium text-white">{dev.name}</span>
                  </div>
                </td>
                <td className="py-4 px-4 text-slate-400">{dev.team}</td>
                <td className="py-4 px-4"><Badge variant={dev.cohort}>{dev.cohort}</Badge></td>
                <td className="py-4 px-4 font-mono text-white">{dev.prs}</td>
                <td className="py-4 px-4 font-mono text-white">{dev.aiLines.toLocaleString()}</td>
                <td className="py-4 px-4">
                  <div className="flex items-center gap-3">
                    <div className="w-20"><ProgressBar value={dev.sat} color={dev.sat >= 80 ? 'green' : dev.sat >= 60 ? 'amber' : 'rose'} /></div>
                    <span className="text-sm text-slate-300 font-mono">{dev.sat}%</span>
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </Card>
  </div>
);

const AIImpactDashboard = () => (
  <div className="space-y-6">
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-5">
      <MetricCard label="Time Saved" subtitle="Hours per developer weekly" value={sampleData.aiImpact.time_savings_hours_weekly} format="decimal" change={14.2} icon="⏰" color="green" />
      <MetricCard label="AI Satisfaction" subtitle="User satisfaction score" value={sampleData.aiImpact.satisfaction_score} format="decimal" change={5.8} icon="😊" color="indigo" />
      <MetricCard label="Productivity Lift" subtitle="Output increase" value={sampleData.aiImpact.productivity_lift_pct} format="percent" change={8.4} icon="📈" color="amber" />
      <MetricCard label="Annual Value" subtitle="Per developer" value={Math.round(sampleData.aiImpact.time_savings_hours_weekly * 52 * 75)} format="currency" icon="💰" color="rose" />
    </div>

    <Card hover>
      <h3 className="text-lg font-semibold text-white mb-2">Before vs After: AI Impact Comparison</h3>
      <p className="text-sm text-slate-400 mb-6">Heavy AI users compared to non-users across key metrics</p>
      <ResponsiveContainer width="100%" height={320}>
        <BarChart
          data={[
            { metric: 'PR Throughput (PRs/week)', heavy: sampleData.aiImpact.before_after.heavy_users.throughput, none: sampleData.aiImpact.before_after.non_users.throughput },
            { metric: 'Cycle Time (hours)', heavy: sampleData.aiImpact.before_after.heavy_users.cycle_time, none: sampleData.aiImpact.before_after.non_users.cycle_time },
            { metric: 'DXI Score', heavy: sampleData.aiImpact.before_after.heavy_users.dxi, none: sampleData.aiImpact.before_after.non_users.dxi }
          ]}
          layout="vertical"
          barGap={8}
        >
          <CartesianGrid strokeDasharray="3 3" stroke="#334155" horizontal={false} />
          <XAxis type="number" stroke="#64748b" fontSize={12} tickLine={false} />
          <YAxis dataKey="metric" type="category" stroke="#64748b" fontSize={12} width={150} tickLine={false} />
          <Tooltip contentStyle={{ background: 'rgba(15, 23, 42, 0.9)', border: '1px solid rgba(99, 102, 241, 0.2)', borderRadius: '12px' }} />
          <Legend />
          <Bar dataKey="heavy" name="Heavy AI Users" fill={COLORS.success} radius={[0, 8, 8, 0]} barSize={24} />
          <Bar dataKey="none" name="Non-Users" fill="#475569" radius={[0, 8, 8, 0]} barSize={24} />
        </BarChart>
      </ResponsiveContainer>
    </Card>

    <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
      <StatHighlight value="+44%" label="Higher Throughput" icon="🚀" trend={12} color="green" />
      <StatHighlight value="-43%" label="Faster Cycle Time" icon="⚡" trend={-8} color="amber" />
      <StatHighlight value="+19%" label="Better DXI Score" icon="🎯" trend={5} color="indigo" />
    </div>
  </div>
);

const DXIDashboard = () => (
  <div className="space-y-6">
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <Card gradient glow>
        <h3 className="text-lg font-semibold text-white mb-2">Developer Experience Index</h3>
        <p className="text-sm text-slate-400 mb-6">Composite measure of engineering effectiveness</p>
        <div className="text-center py-6">
          <p className="text-8xl font-bold text-white font-mono tracking-tight">{sampleData.dxi.overall.toFixed(1)}</p>
          <p className="text-slate-400 mt-4 text-lg">Industry Benchmark: {sampleData.dxi.benchmark}</p>
          <div className={`inline-flex items-center gap-2 mt-4 px-4 py-2 rounded-full text-sm font-medium ${
            sampleData.dxi.overall > sampleData.dxi.benchmark ? 'bg-emerald-500/20 text-emerald-400 border border-emerald-500/30' : 'bg-rose-500/20 text-rose-400 border border-rose-500/30'
          }`}>
            <span>{sampleData.dxi.overall > sampleData.dxi.benchmark ? '↑' : '↓'}</span>
            {Math.abs(sampleData.dxi.overall - sampleData.dxi.benchmark).toFixed(1)} points vs benchmark
          </div>
        </div>
        <ResponsiveContainer width="100%" height={200}>
          <AreaChart data={sampleData.dxi.trend}>
            <defs>
              <linearGradient id="dxiGrad" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor={COLORS.primary} stopOpacity={0.3}/>
                <stop offset="95%" stopColor={COLORS.primary} stopOpacity={0}/>
              </linearGradient>
            </defs>
            <CartesianGrid strokeDasharray="3 3" stroke="#334155" vertical={false} />
            <XAxis dataKey="month" stroke="#64748b" fontSize={12} tickLine={false} />
            <YAxis domain={[65, 80]} stroke="#64748b" fontSize={12} tickLine={false} />
            <Tooltip contentStyle={{ background: 'rgba(15, 23, 42, 0.9)', border: '1px solid rgba(99, 102, 241, 0.2)', borderRadius: '12px' }} />
            <Line type="monotone" dataKey="benchmark" stroke="#475569" strokeWidth={2} strokeDasharray="5 5" dot={false} />
            <Area type="monotone" dataKey="dxi" stroke={COLORS.primary} strokeWidth={3} fill="url(#dxiGrad)" dot={{ fill: COLORS.primary, strokeWidth: 0, r: 5 }} />
          </AreaChart>
        </ResponsiveContainer>
      </Card>

      <Card hover>
        <h3 className="text-lg font-semibold text-white mb-2">DXI Components</h3>
        <p className="text-sm text-slate-400 mb-6">Breakdown by category</p>
        <div className="space-y-5">
          {Object.entries(sampleData.dxi.components).map(([key, value]) => (
            <div key={key}>
              <div className="flex justify-between mb-2">
                <span className="text-sm text-slate-300">{key}</span>
                <span className="text-sm font-bold text-white font-mono">{value.toFixed(1)}</span>
              </div>
              <ProgressBar value={value} color={value >= 75 ? 'green' : value >= 70 ? 'indigo' : 'amber'} height="lg" />
            </div>
          ))}
        </div>
      </Card>
    </div>

    <Card hover>
      <h3 className="text-lg font-semibold text-white mb-2">DXI Value Calculator</h3>
      <p className="text-sm text-slate-400 mb-6">Business impact of developer experience improvements</p>
      <div className="bg-gradient-to-br from-slate-800/50 to-indigo-900/20 rounded-xl p-8 border border-slate-700/50">
        <p className="text-slate-300 mb-6 text-center">Based on research, every 1-point DXI increase saves approximately:</p>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-8 text-center">
          <div className="p-6 bg-slate-900/50 rounded-xl border border-indigo-500/20">
            <p className="text-5xl font-bold text-indigo-400 font-mono">13</p>
            <p className="text-slate-400 mt-2">minutes/dev/week</p>
          </div>
          <div className="p-6 bg-slate-900/50 rounded-xl border border-emerald-500/20">
            <p className="text-5xl font-bold text-emerald-400 font-mono">~10</p>
            <p className="text-slate-400 mt-2">hours/dev/year</p>
          </div>
          <div className="p-6 bg-slate-900/50 rounded-xl border border-amber-500/20">
            <p className="text-5xl font-bold text-amber-400 font-mono">${(10 * 75 * sampleData.teams.reduce((a, t) => a + t.devs, 0)).toLocaleString()}</p>
            <p className="text-slate-400 mt-2">annual org value/point</p>
          </div>
        </div>
      </div>
    </Card>
  </div>
);

const IntegrationsDashboard = () => (
  <div className="space-y-6">
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-5">
      <MetricCard label="Active Integrations" value={sampleData.integrations.filter(i => i.status === 'active').length} icon="🔗" color="indigo" />
      <MetricCard label="Total Repos" value={72} icon="📁" color="green" />
      <MetricCard label="AI Tool Users" value={142} icon="🤖" color="amber" />
      <MetricCard label="Sync Health" value={98} format="percent" icon="💚" color="rose" />
    </div>

    <Card hover>
      <div className="flex items-center justify-between mb-6">
        <div>
          <h3 className="text-lg font-semibold text-white">Connected Integrations</h3>
          <p className="text-sm text-slate-400 mt-1">Manage your data sources</p>
        </div>
        <button className="px-4 py-2 bg-indigo-500 hover:bg-indigo-600 text-white rounded-lg text-sm font-medium transition-colors">
          + Add Integration
        </button>
      </div>
      <div className="space-y-4">
        {sampleData.integrations.map(int => (
          <div key={int.id} className="flex items-center justify-between p-5 bg-slate-800/30 hover:bg-slate-800/50 rounded-xl border border-slate-700/50 transition-all">
            <div className="flex items-center gap-4">
              <div className="w-14 h-14 bg-slate-700/50 rounded-xl flex items-center justify-center text-3xl">
                {int.provider === 'github' ? '🐙' : int.provider === 'gitlab' ? '🦊' : int.provider === 'jira' ? '📋' : int.provider === 'linear' ? '📐' : '🤖'}
              </div>
              <div>
                <p className="font-semibold text-white text-lg">{int.name}</p>
                <p className="text-sm text-slate-400">Last sync: {int.lastSync}</p>
              </div>
            </div>
            <div className="flex items-center gap-6">
              <div className="text-right">
                <p className="text-sm text-slate-400">{int.repos ? `${int.repos} repos` : int.projects ? `${int.projects} projects` : `${int.users} users`}</p>
                <div className="flex items-center gap-2 mt-1">
                  <div className="w-16"><ProgressBar value={int.health} color={int.health >= 90 ? 'green' : int.health >= 50 ? 'amber' : 'rose'} height="sm" /></div>
                  <span className="text-xs text-slate-500">{int.health}%</span>
                </div>
              </div>
              <Badge variant={int.status} size="lg">{int.status}</Badge>
              <button className="px-4 py-2 bg-slate-700/50 hover:bg-slate-600/50 text-slate-300 rounded-lg text-sm transition-colors">
                Sync Now
              </button>
            </div>
          </div>
        ))}
      </div>
    </Card>

    <Card hover>
      <h3 className="text-lg font-semibold text-white mb-2">Available Integrations</h3>
      <p className="text-sm text-slate-400 mb-6">Connect more data sources</p>
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {[
          { name: 'GitHub', icon: '🐙', desc: 'Repos, PRs, Commits', connected: true },
          { name: 'GitLab', icon: '🦊', desc: 'Projects, MRs', connected: true },
          { name: 'Jira', icon: '📋', desc: 'Issues, Sprints', connected: true },
          { name: 'Linear', icon: '📐', desc: 'Issues, Cycles', connected: true },
          { name: 'Claude Code', icon: '🤖', desc: 'CLI Usage', connected: true },
          { name: 'Copilot', icon: '✈️', desc: 'IDE Usage', connected: false },
          { name: 'Cursor', icon: '⌨️', desc: 'Editor Stats', connected: false },
          { name: 'Jenkins', icon: '🔧', desc: 'CI/CD Pipelines', connected: false }
        ].map(int => (
          <button
            key={int.name}
            className={`p-5 rounded-xl text-left transition-all border ${
              int.connected
                ? 'bg-indigo-500/10 border-indigo-500/30 hover:bg-indigo-500/20'
                : 'bg-slate-800/30 border-slate-700/50 hover:bg-slate-700/30'
            }`}
          >
            <div className="text-3xl mb-3">{int.icon}</div>
            <p className="font-medium text-white">{int.name}</p>
            <p className="text-xs text-slate-400 mt-1">{int.desc}</p>
            {int.connected && <Badge variant="success" size="sm" className="mt-3">Connected</Badge>}
          </button>
        ))}
      </div>
    </Card>
  </div>
);

// ============================================================================
// Navigation
// ============================================================================

const Sidebar = ({ activeView, setActiveView }) => {
  const navItems = [
    { id: 'overview', label: 'Overview', icon: '📊', section: 'Dashboard' },
    { id: 'core4', label: 'Core 4 Metrics', icon: '📈', section: 'Dashboard' },
    { id: 'ai-utilization', label: 'AI Utilization', icon: '🤖', section: 'AI Analytics' },
    { id: 'ai-impact', label: 'AI Impact', icon: '⚡', section: 'AI Analytics' },
    { id: 'dxi', label: 'DXI Score', icon: '🎯', section: 'Experience' },
    { id: 'teams', label: 'Teams', icon: '👥', section: 'Organization' },
    { id: 'integrations', label: 'Integrations', icon: '🔗', section: 'Settings' }
  ];

  const sections = [...new Set(navItems.map(i => i.section))];

  return (
    <aside className="w-72 bg-gradient-to-b from-slate-900 via-slate-900 to-indigo-950/20 border-r border-slate-700/50 p-6 fixed h-screen overflow-y-auto">
      <div className="flex items-center gap-3 mb-10 pb-6 border-b border-slate-700/50">
        <div className="w-12 h-12 bg-gradient-to-br from-indigo-500 to-purple-600 rounded-xl flex items-center justify-center text-2xl shadow-lg shadow-indigo-500/25">
          🛡️
        </div>
        <div>
          <h1 className="text-2xl font-bold bg-gradient-to-r from-indigo-400 via-purple-400 to-pink-400 bg-clip-text text-transparent">AEGIS</h1>
          <p className="text-xs text-slate-500">Engineering Intelligence</p>
        </div>
      </div>

      {sections.map(section => (
        <div key={section} className="mb-6">
          <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-3 px-3">{section}</p>
          {navItems.filter(i => i.section === section).map(item => (
            <button
              key={item.id}
              onClick={() => setActiveView(item.id)}
              className={`w-full flex items-center gap-3 px-4 py-3 rounded-xl text-sm font-medium transition-all mb-1 ${
                activeView === item.id
                  ? 'bg-gradient-to-r from-indigo-500/20 to-purple-500/20 text-white border border-indigo-500/30 shadow-lg shadow-indigo-500/10'
                  : 'text-slate-400 hover:text-white hover:bg-slate-800/50'
              }`}
            >
              <span className="text-lg">{item.icon}</span>
              {item.label}
              {activeView === item.id && <span className="ml-auto w-2 h-2 bg-indigo-400 rounded-full"></span>}
            </button>
          ))}
        </div>
      ))}

      <div className="mt-auto pt-6 border-t border-slate-700/50">
        <div className="p-4 bg-gradient-to-br from-indigo-500/10 to-purple-500/10 rounded-xl border border-indigo-500/20">
          <p className="text-sm font-medium text-white mb-1">Need help?</p>
          <p className="text-xs text-slate-400 mb-3">Check our documentation</p>
          <button className="w-full py-2 bg-indigo-500/20 hover:bg-indigo-500/30 text-indigo-300 rounded-lg text-sm transition-colors">
            View Docs
          </button>
        </div>
      </div>
    </aside>
  );
};

// ============================================================================
// Main App
// ============================================================================

export default function App() {
  const [activeView, setActiveView] = useState('overview');

  const viewTitles = {
    'overview': { title: 'Dashboard Overview', subtitle: 'Real-time engineering intelligence and metrics' },
    'core4': { title: 'Core 4 Metrics', subtitle: 'Speed • Effectiveness • Quality • Impact' },
    'ai-utilization': { title: 'AI Utilization', subtitle: 'Tool adoption, usage patterns, and distribution' },
    'ai-impact': { title: 'AI Impact Analysis', subtitle: 'Measuring productivity gains from AI tools' },
    'dxi': { title: 'Developer Experience Index', subtitle: 'Composite measure of engineering effectiveness' },
    'teams': { title: 'Team Analytics', subtitle: 'Performance breakdown by team' },
    'integrations': { title: 'Integrations', subtitle: 'Connected data sources and sync status' }
  };

  const renderView = () => {
    switch (activeView) {
      case 'overview': return <OverviewDashboard />;
      case 'core4': return <OverviewDashboard />;
      case 'ai-utilization': return <AIUtilizationDashboard />;
      case 'ai-impact': return <AIImpactDashboard />;
      case 'dxi': return <DXIDashboard />;
      case 'teams': return <OverviewDashboard />;
      case 'integrations': return <IntegrationsDashboard />;
      default: return <OverviewDashboard />;
    }
  };

  return (
    <div className="min-h-screen bg-[#080810] text-slate-100">
      {/* Background effects */}
      <div className="fixed inset-0 bg-gradient-to-br from-indigo-500/5 via-transparent to-purple-500/5 pointer-events-none" />
      <div className="fixed top-0 left-1/4 w-96 h-96 bg-indigo-500/10 rounded-full blur-3xl pointer-events-none" />
      <div className="fixed bottom-0 right-1/4 w-96 h-96 bg-purple-500/10 rounded-full blur-3xl pointer-events-none" />

      <Sidebar activeView={activeView} setActiveView={setActiveView} />

      <main className="ml-72 p-8 relative">
        <header className="flex justify-between items-center mb-8">
          <div>
            <h1 className="text-3xl font-bold text-white">{viewTitles[activeView]?.title}</h1>
            <p className="text-slate-400 mt-1">{viewTitles[activeView]?.subtitle}</p>
          </div>
          <div className="flex items-center gap-4">
            <select className="bg-slate-800/50 border border-slate-700/50 rounded-xl px-4 py-2.5 text-sm text-slate-300 focus:outline-none focus:border-indigo-500/50">
              <option>Last 30 days</option>
              <option>Last 90 days</option>
              <option>This quarter</option>
              <option>This year</option>
            </select>
            <select className="bg-slate-800/50 border border-slate-700/50 rounded-xl px-4 py-2.5 text-sm text-slate-300 focus:outline-none focus:border-indigo-500/50">
              <option>All Teams</option>
              {sampleData.teams.map(t => <option key={t.id}>{t.name}</option>)}
            </select>
            <button className="p-2.5 bg-slate-800/50 border border-slate-700/50 rounded-xl text-slate-400 hover:text-white hover:border-indigo-500/50 transition-colors">
              🔔
            </button>
            <div className="w-10 h-10 bg-gradient-to-br from-indigo-500 to-purple-600 rounded-xl flex items-center justify-center text-white font-semibold">
              A
            </div>
          </div>
        </header>

        {renderView()}

        <footer className="mt-12 pt-6 border-t border-slate-800/50 text-center text-sm text-slate-500">
          <p>AEGIS v1.0.0 • AI Engineering Governance & Intelligence System</p>
        </footer>
      </main>
    </div>
  );
}
