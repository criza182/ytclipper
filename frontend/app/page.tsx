'use client';

import { useState, useEffect } from 'react';
import UrlInput from '@/components/UrlInput';
import JobProgress from '@/components/JobProgress';
import VideoPreview from '@/components/VideoPreview';
import { createJob, getJobStatus, downloadClip, JobResponse } from '@/lib/api';

export default function Home() {
    const [youtubeUrl, setYoutubeUrl] = useState('');
    const [durationMin, setDurationMin] = useState(30);
    const [durationMax, setDurationMax] = useState(90);
    const [job, setJob] = useState<JobResponse | null>(null);
    const [isLoading, setIsLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);

    // Poll job status
    useEffect(() => {
        if (!job || job.status === 'completed' || job.status === 'failed') {
            return;
        }

        const interval = setInterval(async () => {
            try {
                const updated = await getJobStatus(job.job_id);
                setJob(updated);
            } catch (err) {
                console.error('Error polling job status:', err);
            }
        }, 2000); // Poll setiap 2 detik

        return () => clearInterval(interval);
    }, [job]);

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();

        if (!youtubeUrl) {
            setError('Masukkan URL YouTube terlebih dahulu');
            return;
        }

        setIsLoading(true);
        setError(null);

        try {
            const newJob = await createJob({
                youtube_url: youtubeUrl,
                duration_min: durationMin,
                duration_max: durationMax,
            });

            setJob(newJob);
        } catch (err: any) {
            setError(err.message || 'Terjadi kesalahan saat membuat job');
        } finally {
            setIsLoading(false);
        }
    };

    const handleDownload = () => {
        if (job) {
            downloadClip(job.job_id);
        }
    };

    const handleReset = () => {
        setJob(null);
        setYoutubeUrl('');
        setError(null);
    };

    return (
        <main className="min-h-screen flex items-center justify-center p-4">
            <div className="w-full max-w-2xl">
                {/* Header */}
                <div className="text-center mb-12">
                    <h1 className="text-5xl font-bold mb-4 bg-gradient-to-r from-primary-400 to-primary-600 bg-clip-text text-transparent">
                        YTClipper
                    </h1>
                    <p className="text-gray-400 text-lg">
                        Generator Klip Highlight YouTube Otomatis
                    </p>
                </div>

                {/* Main Card */}
                <div className="glass rounded-2xl p-8 space-y-6">
                    {!job ? (
                        /* Input Form */
                        <form onSubmit={handleSubmit} className="space-y-6">
                            {/* URL Input */}
                            <UrlInput
                                value={youtubeUrl}
                                onChange={setYoutubeUrl}
                                disabled={isLoading}
                            />

                            {/* Duration Slider */}
                            <div>
                                <label className="block text-sm font-medium text-gray-300 mb-3">
                                    Durasi Highlight: {durationMin}s - {durationMax}s
                                </label>

                                <div className="flex gap-4">
                                    <div className="flex-1">
                                        <label className="text-xs text-gray-500 mb-1 block">Min</label>
                                        <input
                                            type="range"
                                            min="15"
                                            max="60"
                                            step="5"
                                            value={durationMin}
                                            onChange={(e) => setDurationMin(Number(e.target.value))}
                                            className="w-full accent-primary-500"
                                        />
                                    </div>

                                    <div className="flex-1">
                                        <label className="text-xs text-gray-500 mb-1 block">Max</label>
                                        <input
                                            type="range"
                                            min="60"
                                            max="120"
                                            step="5"
                                            value={durationMax}
                                            onChange={(e) => setDurationMax(Number(e.target.value))}
                                            className="w-full accent-primary-500"
                                        />
                                    </div>
                                </div>
                            </div>

                            {/* Error Message */}
                            {error && (
                                <div className="p-4 bg-red-500/10 border border-red-500/30 rounded-lg">
                                    <p className="text-red-400 text-sm">{error}</p>
                                </div>
                            )}

                            {/* Submit Button */}
                            <button
                                type="submit"
                                disabled={isLoading || !youtubeUrl}
                                className="w-full py-4 bg-gradient-to-r from-primary-500 to-primary-600 hover:from-primary-600 hover:to-primary-700 disabled:from-gray-600 disabled:to-gray-700 disabled:cursor-not-allowed text-white font-semibold rounded-lg transition-all transform hover:scale-[1.02] active:scale-[0.98]"
                            >
                                {isLoading ? '⏳ Memproses...' : '🎬 Buat Highlight'}
                            </button>
                        </form>
                    ) : (
                        /* Job Status */
                        <div className="space-y-6">
                            {/* Video Preview */}
                            {job.metadata && <VideoPreview metadata={job.metadata} />}

                            {/* Progress */}
                            <JobProgress job={job} />

                            {/* Highlight Info */}
                            {job.highlight && (
                                <div className="glass-hover rounded-xl p-4 space-y-2">
                                    <h3 className="text-sm font-medium text-gray-400">Highlight Terdeteksi</h3>
                                    <div className="flex gap-4 text-sm">
                                        <span className="text-primary-400">
                                            {job.highlight.start.toFixed(1)}s - {job.highlight.end.toFixed(1)}s
                                        </span>
                                        <span className="text-gray-400">
                                            ({(job.highlight.end - job.highlight.start).toFixed(1)} detik)
                                        </span>
                                        <span className="text-green-400">
                                            Skor: {(job.highlight.score * 100).toFixed(0)}%
                                        </span>
                                    </div>
                                    <p className="text-gray-300 text-sm italic">"{job.highlight.text}..."</p>
                                </div>
                            )}

                            {/* Action Buttons */}
                            <div className="flex gap-3">
                                {job.status === 'completed' && (
                                    <button
                                        onClick={handleDownload}
                                        className="flex-1 py-3 bg-gradient-to-r from-green-500 to-green-600 hover:from-green-600 hover:to-green-700 text-white font-semibold rounded-lg transition-all transform hover:scale-[1.02]"
                                    >
                                        📥 Download Klip
                                    </button>
                                )}

                                <button
                                    onClick={handleReset}
                                    className="flex-1 py-3 bg-white/10 hover:bg-white/20 text-white font-semibold rounded-lg transition-all"
                                >
                                    🔄 Buat Lagi
                                </button>
                            </div>
                        </div>
                    )}
                </div>

                {/* Footer */}
                <div className="text-center mt-8 text-sm text-gray-500">
                    <p>Powered by faster-whisper & ffmpeg • 100% gratis & open-source</p>
                </div>
            </div>
        </main>
    );
}
