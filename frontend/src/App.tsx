import React, { useState } from 'react';
import { FileUpload } from './components/FileUpload';
import { ResultView } from './components/ResultView';
import { Layers } from 'lucide-react';

function App() {
    const [result, setResult] = useState<any>(null);

    return (
        <div className="min-h-screen bg-slate-50 relative overflow-hidden">
            {/* Background Decor */}
            <div className="absolute top-0 left-0 w-full h-80 bg-gradient-to-br from-blue-600 to-indigo-700 rounded-b-[3rem] shadow-xl z-0" />

            <div className="relative z-10 container mx-auto px-4 py-12 flex flex-col items-center">
                <header className="mb-12 text-center text-white">
                    <div className="inline-flex items-center justify-center p-3 bg-white/10 backdrop-blur-sm rounded-xl mb-4 border border-white/20">
                        <Layers className="w-8 h-8 text-white" />
                    </div>
                    <h1 className="text-4xl md:text-5xl font-extrabold tracking-tight mb-3">
                        AutoFill<span className="text-blue-200">Pro</span>
                    </h1>
                    <p className="text-blue-100 text-lg max-w-xl mx-auto">
                        Automate your inventory management. Upload a PDF invoice and Excel sheet to instantly update stock and sales data.
                    </p>
                </header>

                <main className="w-full">
                    {result ? (
                        <ResultView result={result} onReset={() => setResult(null)} />
                    ) : (
                        <FileUpload onSuccess={setResult} />
                    )}
                </main>

                <footer className="mt-16 text-slate-400 text-sm">
                    &copy; {new Date().getFullYear()} AutoFillPro. Secure & Automated.
                </footer>
            </div>
        </div>
    );
}

export default App;
