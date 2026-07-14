import { Link } from 'react-router-dom';
import { Shield, Brain, MessageSquare, Heart, TrendingUp, Lock, Zap, BarChart3 } from 'lucide-react';
import { Button } from '../components/ui/Button';

export function LandingPage() {
  return (
    <div className="min-h-screen bg-white dark:bg-gray-900">
      <nav className="flex items-center justify-between px-6 py-4 border-b border-gray-200 dark:border-gray-800">
        <div className="flex items-center gap-2">
          <Shield className="text-blue-600" size={32} />
          <span className="text-xl font-bold text-gray-900 dark:text-white">FinRelief AI</span>
        </div>
        <div className="flex items-center gap-4">
          <Link to="/login">
            <Button variant="ghost">Login</Button>
          </Link>
          <Link to="/register">
            <Button>Get Started</Button>
          </Link>
        </div>
      </nav>

      <section className="px-6 py-20 text-center max-w-5xl mx-auto">
        <div className="inline-flex items-center gap-2 bg-blue-50 dark:bg-blue-900/30 text-blue-700 dark:text-blue-400 px-4 py-2 rounded-full text-sm font-medium mb-8">
          <Zap size={16} />
          AI-Powered Financial Recovery
        </div>
        <h1 className="text-5xl md:text-6xl font-bold text-gray-900 dark:text-white mb-6 leading-tight">
          Take Control of Your
          <span className="text-blue-600"> Financial Future</span>
        </h1>
        <p className="text-xl text-gray-600 dark:text-gray-400 mb-10 max-w-2xl mx-auto">
          Manage debt, analyze financial health, generate AI negotiation strategies,
          and receive personalized settlement recommendations.
        </p>
        <div className="flex items-center justify-center gap-4">
          <Link to="/register">
            <Button size="lg">Start Free Trial</Button>
          </Link>
          <Link to="/login">
            <Button variant="secondary" size="lg">Sign In</Button>
          </Link>
        </div>
      </section>

      <section className="px-6 py-20 bg-gray-50 dark:bg-gray-800/50">
        <div className="max-w-6xl mx-auto">
          <h2 className="text-3xl font-bold text-center text-gray-900 dark:text-white mb-12">
            Everything You Need for Debt Recovery
          </h2>
          <div className="grid md:grid-cols-3 gap-8">
            {[
              {
                icon: <Brain className="text-blue-600" size={24} />,
                title: 'AI Settlement Analysis',
                desc: 'Get personalized settlement recommendations powered by advanced AI algorithms.',
              },
              {
                icon: <MessageSquare className="text-purple-600" size={24} />,
                title: 'Negotiation Generator',
                desc: 'Generate professional settlement letters and negotiation emails with AI assistance.',
              },
              {
                icon: <Heart className="text-red-600" size={24} />,
                title: 'Financial Health Dashboard',
                desc: 'Track your financial health with comprehensive metrics and visual analytics.',
              },
              {
                icon: <BarChart3 className="text-green-600" size={24} />,
                title: 'Analytics & Insights',
                desc: 'Detailed analytics on debt distribution, stress levels, and recovery progress.',
              },
              {
                icon: <TrendingUp className="text-orange-600" size={24} />,
                title: 'Borrower Management',
                desc: 'Manage multiple borrowers with complete loan tracking and financial profiles.',
              },
              {
                icon: <Lock className="text-gray-600" size={24} />,
                title: 'Secure & Private',
                desc: 'Enterprise-grade security with JWT authentication and encrypted data.',
              },
            ].map((feature, i) => (
              <div key={i} className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-sm border border-gray-200 dark:border-gray-700">
                <div className="w-12 h-12 bg-gray-100 dark:bg-gray-700 rounded-lg flex items-center justify-center mb-4">
                  {feature.icon}
                </div>
                <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-2">{feature.title}</h3>
                <p className="text-gray-600 dark:text-gray-400">{feature.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      <section className="px-6 py-20 max-w-4xl mx-auto text-center">
        <h2 className="text-3xl font-bold text-gray-900 dark:text-white mb-6">
          Ready to Start Your Recovery?
        </h2>
        <p className="text-lg text-gray-600 dark:text-gray-400 mb-8">
          Join thousands who have successfully navigated their path to financial freedom.
        </p>
        <Link to="/register">
          <Button size="lg">Create Free Account</Button>
        </Link>
      </section>

      <footer className="px-6 py-8 border-t border-gray-200 dark:border-gray-800 text-center">
        <p className="text-sm text-gray-500 dark:text-gray-400">
          2026 FinRelief AI. All rights reserved. Built with care for your financial wellbeing.
        </p>
      </footer>
    </div>
  );
}
