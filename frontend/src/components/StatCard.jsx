import React from 'react';
import { Users, FileCheck, CheckCircle, AlertTriangle } from 'lucide-react';

const StatCard = ({ title, value, icon: Icon, change, color = 'primary' }) => {
  const colorClasses = {
    primary: 'bg-primary-100 text-primary-600',
    success: 'bg-success-100 text-success-600',
    warning: 'bg-warning-100 text-warning-600',
    danger: 'bg-danger-100 text-danger-600',
    info: 'bg-blue-100 text-blue-600',
  };

  return (
    <div className="card">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-sm font-medium text-gray-600 mb-1">{title}</p>
          <p className="text-3xl font-bold text-gray-900">{value}</p>
          {change && (
            <p className="text-sm text-gray-500 mt-2">
              {change > 0 ? '+' : ''}{change}% from last month
            </p>
          )}
        </div>
        <div className={`p-3 rounded-lg ${colorClasses[color]}`}>
          <Icon className="h-8 w-8" />
        </div>
      </div>
    </div>
  );
};

export const DashboardStats = ({ stats }) => {
  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
      <StatCard
        title="Total Users"
        value={stats?.total_users || 0}
        icon={Users}
        color="primary"
      />
      <StatCard
        title="Total Certificates"
        value={stats?.total_certificates || 0}
        icon={FileCheck}
        color="info"
      />
      <StatCard
        title="Authentic"
        value={stats?.authentic_count || 0}
        icon={CheckCircle}
        color="success"
      />
      <StatCard
        title="Suspicious/Tampered"
        value={(stats?.suspicious_count || 0) + (stats?.tampered_count || 0)}
        icon={AlertTriangle}
        color="warning"
      />
    </div>
  );
};

export default StatCard;
