import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { certificatesAPI, verifyAPI } from '../services/api';
import UploadCard from '../components/UploadCard';
import CertificateCard from '../components/CertificateCard';
import Loading from '../components/Loading';
import Alert from '../components/Alert';
import { FileCheck, Upload as UploadIcon } from 'lucide-react';

const DashboardPage = () => {
  const { user } = useAuth();
  const navigate = useNavigate();
  const [certificates, setCertificates] = useState([]);
  const [loading, setLoading] = useState(true);
  const [verifying, setVerifying] = useState(null);
  const [alert, setAlert] = useState(null);

  useEffect(() => {
    fetchCertificates();
  }, []);

  const fetchCertificates = async () => {
    try {
      const response = await certificatesAPI.getAll();
      setCertificates(response.data);
    } catch (error) {
      console.error('Error fetching certificates:', error);
      setAlert({ type: 'error', message: 'Failed to load certificates' });
    } finally {
      setLoading(false);
    }
  };

  const handleUploadSuccess = () => {
    setAlert({ type: 'success', message: 'Certificate uploaded successfully!' });
    fetchCertificates();
  };

  const handleVerify = async (certificateId) => {
    setVerifying(certificateId);
    setAlert(null);

    try {
      await verifyAPI.verify(certificateId);
      setAlert({
        type: 'success',
        message: 'Verification complete! Redirecting to report...',
      });
      
      setTimeout(() => {
        navigate(`/reports/${certificateId}`);
      }, 1500);
    } catch (error) {
      setAlert({
        type: 'error',
        message: error.response?.data?.detail || 'Verification failed',
      });
    } finally {
      setVerifying(null);
      fetchCertificates();
    }
  };

  if (loading) {
    return <Loading fullScreen />;
  }

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900">
            Welcome back, {user?.name}!
          </h1>
          <p className="mt-2 text-gray-600">
            Upload and verify certificates with AI-powered analysis
          </p>
        </div>

        {alert && (
          <Alert
            type={alert.type}
            message={alert.message}
            onClose={() => setAlert(null)}
          />
        )}

        {/* Upload Section */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8 mb-8">
          <div className="lg:col-span-1">
            <UploadCard onUploadSuccess={handleUploadSuccess} />
          </div>

          {/* Stats */}
          <div className="lg:col-span-2 grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="card">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-gray-600">Total Uploads</p>
                  <p className="text-3xl font-bold text-gray-900 mt-2">
                    {certificates.length}
                  </p>
                </div>
                <div className="p-3 bg-primary-100 rounded-lg">
                  <UploadIcon className="h-8 w-8 text-primary-600" />
                </div>
              </div>
            </div>

            <div className="card">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-gray-600">Verified</p>
                  <p className="text-3xl font-bold text-gray-900 mt-2">
                    {certificates.filter((c) => c.status === 'verified').length}
                  </p>
                </div>
                <div className="p-3 bg-success-100 rounded-lg">
                  <FileCheck className="h-8 w-8 text-success-600" />
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Certificates List */}
        <div>
          <h2 className="text-2xl font-bold text-gray-900 mb-6">Your Certificates</h2>
          {certificates.length === 0 ? (
            <div className="card text-center py-12">
              <UploadIcon className="mx-auto h-16 w-16 text-gray-400 mb-4" />
              <h3 className="text-lg font-medium text-gray-900 mb-2">
                No certificates yet
              </h3>
              <p className="text-gray-600">
                Upload your first certificate to get started with AI verification
              </p>
            </div>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {certificates.map((certificate) => (
                <CertificateCard
                  key={certificate.certificate_id}
                  certificate={certificate}
                  onVerify={handleVerify}
                  showActions={true}
                />
              ))}
            </div>
          )}
        </div>

        {verifying && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
            <div className="bg-white rounded-lg p-8 max-w-md text-center">
              <Loading size="lg" />
              <p className="mt-4 text-lg font-medium text-gray-900">
                Verifying Certificate...
              </p>
              <p className="mt-2 text-sm text-gray-600">
                Our AI is analyzing the document. This may take a few seconds.
              </p>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default DashboardPage;
