'use client';

import { useState, ChangeEvent } from 'react';

interface UrlInputProps {
    value: string;
    onChange: (value: string) => void;
    disabled?: boolean;
}

export default function UrlInput({ value, onChange, disabled }: UrlInputProps) {
    const [isValid, setIsValid] = useState(true);

    const validateUrl = (url: string): boolean => {
        if (!url) return true; // Empty is valid (not filled yet)
        return url.includes('youtube.com/watch') || url.includes('youtu.be/');
    };

    const handleChange = (e: ChangeEvent<HTMLInputElement>) => {
        const newValue = e.target.value;
        onChange(newValue);
        setIsValid(validateUrl(newValue));
    };

    return (
        <div className="w-full">
            <label htmlFor="youtube-url" className="block text-sm font-medium text-gray-300 mb-2">
                Masukkan URL YouTube
            </label>

            <input
                id="youtube-url"
                type="url"
                value={value}
                onChange={handleChange}
                disabled={disabled}
                placeholder="https://youtube.com/watch?v=..."
                className={`w-full px-4 py-3 rounded-lg bg-white/5 border ${isValid ? 'border-white/20' : 'border-red-500'
                    } text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all disabled:opacity-50 disabled:cursor-not-allowed`}
            />

            {!isValid && (
                <p className="mt-2 text-sm text-red-400">
                    ⚠️ URL YouTube tidak valid
                </p>
            )}
        </div>
    );
}
