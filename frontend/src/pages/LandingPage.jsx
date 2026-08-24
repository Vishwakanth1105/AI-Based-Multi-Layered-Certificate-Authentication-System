import React from 'react';
import { Link } from 'react-router-dom';
import { Shield, CheckCircle, Zap, Lock, Brain, FileCheck } from 'lucide-react';

const LandingPage = () => {
  return (
    <div className="min-h-screen bg-gradient-to-b from-primary-50 to-white">
      {/* Hero Section */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-20 pb-16">
        <div className="text-center">
          <h1 className="text-5xl md:text-6xl font-bold text-gray-900 mb-6">
            AI-Powered Certificate
            <span className="block text-primary-600">Verification for Recruiters</span>
          </h1>
          <p className="text-xl text-gray-600 mb-8 max-w-3xl mx-auto">
            Verify academic and professional certificates in seconds using advanced AI, OCR, 
            and machine learning. Protect your organization from credential fraud.
          </p>
          <div className="flex justify-center space-x-4">
            <Link to="/register" className="btn btn-primary text-lg px-8 py-3">
              Get Started Free
            </Link>
            <Link to="/login" className="btn btn-secondary text-lg px-8 py-3">
              Sign In
            </Link>
          </div>
        </div>

        {/* Features Grid */}
        <div className="mt-20 grid grid-cols-1 md:grid-cols-3 gap-8">
          <FeatureCard
            icon={Brain}
            title="AI-Powered Detection"
            description="Advanced machine learning algorithms detect tampering and forgery with high accuracy"
          />
          <FeatureCard
            icon={Zap}
            title="Instant Verification"
            description="Get detailed verification reports in seconds, not days"
          />
          <FeatureCard
            icon={Lock}
            title="Secure & Compliant"
            description="Enterprise-grade security with role-based access and audit logging"
          />
          <FeatureCard
            icon={FileCheck}
            title="OCR Technology"
            description="Extract and validate text from PDFs and images automatically"
          />
          <FeatureCard
            icon={Shield}
            title="Multi-Layer Analysis"
            description="Visual, contextual, and ML-based checks for comprehensive verification"
          />
          <FeatureCard
            icon={CheckCircle}
            title="Explainable Results"
            description="Understand exactly why a certificate was flagged or verified"
          />
        </div>
      </div>

      {/* How It Works */}
      <div className="bg-white py-16">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <h2 className="text-3xl font-bold text-center text-gray-900 mb-12">
            How It Works
          </h2>
          <div className="grid grid-cols-1 md:grid-cols-4 gap-8">
            <Step number="1" title="Upload" description="Upload certificate PDF or image" />
            <Step number="2" title="Extract" description="AI extracts text and metadata" />
            <Step number="3" title="Analyze" description="ML model detects anomalies" />
            <Step number="4" title="Report" description="Get detailed verification report" />
          </div>
        </div>
      </div>

      {/* CTA Section */}
      <div className="bg-primary-600 py-16">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <h2 className="text-3xl font-bold text-white mb-4">
            Ready to Verify Certificates?
          </h2>
          <p className="text-xl text-primary-100 mb-8">
            Join recruiters who trust CredBuddy for credential verification
          </p>
          <Link to="/register" className="btn bg-white text-primary-600 hover:bg-gray-100 text-lg px-8 py-3">
            Start Verifying Now
          </Link>
        </div>
      </div>
    </div>
  );
};

const FeatureCard = ({ icon: Icon, title, description }) => (
  <div className="card text-center">
    <div className="inline-flex p-3 bg-primary-100 rounded-lg mb-4">
      <Icon className="h-8 w-8 text-primary-600" />
    </div>
    <h3 className="text-lg font-semibold text-gray-900 mb-2">{title}</h3>
    <p className="text-gray-600 text-sm">{description}</p>
  </div>
);

const Step = ({ number, title, description }) => (
  <div className="text-center">
    <div className="inline-flex items-center justify-center w-12 h-12 bg-primary-600 text-white rounded-full text-xl font-bold mb-4">
      {number}
    </div>
    <h3 className="text-lg font-semibold text-gray-900 mb-2">{title}</h3>
    <p className="text-gray-600 text-sm">{description}</p>
  </div>
);

export default LandingPage;
