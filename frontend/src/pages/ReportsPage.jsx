import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { FileCheck, Eye, Calendar, CheckCircle, XCircle, AlertCircle } from 'lucide-react';
import { reportsAPI } from '../services/api';

const ReportsPage = () => {
  const navigate = useNavigate();
  const [reports, setReports] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchReports();
  }, []);

  const fetchReports = async () => {
    try {
      setLoading(true);
      setError('');
      const response = await reportsAPI.getAll();
      setReports(response.data);
    } catch (err) {
      console.error('Error fetching reports:', err);
      setError(err.response?.data?.detail || 'Failed to fetch reports');
    } finally {
      setLoading(false);
    }
  };

  const getResultIcon = (result) => {
    switch (result) {
      case 'Authentic':
        return <CheckCircle className="h-6 w-6 text-success-600" />;
      case 'Suspicious':
        return <AlertCircle className="h-6 w-6 text-warning-600" />;
      case 'Tampered':
        return <XCircle className="h-6 w-6 text-danger-600" />;
      default:
        return <FileCheck className="h-6 w-6 text-gray-600" />;
    }
  };

  const getResultColor = (result) => {
    switch (result) {
      case 'Authentic':
        return 'bg-success-100 text-success-800 border-success-200';
      case 'Suspicious':
        return 'bg-warning-100 text-warning-800 border-warning-200';
      case 'Tampered':
        return 'bg-danger-100 text-danger-800 border-danger-200';
      default:
        return 'bg-gray-100 text-gray-800 border-gray-200';
    }
  };

  const formatDate = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading reports...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900 flex items-center gap-2">
            <FileCheck className="h-8 w-8 text-primary-600" />
            Verification Reports
          </h1>
          <p className="mt-2 text-gray-600">
            View all your certificate verification reports
          </p>
        </div>

        {/* Error Message */}
        {error && (
          <div className="mb-6 bg-danger-50 border border-danger-200 text-danger-700 px-4 py-3 rounded-lg">
            {error}
          </div>
        )}

        {/* Reports List */}
        {reports.length === 0 ? (
          <div className="bg-white rounded-lg shadow-sm p-12 text-center">
            <FileCheck className="h-16 w-16 text-gray-400 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-900 mb-2">No Reports Yet</h3>
            <p className="text-gray-600 mb-4">
              You haven&apos;t verified any certificates yet.
            </p>
            <button
              onClick={() => navigate('/dashboard')}
              className="btn btn-primary"
            >
              Go to Dashboard
            </button>
          </div>
        ) : (
          <div className="space-y-4">
            {reports.map((report) => (
              <div
                key={report.report_id}
                className="bg-white rounded-lg shadow-sm border border-gray-200 hover:shadow-md transition-shadow"
              >
                <div className="p-6">
                  <div className="flex items-start justify-between">
                    <div className="flex items-start space-x-4 flex-1">
                      <div className="flex-shrink-0">
                        {getResultIcon(report.result)}
                      </div>
                      <div className="flex-1">
                        <div className="flex items-center gap-3 mb-2">
                          <h3 className="text-lg font-semibold text-gray-900">
                            Certificate Verification Report
                          </h3>
                          <span
                            className={`px-3 py-1 rounded-full text-sm font-medium border ${getResultColor(
                              report.result
                            )}`}
                          >
                            {report.result}
                          </span>
                        </div>
                        
                        <div className="flex items-center text-sm text-gray-600 mb-3">
                          <Calendar className="h-4 w-4 mr-1" />
                          {formatDate(report.created_at)}
                        </div>

                        <div className="mb-4">
                          <div className="flex items-center gap-2 mb-1">
                            <span className="text-sm font-medium text-gray-700">
                              Confidence Score:
                            </span>
                            <span className="text-sm font-semibold text-primary-600">
                              {(report.confidence_score * 100).toFixed(1)}%
                            </span>
                          </div>
                          <div className="w-full bg-gray-200 rounded-full h-2">
                            <div
                              className={`h-2 rounded-full ${
                                report.confidence_score > 0.8
                                  ? 'bg-success-600'
                                  : report.confidence_score > 0.5
                                  ? 'bg-warning-600'
                                  : 'bg-danger-600'
                              }`}
                              style={{ width: `${report.confidence_score * 100}%` }}
                            ></div>
                          </div>
                        </div>

                        <p className="text-gray-700 line-clamp-2">
                          {report.explanation?.split('\n')[0] || 'No explanation available'}
                        </p>
                      </div>
                    </div>

                    <button
                      onClick={() => navigate(`/reports/${report.certificate_id}`)}
                      className="btn btn-secondary flex items-center gap-2 ml-4"
                    >
                      <Eye className="h-4 w-4" />
                      View Details
                    </button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default ReportsPage;
