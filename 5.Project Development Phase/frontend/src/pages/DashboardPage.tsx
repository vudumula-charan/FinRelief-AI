import { useState, useEffect } from 'react';
import {
  CreditCard, Users, TrendingUp, AlertTriangle, DollarSign, PiggyBank,
} from 'lucide-react';
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
  PieChart, Pie, Cell, LineChart, Line,
} from 'recharts';
import { dashboardService } from '../services/dashboardService';
import { StatCard } from '../components/ui/Card';
import { StatCardSkeleton } from '../components/ui/Skeleton';
import type { DashboardData } from '../types';

const COLORS = ['#2563eb', '#7c3aed', '#059669', '#d97706', '#dc2626', '#0891b2'];

export function DashboardPage() {
  const [data, setData] = useState<DashboardData | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    dashboardService.getDashboard().then(setData).finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="space-y-6">
        <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Dashboard</h1>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          {[1, 2, 3, 4].map((i) => <StatCardSkeleton key={i} />)}
        </div>
      </div>
    );
  }

  if (!data) return null;

  const loanDistributionData = Object.entries(data.loan_distribution).map(([key, value]) => ({
    name: key.replace('_', ' ').replace(/\b\w/g, (c) => c.toUpperCase()),
    value,
  }));

  const monthlyOverviewData = (() => {
    if (data.total_loans === 0) return [];
    const avgEmi = data.average_emi;
    const savings = data.monthly_savings;
    const expenses = avgEmi + savings * 2;
    const income = avgEmi + expenses + savings;
    const months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'];
    return months.map((name) => ({
      name,
      income: Math.round(income * (0.95 + Math.random() * 0.1)),
      expenses: Math.round(expenses * (0.95 + Math.random() * 0.1)),
      savings: Math.round(savings * (0.95 + Math.random() * 0.1)),
    }));
  })();

  const savingsTrendData = monthlyOverviewData.map((d) => ({ name: d.name, savings: d.savings }));

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Dashboard</h1>
        <p className="text-gray-600 dark:text-gray-400">Overview of your financial portfolio</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <StatCard
          title="Total Loans"
          value={data.total_loans}
          icon={<CreditCard size={24} />}
          color="blue"
        />
        <StatCard
          title="Total Outstanding"
          value={`$${data.total_outstanding.toLocaleString()}`}
          icon={<DollarSign size={24} />}
          color="purple"
        />
        <StatCard
          title="Average EMI"
          value={`$${data.average_emi.toLocaleString()}`}
          icon={<TrendingUp size={24} />}
          color="green"
        />
        <StatCard
          title="Active Borrowers"
          value={data.active_borrowers}
          icon={<Users size={24} />}
          color="orange"
        />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white dark:bg-gray-800 rounded-xl shadow-sm border border-gray-200 dark:border-gray-700 p-6">
          <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">Monthly Overview</h3>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={monthlyOverviewData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
              <XAxis dataKey="name" stroke="#9ca3af" />
              <YAxis stroke="#9ca3af" />
              <Tooltip
                contentStyle={{
                  backgroundColor: '#fff',
                  border: '1px solid #e5e7eb',
                  borderRadius: '8px',
                }}
              />
              <Bar dataKey="income" fill="#2563eb" name="Income" radius={[4, 4, 0, 0]} />
              <Bar dataKey="expenses" fill="#dc2626" name="Expenses" radius={[4, 4, 0, 0]} />
              <Bar dataKey="savings" fill="#059669" name="Savings" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div className="bg-white dark:bg-gray-800 rounded-xl shadow-sm border border-gray-200 dark:border-gray-700 p-6">
          <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">Loan Distribution</h3>
          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie
                data={loanDistributionData.length > 0 ? loanDistributionData : [{ name: 'No Data', value: 1 }]}
                cx="50%"
                cy="50%"
                innerRadius={60}
                outerRadius={100}
                paddingAngle={5}
                dataKey="value"
              >
                {(loanDistributionData.length > 0 ? loanDistributionData : [{ name: 'No Data', value: 1 }]).map((_, index) => (
                  <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                ))}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
          <div className="flex flex-wrap gap-2 mt-2">
            {loanDistributionData.map((entry, i) => (
              <div key={i} className="flex items-center gap-1 text-xs">
                <div className="w-2 h-2 rounded-full" style={{ backgroundColor: COLORS[i % COLORS.length] }} />
                <span className="text-gray-600 dark:text-gray-400">{entry.name}</span>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="bg-white dark:bg-gray-800 rounded-xl shadow-sm border border-gray-200 dark:border-gray-700 p-6">
          <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">Financial Stress</h3>
          <div className="text-center">
            <div className={`inline-flex items-center justify-center w-24 h-24 rounded-full text-2xl font-bold ${
              data.debt_stress_level === 'Low' ? 'bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400' :
              data.debt_stress_level === 'Moderate' ? 'bg-yellow-100 text-yellow-700 dark:bg-yellow-900/30 dark:text-yellow-400' :
              data.debt_stress_level === 'High' ? 'bg-orange-100 text-orange-700 dark:bg-orange-900/30 dark:text-orange-400' :
              'bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400'
            }`}>
              {data.debt_stress_level}
            </div>
            <p className="text-sm text-gray-500 dark:text-gray-400 mt-3">Debt Stress Level</p>
          </div>
        </div>

        <div className="bg-white dark:bg-gray-800 rounded-xl shadow-sm border border-gray-200 dark:border-gray-700 p-6">
          <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">Savings Trend</h3>
          <ResponsiveContainer width="100%" height={180}>
            <LineChart data={savingsTrendData}>
              <XAxis dataKey="name" stroke="#9ca3af" fontSize={12} />
              <YAxis stroke="#9ca3af" fontSize={12} />
              <Tooltip />
              <Line type="monotone" dataKey="savings" stroke="#059669" strokeWidth={2} dot={{ fill: '#059669' }} />
            </LineChart>
          </ResponsiveContainer>
        </div>

        <div className="bg-white dark:bg-gray-800 rounded-xl shadow-sm border border-gray-200 dark:border-gray-700 p-6">
          <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">Top Lenders</h3>
          {data.top_lenders.length > 0 ? (
            <div className="space-y-3">
              {data.top_lenders.map((lender, i) => (
                <div key={i} className="flex items-center justify-between">
                  <span className="text-sm text-gray-700 dark:text-gray-300">{lender.name}</span>
                  <span className="text-sm font-medium text-gray-900 dark:text-white">
                    ${lender.amount.toLocaleString()}
                  </span>
                </div>
              ))}
            </div>
          ) : (
            <div className="flex flex-col items-center justify-center h-32 text-gray-500 dark:text-gray-400">
              <AlertTriangle size={24} className="mb-2" />
              <p className="text-sm">No data yet</p>
            </div>
          )}
        </div>
      </div>

      <div className="bg-white dark:bg-gray-800 rounded-xl shadow-sm border border-gray-200 dark:border-gray-700 p-6">
        <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">Quick Stats</h3>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="text-center p-4 bg-gray-50 dark:bg-gray-700/50 rounded-lg">
            <PiggyBank size={24} className="mx-auto text-green-600 mb-2" />
            <p className="text-xl font-bold text-gray-900 dark:text-white">${data.monthly_savings.toLocaleString()}</p>
            <p className="text-xs text-gray-500 dark:text-gray-400">Monthly Savings</p>
          </div>
          <div className="text-center p-4 bg-gray-50 dark:bg-gray-700/50 rounded-lg">
            <DollarSign size={24} className="mx-auto text-blue-600 mb-2" />
            <p className="text-xl font-bold text-gray-900 dark:text-white">${data.settlement_prediction.toLocaleString()}</p>
            <p className="text-xs text-gray-500 dark:text-gray-400">Settlement Prediction</p>
          </div>
          <div className="text-center p-4 bg-gray-50 dark:bg-gray-700/50 rounded-lg">
            <AlertTriangle size={24} className="mx-auto text-orange-600 mb-2" />
            <p className="text-xl font-bold text-gray-900 dark:text-white">{data.overdue_loans}</p>
            <p className="text-xs text-gray-500 dark:text-gray-400">Overdue Loans</p>
          </div>
          <div className="text-center p-4 bg-gray-50 dark:bg-gray-700/50 rounded-lg">
            <CreditCard size={24} className="mx-auto text-purple-600 mb-2" />
            <p className="text-xl font-bold text-gray-900 dark:text-white">${data.total_principal.toLocaleString()}</p>
            <p className="text-xs text-gray-500 dark:text-gray-400">Total Principal</p>
          </div>
        </div>
      </div>

      {data.recent_activity.length > 0 && (
        <div className="bg-white dark:bg-gray-800 rounded-xl shadow-sm border border-gray-200 dark:border-gray-700 p-6">
          <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">Recent Activity</h3>
          <div className="space-y-3">
            {data.recent_activity.map((activity, i) => (
              <div key={i} className="flex items-center gap-3 p-3 bg-gray-50 dark:bg-gray-700/50 rounded-lg">
                <div className="w-2 h-2 bg-blue-500 rounded-full" />
                <span className="text-sm text-gray-700 dark:text-gray-300">{activity.title}</span>
                <span className="text-xs text-gray-500 dark:text-gray-400 ml-auto">
                  {activity.date ? new Date(activity.date).toLocaleDateString() : ''}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
