/**
 * API Client untuk berkomunikasi dengan backend
 */

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export interface VideoMetadata {
    title: string;
    duration: number;
    thumbnail: string;
    channel: string;
}

export interface Highlight {
    start: number;
    end: number;
    score: number;
    text: string;
}

export interface JobResponse {
    job_id: string;
    status: 'pending' | 'processing' | 'completed' | 'failed';
    progress: number;
    current_step: string | null;
    metadata: VideoMetadata | null;
    highlight: Highlight | null;
    error: string | null;
    download_url: string | null;
}

export interface CreateJobRequest {
    youtube_url: string;
    duration_min?: number;
    duration_max?: number;
}

/**
 * Buat job baru untuk generate highlight
 */
export async function createJob(data: CreateJobRequest): Promise<JobResponse> {
    const response = await fetch(`${API_URL}/api/jobs`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify(data),
    });

    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Gagal membuat job');
    }

    return response.json();
}

/**
 * Get job status
 */
export async function getJobStatus(jobId: string): Promise<JobResponse> {
    const response = await fetch(`${API_URL}/api/jobs/${jobId}`);

    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Gagal mengambil status job');
    }

    return response.json();
}

/**
 * Download clip (trigger browser download)
 */
export function downloadClip(jobId: string) {
    window.open(`${API_URL}/api/jobs/${jobId}/download`, '_blank');
}

/**
 * Delete job
 */
export async function deleteJob(jobId: string): Promise<void> {
    const response = await fetch(`${API_URL}/api/jobs/${jobId}`, {
        method: 'DELETE',
    });

    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Gagal menghapus job');
    }
}
