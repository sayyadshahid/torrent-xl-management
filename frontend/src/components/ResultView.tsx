import React from 'react';
import { Download, CheckCircle, ArrowRight, RefreshCw, AlertTriangle } from 'lucide-react';

interface ResultViewProps {
    result: {
        owner: string;
        updates: number;
        unmatched: string[];
        download_url: string;
    };
    onReset: () => void;
}

export const ResultView: React.FC<ResultViewProps> = ({ result, onReset }) => {
    const apiUrl = import.meta.env.VITE_API_URL || 'http://localhost:8000';
    const downloadUrl = `${apiUrl}${result.download_url}`;

    return (
        <div className="w-full max-w-2xl mx-auto p-8 bg-white rounded-xl shadow-lg border border-slate-100 flex flex-col items-center text-center">
            <div className="w-16 h-16 bg-green-100 text-green-600 rounded-full flex items-center justify-center mb-6">
                <CheckCircle className="w-8 h-8" />
            </div>

            <h2 className="text-3xl font-bold text-slate-800 mb-2">Success!</h2>
            <p className="text-slate-600 mb-8 max-w-md">
                The Excel sheet has been updated based on the PDF data.
            </p>

            <div className="w-full bg-slate-50 rounded-lg p-6 mb-8 border border-slate-200">
                <div className="grid grid-cols-2 gap-4">
                    <div className="flex flex-col">
                        <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider">Owner Detected</span>
                        <span className="text-lg font-medium text-slate-800">{result.owner}</span>
                    </div>
                    <div className="flex flex-col">
                        <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider">Rows Updated</span>
                        <span className="text-lg font-medium text-slate-800">{result.updates} products</span>
                    </div>
                </div>
            </div>

            {result.unmatched && result.unmatched.length > 0 && (
                <div className="w-full mb-8 text-left">
                    <div className="flex items-center gap-2 mb-3 text-amber-600">
                        <AlertTriangle className="w-5 h-5" />
                        <span className="font-semibold">Unmatched Products ({result.unmatched.length})</span>
                    </div>
                    <div className="bg-amber-50 border border-amber-200 rounded-lg p-4 max-h-40 overflow-y-auto">
                        <p className="text-xs text-amber-700 mb-2">These products were found in the PDF but not in the Excel sheet:</p>
                        <ul className="list-disc pl-5 text-sm text-slate-700 space-y-1">
                            {result.unmatched.map((item, idx) => (
                                <li key={idx} className="break-words">{item}</li>
                            ))}
                        </ul>
                    </div>
                </div>
            )}

            <div className="flex flex-col sm:flex-row gap-4 w-full">
                <button
                    onClick={onReset}
                    className="flex-1 py-3 px-6 rounded-lg font-medium text-slate-600 bg-white border border-slate-300 hover:bg-slate-50 transition-colors flex items-center justify-center gap-2"
                >
                    <RefreshCw className="w-5 h-5" />
                    Process Another
                </button>

                <a
                    href={downloadUrl}
                    download
                    className="flex-1 py-3 px-6 rounded-lg font-semibold text-white bg-blue-600 hover:bg-blue-700 transition-colors flex items-center justify-center gap-2 shadow-lg shadow-blue-200"
                >
                    <Download className="w-5 h-5" />
                    Download Updated Excel
                </a>
            </div>
        </div>
    );
};
