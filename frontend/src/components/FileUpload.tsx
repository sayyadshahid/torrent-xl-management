import React, { useRef, useState } from 'react';
import { Upload, FileUp, FileSpreadsheet, FileIcon, X } from 'lucide-react';
import axios from 'axios';
import clsx from 'clsx';
import { motion, AnimatePresence } from 'framer-motion';

interface FileUploadProps {
    onSuccess: (data: any) => void;
}

export const FileUpload: React.FC<FileUploadProps> = ({ onSuccess }) => {
    const [pdfFile, setPdfFile] = useState<File | null>(null);
    const [excelFile, setExcelFile] = useState<File | null>(null);
    const [isUploading, setIsUploading] = useState(false);
    const [error, setError] = useState<string | null>(null);

    const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>, type: 'pdf' | 'excel') => {
        if (e.target.files && e.target.files[0]) {
            if (type === 'pdf') setPdfFile(e.target.files[0]);
            else setExcelFile(e.target.files[0]);
            setError(null);
        }
    };

    const handleSubmit = async () => {
        if (!pdfFile || !excelFile) {
            setError("Please select both PDF and Excel files.");
            return;
        }

        setIsUploading(true);
        setError(null);

        const formData = new FormData();
        formData.append('pdf_file', pdfFile);
        formData.append('excel_file', excelFile);

        try {
            const response = await axios.post('http://localhost:8000/process', formData, {
                headers: {
                    'Content-Type': 'multipart/form-data',
                },
            });

            if (response.data.status === 'success') {
                onSuccess(response.data);
            } else {
                setError(response.data.message || "Unknown error occurred");
            }
        } catch (err: any) {
            setError(err.response?.data?.message || err.message || "Upload failed");
        } finally {
            setIsUploading(false);
        }
    };

    return (
        <div className="w-full max-w-2xl mx-auto p-6 bg-white rounded-xl shadow-lg border border-slate-100">
            <h2 className="text-2xl font-bold text-slate-800 mb-6 text-center">Upload Files</h2>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
                {/* PDF Upload */}
                <div className="flex flex-col gap-2">
                    <label className="text-sm font-medium text-slate-700">PDF Invoice</label>
                    <div className={clsx(
                        "relative h-40 border-2 border-dashed rounded-lg flex flex-col items-center justify-center transition-colors cursor-pointer hover:bg-slate-50",
                        pdfFile ? "border-green-500 bg-green-50/50" : "border-slate-300"
                    )}>
                        <input
                            type="file"
                            accept=".pdf"
                            onChange={(e) => handleFileChange(e, 'pdf')}
                            className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
                        />
                        {pdfFile ? (
                            <div className="flex flex-col items-center text-green-700">
                                <FileIcon className="w-10 h-10 mb-2" />
                                <span className="text-sm font-medium truncate max-w-[150px]">{pdfFile.name}</span>
                                <button
                                    onClick={(e) => { e.preventDefault(); setPdfFile(null); }}
                                    className="mt-2 text-xs hover:text-red-500 z-10"
                                >
                                    Remove
                                </button>
                            </div>
                        ) : (
                            <div className="flex flex-col items-center text-slate-400 pointer-events-none">
                                <FileUp className="w-10 h-10 mb-2" />
                                <span className="text-sm">Click to upload PDF</span>
                            </div>
                        )}
                    </div>
                </div>

                {/* Excel Upload */}
                <div className="flex flex-col gap-2">
                    <label className="text-sm font-medium text-slate-700">Excel Sheet</label>
                    <div className={clsx(
                        "relative h-40 border-2 border-dashed rounded-lg flex flex-col items-center justify-center transition-colors cursor-pointer hover:bg-slate-50",
                        excelFile ? "border-green-500 bg-green-50/50" : "border-slate-300"
                    )}>
                        <input
                            type="file"
                            accept=".xlsx,.xls"
                            onChange={(e) => handleFileChange(e, 'excel')}
                            className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
                        />
                        {excelFile ? (
                            <div className="flex flex-col items-center text-green-700">
                                <FileSpreadsheet className="w-10 h-10 mb-2" />
                                <span className="text-sm font-medium truncate max-w-[150px]">{excelFile.name}</span>
                                <button
                                    onClick={(e) => { e.preventDefault(); setExcelFile(null); }}
                                    className="mt-2 text-xs hover:text-red-500 z-10"
                                >
                                    Remove
                                </button>
                            </div>
                        ) : (
                            <div className="flex flex-col items-center text-slate-400 pointer-events-none">
                                <FileSpreadsheet className="w-10 h-10 mb-2" />
                                <span className="text-sm">Click to upload Excel</span>
                            </div>
                        )}
                    </div>
                </div>
            </div>

            <AnimatePresence>
                {error && (
                    <motion.div
                        initial={{ opacity: 0, y: -10 }}
                        animate={{ opacity: 1, y: 0 }}
                        exit={{ opacity: 0 }}
                        className="mb-6 p-4 bg-red-50 text-red-700 rounded-lg flex items-center gap-2 border border-red-200"
                    >
                        <X className="w-5 h-5 flex-shrink-0" />
                        <p className="text-sm">{error}</p>
                    </motion.div>
                )}
            </AnimatePresence>

            <button
                onClick={handleSubmit}
                disabled={isUploading || !pdfFile || !excelFile}
                className={clsx(
                    "w-full py-3 rounded-lg font-semibold text-white transition-all flex items-center justify-center gap-2 shadow-md",
                    isUploading || !pdfFile || !excelFile
                        ? "bg-slate-400 cursor-not-allowed"
                        : "bg-blue-600 hover:bg-blue-700 active:scale-[0.99] shadow-blue-200"
                )}
            >
                {isUploading ? (
                    <>
                        <div className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                        <span>Processing...</span>
                    </>
                ) : (
                    <>
                        <Upload className="w-5 h-5" />
                        <span>Process Files</span>
                    </>
                )}
            </button>
        </div>
    );
};
