import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { reportsAPI, certificatesAPI } from '../services/api';
import Loading from '../components/Loading';
import Alert from '../components/Alert';
import { ArrowLeft, Calendar, TrendingUp, FileText, CheckCircle, AlertTriangle, XCircle } from 'lucide-react';
import { format } from 'date-fns';

const ReportDetailPage = () => {
  const { certificateId } = useParams();
  const navigate = useNavigate();
  const [report, setReport] = useState(null);
  const [certificate, setCertificate] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchReport();
    // eslint-disable-next-line react-hooks/exhaustive-deps -- fetchReport closes over certificateId, which is the only dependency
  }, [certificateId]);

  const fetchReport = async () => {
    try {
      const [reportRes, certRes] = await Promise.all([
        reportsAPI.getByCertificate(certificateId),
        certificatesAPI.getById(certificateId),
      ]);
      setReport(reportRes.data);
      setCertificate(certRes.data);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to load report');
    } finally {
      setLoading(false);
    }
  };

  if (loading) return <Loading fullScreen />;
  if (error) return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-4xl mx-auto px-4">
        <Alert type="error" message={error} />
        <button onClick={() => navigate('/dashboard')} className="btn btn-secondary mt-4">
          Back to Dashboard
        </button>
      </div>
    </div>
  );

  const getResultIcon = () => {
    switch (report.result) {
      case 'Authentic':
        return <CheckCircle className="h-20 w-20 text-success-600" />;
      case 'Suspicious':
        return <AlertTriangle className="h-20 w-20 text-warning-600" />;
      case 'Tampered':
        return <XCircle className="h-20 w-20 text-danger-600" />;
      default:
        return null;
    }
  };

  const getResultColor = () => {
    switch (report.result) {
      case 'Authentic':
        return 'bg-success-50 border-success-200 text-success-900';
      case 'Suspicious':
        return 'bg-warning-50 border-warning-200 text-warning-900';
      case 'Tampered':
        return 'bg-danger-50 border-danger-200 text-danger-900';
      default:
        return 'bg-gray-50 border-gray-200 text-gray-900';
    }
  };

  const extractedData = (() => {
    if (!report?.extracted_data) return {};
    try {
      const parsed = JSON.parse(report.extracted_data);
      return typeof parsed === 'object' && parsed !== null ? parsed : {};
    } catch {
      return {};
    }
  })();

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-4xl mx-auto px-4">
        <button
          onClick={() => navigate('/dashboard')}
          className="flex items-center space-x-2 text-gray-600 hover:text-gray-900 mb-6"
        >
          <ArrowLeft className="h-5 w-5" />
          <span>Back to Dashboard</span>
        </button>

        {/* Result Header */}
        <div className={`card border-2 ${getResultColor()} mb-8`}>
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-6">
              {getResultIcon()}
              <div>
                <h1 className="text-3xl font-bold mb-2">Verification Result: {report.result}</h1>
                <div className="flex items-center space-x-4 text-sm">
                  <div className="flex items-center space-x-1">
                    <Calendar className="h-4 w-4" />
                    <span>{format(new Date(report.created_at), 'PPP')}</span>
                  </div>
                  <div className="flex items-center space-x-1">
                    <TrendingUp className="h-4 w-4" />
                    <span className="font-medium">
                      Confidence: {(report.confidence_score * 100).toFixed(1)}%
                    </span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Certificate Info */}
        <div className="card mb-8">
          <h2 className="text-xl font-bold text-gray-900 mb-4 flex items-center space-x-2">
            <FileText className="h-6 w-6 text-primary-600" />
            <span>Certificate Information</span>
          </h2>
          <dl className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <dt className="text-sm font-medium text-gray-600">File Name</dt>
              <dd className="mt-1 text-sm text-gray-900">{certificate?.file_name || 'N/A'}</dd>
            </div>
            <div>
              <dt className="text-sm font-medium text-gray-600">Upload Date</dt>
              <dd className="mt-1 text-sm text-gray-900">
                {format(new Date(certificate?.upload_date), 'PPP')}
              </dd>
            </div>
          </dl>
        </div>

        {/* Extracted Data */}
        {extractedData && Object.keys(extractedData).length > 0 && (
          <div className="card mb-8">
            <h2 className="text-xl font-bold text-gray-900 mb-4">Extracted Information</h2>
            <dl className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {extractedData.name && (
                <div>
                  <dt className="text-sm font-medium text-gray-600">Candidate Name</dt>
                  <dd className="mt-1 text-sm text-gray-900">{extractedData.name}</dd>
                </div>
              )}
              {extractedData.institution && (
                <div>
                  <dt className="text-sm font-medium text-gray-600">Institution</dt>
                  <dd className="mt-1 text-sm text-gray-900">{extractedData.institution}</dd>
                </div>
              )}
              {extractedData.degree && (
                <div>
                  <dt className="text-sm font-medium text-gray-600">Degree/Qualification</dt>
                  <dd className="mt-1 text-sm text-gray-900">{extractedData.degree}</dd>
                </div>
              )}
              {extractedData.date && (
                <div>
                  <dt className="text-sm font-medium text-gray-600">Issue Date</dt>
                  <dd className="mt-1 text-sm text-gray-900">{extractedData.date}</dd>
                </div>
              )}
              {extractedData.registration_number && (
                <div>
                  <dt className="text-sm font-medium text-gray-600">Registration Number</dt>
                  <dd className="mt-1 text-sm text-gray-900">{extractedData.registration_number}</dd>
                </div>
              )}
            </dl>
          </div>
        )}

        {/* Detailed Explanation */}
        <div className="card">
          <h2 className="text-xl font-bold text-gray-900 mb-4">Detailed Analysis</h2>
          <div className="prose prose-sm max-w-none">
            <p className="text-gray-700 whitespace-pre-wrap">{report.explanation}</p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ReportDetailPage;
