import { useState, useEffect } from 'react';
import { useForm } from 'react-hook-form';
import { Heart } from 'lucide-react';
import {
  RadarChart, PolarGrid, PolarAngleAxis, PolarRadiusAxis, Radar,
  ResponsiveContainer, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip,
} from 'recharts';
import toast from 'react-hot-toast';
import { financialService } from '../services/financialService';
import { borrowerService } from '../services/borrowerService';
import { Button } from '../components/ui/Button';
import { Input } from '../components/ui/Input';
import { Select } from '../components/ui/Select';
import { Card } from '../components/ui/Card';
import type { Borrower, FinancialHealth } from '../types';

interface HealthForm {
  borrower_id: number;
  monthly_income: number;
  monthly_expenses: number;
  total_emi: number;
  savings: number;
}

export function FinancialHealthPage() {
  const [borrowers, setBorrowers] = useState<Borrower[]>([]);
  const [result, setResult] = useState<FinancialHealth | null>(null);
  const [loading, setLoading] = useState(false);
  const { register, handleSubmit, formState: { errors } } = useForm<HealthForm>({
    defaultValues: {
      monthly_income: 5000,
      monthly_expenses: 2000,
      total_emi: 1500,
      savings: 1500,
    },
  });

  useEffect(() => {
    borrowerService.list(1, 100).then((data) => setBorrowers(data.items));
  }, []);

  const onSubmit = async (data: HealthForm) => {
    setLoading(true);
    try {
      const res = await financialService.assess(data);
      setResult(res);
      toast.success('Assessment complete');
    } catch {
      toast.error('Assessment failed');
    } finally {
      setLoading(false);
    }
  };

  const borrowerOptions = borrowers.map((b) => ({
    value: b.id,
    label: `${b.first_name} ${b.last_name}`,
  }));

  const radarData = result ? [
    { metric: 'Health Score', value: result.financial_health_score },
    { metric: 'Stress Score', value: 100 - result.financial_stress_score },
    { metric: 'Settlement Prob', value: result.settlement_probability },
    { metric: 'Savings Rate', value: Math.min(100, (result.monthly_savings / result.monthly_income) * 100) },
    { metric: 'DTI (inverted)', value: Math.max(0, 100 - result.debt_to_income_ratio) },
  ] : [];

  const barData = result ? [
    { name: 'Income', value: result.monthly_income, fill: '#2563eb' },
    { name: 'Expenses', value: result.monthly_expenses, fill: '#dc2626' },
    { name: 'EMI', value: result.total_emi, fill: '#d97706' },
    { name: 'Savings', value: result.monthly_savings, fill: '#059669' },
  ] : [];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900 dark:text-white flex items-center gap-2">
          <Heart className="text-red-600" size={28} />
          Financial Health Assessment
        </h1>
        <p className="text-gray-600 dark:text-gray-400">Comprehensive analysis of your financial wellbeing</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <Card title="Assessment Input" className="lg:col-span-1">
          <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
            <Select
              label="Borrower"
              options={borrowerOptions}
              error={errors.borrower_id?.message}
              {...register('borrower_id', { required: 'Select a borrower', valueAsNumber: true })}
            />
            <Input
              label="Monthly Income ($)"
              type="number"
              step="0.01"
              error={errors.monthly_income?.message}
              {...register('monthly_income', { required: 'Required', valueAsNumber: true, min: { value: 0.01, message: 'Must be positive' } })}
            />
            <Input
              label="Monthly Expenses ($)"
              type="number"
              step="0.01"
              error={errors.monthly_expenses?.message}
              {...register('monthly_expenses', { required: 'Required', valueAsNumber: true, min: { value: 0, message: 'Cannot be negative' } })}
            />
            <Input
              label="Total EMI ($)"
              type="number"
              step="0.01"
              error={errors.total_emi?.message}
              {...register('total_emi', { required: 'Required', valueAsNumber: true, min: { value: 0, message: 'Cannot be negative' } })}
            />
            <Input
              label="Monthly Savings ($)"
              type="number"
              step="0.01"
              helperText="Income - Expenses - EMI"
              {...register('savings', { valueAsNumber: true })}
            />
            <Button type="submit" isLoading={loading} className="w-full">
              Run Assessment
            </Button>
          </form>
        </Card>

        <div className="lg:col-span-2 space-y-6">
          {result ? (
            <>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                {[
                  { label: 'Health Score', value: `${result.financial_health_score}/100`, color: result.financial_health_score > 60 ? 'text-green-600' : result.financial_health_score > 30 ? 'text-orange-600' : 'text-red-600' },
                  { label: 'Stress Level', value: `${result.financial_stress_score}/100`, color: result.financial_stress_score < 40 ? 'text-red-600' : result.financial_stress_score < 60 ? 'text-orange-600' : 'text-green-600' },
                  { label: 'DTI Ratio', value: `${result.debt_to_income_ratio}%`, color: result.debt_to_income_ratio > 50 ? 'text-red-600' : result.debt_to_income_ratio > 36 ? 'text-orange-600' : 'text-green-600' },
                  { label: 'Settlement Prob', value: `${result.settlement_probability}%`, color: 'text-blue-600' },
                ].map((stat, i) => (
                  <div key={i} className="bg-white dark:bg-gray-800 rounded-xl border border-gray-200 dark:border-gray-700 p-4 text-center">
                    <p className="text-xs text-gray-500 dark:text-gray-400">{stat.label}</p>
                    <p className={`text-xl font-bold mt-1 ${stat.color}`}>{stat.value}</p>
                  </div>
                ))}
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <Card title="Financial Radar">
                  <ResponsiveContainer width="100%" height={300}>
                    <RadarChart data={radarData}>
                      <PolarGrid />
                      <PolarAngleAxis dataKey="metric" tick={{ fontSize: 12 }} />
                      <PolarRadiusAxis tick={{ fontSize: 10 }} />
                      <Radar name="Score" dataKey="value" stroke="#2563eb" fill="#2563eb" fillOpacity={0.3} />
                    </RadarChart>
                  </ResponsiveContainer>
                </Card>

                <Card title="Income Breakdown">
                  <ResponsiveContainer width="100%" height={300}>
                    <BarChart data={barData}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
                      <XAxis dataKey="name" stroke="#9ca3af" fontSize={12} />
                      <YAxis stroke="#9ca3af" fontSize={12} />
                      <Tooltip />
                      <Bar dataKey="value" radius={[4, 4, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </Card>
              </div>

              <Card title="Recommendations">
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  <div className="p-4 bg-blue-50 dark:bg-blue-900/20 rounded-lg">
                    <p className="text-sm font-medium text-blue-800 dark:text-blue-400">Settlement Offer</p>
                    <p className="text-lg font-bold text-blue-600 mt-1">{result.recommended_settlement_pct}%</p>
                    <p className="text-xs text-blue-600/70 mt-1">of outstanding amount</p>
                  </div>
                  <div className="p-4 bg-green-50 dark:bg-green-900/20 rounded-lg">
                    <p className="text-sm font-medium text-green-800 dark:text-green-400">Monthly Payment</p>
                    <p className="text-lg font-bold text-green-600 mt-1">${result.recommended_monthly_payment.toLocaleString()}</p>
                    <p className="text-xs text-green-600/70 mt-1">recommended amount</p>
                  </div>
                  <div className="p-4 bg-purple-50 dark:bg-purple-900/20 rounded-lg">
                    <p className="text-sm font-medium text-purple-800 dark:text-purple-400">Repayment Period</p>
                    <p className="text-lg font-bold text-purple-600 mt-1">{result.suggested_repayment_months} months</p>
                    <p className="text-xs text-purple-600/70 mt-1">suggested timeline</p>
                  </div>
                </div>
              </Card>
            </>
          ) : (
            <Card>
              <div className="text-center py-16">
                <Heart size={48} className="mx-auto text-gray-300 dark:text-gray-600 mb-4" />
                <p className="text-gray-500 dark:text-gray-400">
                  Select a borrower and fill in financial details to run an assessment
                </p>
              </div>
            </Card>
          )}
        </div>
      </div>
    </div>
  );
}
