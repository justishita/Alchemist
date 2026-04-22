import React from 'react';
import { DownloadCloud, CheckCircle2, RefreshCw } from 'lucide-react';

export default function ResultZip({ taskId }) {
  if (!taskId) return null;

  return (
    <div className="bg-green-50 dark:bg-green-950/20 shadow-xl rounded-2xl overflow-hidden border border-green-200 dark:border-green-900 animate-in fade-in zoom-in-95 duration-500">
      <div className="p-8 text-center space-y-6">
        <div className="mx-auto w-20 h-20 bg-green-100 dark:bg-green-900 rounded-full flex items-center justify-center">
            <CheckCircle2 size={48} className="text-green-600 dark:text-green-400" />
        </div>
        
        <div className="space-y-2">
            <h2 className="text-2xl font-bold text-green-800 dark:text-green-300">Generation Complete!</h2>
            <p className="text-green-600 dark:text-green-500 max-w-sm mx-auto">
                Your AI SDE has successfully merged the PDFs, GitHub Repositories, and User Prompts to create your full project.
            </p>
        </div>

        <div className="flex justify-center gap-4 pt-4">
            <a 
                href={`/api/download/${taskId}`} 
                download
                className="bg-green-600 hover:bg-green-700 text-white px-8 py-3 rounded-lg font-bold flex items-center gap-2 transition-all shadow-lg hover:shadow-green-600/20"
            >
                <DownloadCloud size={24} />
                Download Zip Archive
            </a>
            
            <button 
                onClick={() => window.location.reload()}
                className="bg-transparent border-2 border-green-600 text-green-700 dark:text-green-400 px-6 py-3 rounded-lg font-bold flex items-center gap-2 hover:bg-green-600/10 transition-all cursor-pointer"
            >
                <RefreshCw size={20} />
                Start New
            </button>
        </div>

        <p className="text-xs text-green-600/70 mt-8">
            Note: The internal AI "Thought Process" regarding conflict resolution was successfully printed to the backend Python terminal for your review.
        </p>
      </div>
    </div>
  );
}
