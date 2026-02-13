'use client';

import { VideoMetadata } from '@/lib/api';
import Image from 'next/image';

interface VideoPreviewProps {
    metadata: VideoMetadata;
}

export default function VideoPreview({ metadata }: VideoPreviewProps) {
    const formatDuration = (seconds: number): string => {
        const mins = Math.floor(seconds / 60);
        const secs = seconds % 60;
        return `${mins}:${secs.toString().padStart(2, '0')}`;
    };

    return (
        <div className="glass rounded-xl p-4 space-y-3">
            <h3 className="text-sm font-medium text-gray-400 mb-3">Preview Video</h3>

            <div className="flex gap-4">
                {/* Thumbnail */}
                <div className="relative w-32 h-20 rounded-lg overflow-hidden flex-shrink-0">
                    <img
                        src={metadata.thumbnail}
                        alt={metadata.title}
                        className="w-full h-full object-cover"
                    />
                </div>

                {/* Info */}
                <div className="flex-1 min-w-0">
                    <h4 className="text-white font-medium line-clamp-2 mb-1">
                        {metadata.title}
                    </h4>

                    <div className="flex items-center gap-3 text-sm text-gray-400">
                        <span>{metadata.channel}</span>
                        <span>•</span>
                        <span>{formatDuration(metadata.duration)}</span>
                    </div>
                </div>
            </div>
        </div>
    );
}
