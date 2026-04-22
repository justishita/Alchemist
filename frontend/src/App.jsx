import React, { useState, useEffect } from 'react';
import ThemeToggle from './components/ThemeToggle';
import InputForm from './components/InputForm';
import ProcessingLogs from './components/ProcessingLogs';
import ResultZip from './components/ResultZip';
import { Code2 } from 'lucide-react';
import axios from 'axios';

function App() {
  const [taskId, setTaskId] = useState(null);
  const [statusObj, setStatusObj] = useState(null);

  useEffect(() => {
    let interval;
    if (taskId && (!statusObj || statusObj.status === 'pending' || statusObj.status === 'processing')) {
      interval = setInterval(async () => {
        try {
          const res = await axios.get(`/api/status/${taskId}`);
          if (res.data) setStatusObj(res.data);
        } catch (e) {
          console.error("Status fetch error", e);
        }
      }, 2000); // Poll every 2 seconds
    }
    return () => clearInterval(interval);
  }, [taskId, statusObj]);

  return (
    <div className="min-h-screen p-4 md:p-8 transition-colors duration-300">
      <header className="max-w-4xl mx-auto flex items-center justify-between mb-8 md:mb-12 bg-card p-4 md:p-6 rounded-2xl shadow-sm border border-border">
        <div className="flex items-center gap-4 text-primary">
          <div className="p-3 bg-primary/10 rounded-xl">
             <Code2 size={32} />
          </div>
          <div>
              <h1 className="text-2xl md:text-3xl font-bold tracking-tight text-foreground">AI SDE Engine</h1>
              <p className="text-sm text-foreground/60 font-medium">Research-Backed Multi-Source Code Generation</p>
          </div>
        </div>
        <ThemeToggle />
      </header>

      <main className="max-w-4xl mx-auto space-y-8 animate-in fade-in duration-500">
        
        {!taskId && <InputForm setTaskId={setTaskId} />}

        {taskId && statusObj && (statusObj.status === 'pending' || statusObj.status === 'processing') && (
          <ProcessingLogs statusObj={statusObj} />
        )}

        {taskId && statusObj && statusObj.status === 'completed' && (
          <ResultZip taskId={taskId} />
        )}
        
        {taskId && statusObj && statusObj.status === 'failed' && (
          <div className="p-6 bg-red-50 dark:bg-red-950/30 border border-red-500 rounded-2xl text-red-700 dark:text-red-200 shadow-xl flex flex-col gap-2">
             <h3 className="font-bold text-lg">Generation Failed</h3>
             <p>A fatal error occurred on the backend during the generation pipeline. Please check the Python console for stack traces.</p>
             <button 
                onClick={() => { setTaskId(null); setStatusObj(null); }}
                className="mt-4 px-4 py-2 bg-red-100 dark:bg-red-900 border-red-200 dark:border-red-800 rounded outline-none font-semibold w-max"
             >
                 Try Again
             </button>
          </div>
        )}

      </main>
    </div>
  );
}

export default App;
