import React from 'react';
import { Loader2, CheckCircle2, Terminal } from 'lucide-react';

export default function ProcessingLogs({ statusObj }) {
  if (!statusObj) return null;

  return (
    <div className="bg-card shadow-xl rounded-2xl overflow-hidden border border-border animate-in slide-in-from-bottom-4 duration-500">
      <div className="bg-primary/5 p-6 border-b border-border flex items-center justify-between">
         <h2 className="text-xl font-semibold flex items-center gap-2">
            {statusObj.status === 'processing' ? <Loader2 className="animate-spin text-primary" /> : <CheckCircle2 className="text-green-500" />}
            Backend Processing Pipeline
         </h2>
         <span className="text-sm px-3 py-1 bg-primary/10 text-primary rounded-full uppercase tracking-wider font-bold">
            {statusObj.status}
         </span>
      </div>
      
      <div className="p-6 bg-gray-950 text-gray-200 font-mono text-sm max-h-[400px] overflow-y-auto space-y-3">
        {statusObj.logs && statusObj.logs.length > 0 ? (
           statusObj.logs.map((log, index) => (
             <div key={index} className="flex gap-4 border-b border-gray-800 pb-2">
                <div className="flex-none text-gray-500 font-semibold w-32 break-all">
                  [{log.step}]
                </div>
                <div className="text-gray-300">
                  {log.msg}
                </div>
             </div>
           ))
        ) : (
            <div className="text-gray-500 flex items-center gap-2">
                <Terminal size={16} /> Waiting for backend logs...
            </div>
        )}
      </div>
    </div>
  );
}
