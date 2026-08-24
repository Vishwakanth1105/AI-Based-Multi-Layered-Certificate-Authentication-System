import React from 'react';
import { useNavigate } from 'react-router-dom';
import { FileText, Calendar, CheckCircle, AlertTriangle, XCircle, Eye } from 'lucide-react';
import { format } from 'date-fns';

const CertificateCard = ({ certificate, onVerify, showActions = true }) => {
  const navigate = useNavigate();

  const getStatusBadge = () => {
    switch (certificate.status) {
      case 'verified':
        return (
          <span className="badge badge-success flex items-center space-x-1">
            <CheckCircle className="h-3 w-3" />
            <span>Verified</span>
          </span>
        );
      case 'processing':
        return (
          <span className="badge badge-info flex items-center space-x-1">
            <div className="animate-spin rounded-full h-3 w-3 border-b-2 border-primary-700" />
            <span>Processing</span>
          </span>
        );
      case 'rejected':
        return (
          <span className="badge badge-danger flex items-center space-x-1">
            <XCircle className="h-3 w-3" />
            <span>Rejected</span>
          </span>
        );
      default:
        return (
          <span className="badge badge-warning flex items-center space-x-1">
            <AlertTriangle className="h-3 w-3" />
            <span>Uploaded</span>
          </span>
        );
    }
  };

  const handleViewReport = () => {
    navigate(`/reports/${certificate.certificate_id}`);
  };

  return (
    <div className="card hover:shadow-md transition-shadow">
      <div className="flex items-start justify-between mb-4">
        <div className="flex items-center space-x-3">
          <div className="p-2 bg-primary-100 rounded-lg">
            <FileText className="h-6 w-6 text-primary-600" />
          </div>
          <div>
            <h3 className="font-semibold text-gray-900">{certificate.file_name || 'Untitled Certificate'}</h3>
            <div className="flex items-center space-x-2 text-sm text-gray-500 mt-1">
              <Calendar className="h-4 w-4" />
              <span>{format(new Date(certificate.upload_date), 'MMM dd, yyyy')}</span>
            </div>
          </div>
        </div>
        {getStatusBadge()}
      </div>

      {showActions && (
        <div className="flex space-x-2 mt-4">
          {certificate.status === 'uploaded' && (
            <button
              onClick={() => onVerify(certificate.certificate_id)}
              className="btn btn-primary flex-1 text-sm"
            >
              Verify Now
            </button>
          )}
          {(certificate.status === 'verified' || certificate.status === 'rejected') && (
            <button
              onClick={handleViewReport}
              className="btn btn-primary flex-1 text-sm flex items-center justify-center space-x-1"
            >
              <Eye className="h-4 w-4" />
              <span>View Report</span>
            </button>
          )}
        </div>
      )}
    </div>
  );
};

export default CertificateCard;
