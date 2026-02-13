'use client';

import { JobResponse } from '@/lib/api';

interface JobProgressProps {
    job: JobResponse;
}

export default function JobProgress({ job }: JobProgressProps) {
    const { progress, current_step, status } = job;

    const getStatusColor = () => {
        switch (status) {
            case 'completed':
                return 'bg-green-500';
            case 'failed':
                return 'bg-red-500';
            case 'processing':
                return 'bg-primary-500';
            default:
                return 'bg-gray-500';
        }
    };

    const getStatusText = () => {
        switch (status) {
            case 'pending':
                return 'Menunggu...';
            case 'processing':
                return current_step || 'Memproses...';
            case 'completed':
                return 'Selesai!';
            case 'failed':
                return 'Gagal';
            default:
                return 'Unknown';
        }
    };

    return (
        <div className="w-full space-y-3">
            {/* Progress Bar */}
            <div className="relative">
                <div className="h-2 bg-white/10 rounded-full overflow-hidden">
                    <div
                        className={`h-full ${getStatusColor()} transition-all duration-500 ease-out`}
                        style={{ width: `${progress}%` }}
                    />
                </div>

                {/* Progress Percentage */}
                <div className="absolute -top-6 left-0 text-sm text-gray-400">
                    {progress}%
                </div>
            </div>

            {/* Status Text */}
            <div className="flex items-center gap-3">
                {status === 'processing' && (
                    <div className="w-5 h-5 border-2 border-primary-500 border-t-transparent rounded-full animate-spin" />
                )}

                {status === 'completed' && (
                    <div className="w-5 h-5 rounded-full bg-green-500 flex items-center justify-center">
                        <svg className="w-3 h-3 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={3} d="M5 13l4 4L19 7" />
                        </svg>
                    </div>
                )}

                {status === 'failed' && (
                    <div className="w-5 h-5 rounded-full bg-red-500 flex items-center justify-center">
                        <svg className="w-3 h-3 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                        </svg>
                    </div>
                )}

                <p className="text-white font-medium">
                    {getStatusText()}
                </p>
            </div>

            {/* Error Message */}
            {status === 'failed' && job.error && (
                <div className="mt-4 p-4 bg-red-500/10 border border-red-500/30 rounded-lg">
                    <p className="text-red-400 text-sm">
                        <strong>Error:</strong> {job.error}
                    </p>
                </div>
            )}
        </div>
    );
}
