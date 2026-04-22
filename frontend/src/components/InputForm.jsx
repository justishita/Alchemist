import React, { useState } from 'react';
import { UploadCloud, Github, Cpu, Settings2, PlayCircle, Loader2 } from 'lucide-react';
import axios from 'axios';

export default function InputForm({ setTaskId }) {
  const [prompt, setPrompt] = useState("");
  const [techStack, setTechStack] = useState("React + Vite + FastAPI + MongoDB");
  const [githubUrls, setGithubUrls] = useState("");
  const [pdfs, setPdfs] = useState([]);
  
  // Selective Merging Config
  const [useAuthFrom, setUseAuthFrom] = useState("");
  const [useDbSchemaFrom, setUseDbSchemaFrom] = useState("");
  const [addFeatureFromPrompt, setAddFeatureFromPrompt] = useState(true);
  
  const [loading, setLoading] = useState(false);
  const [errorMsg, setErrorMsg] = useState("");
  const [showAdvanced, setShowAdvanced] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!prompt) {
        setErrorMsg("Prompt is required.");
        return;
    }
    setLoading(true);
    setErrorMsg("");

    try {
      const formData = new FormData();
      formData.append("prompt", prompt);
      formData.append("tech_stack", techStack);
      formData.append("github_urls", githubUrls);
      
      const mergeConfig = {
        useAuthFrom: useAuthFrom || null,
        useDbSchemaFrom: useDbSchemaFrom || null,
        addFeatureFromPrompt
      };
      formData.append("merge_config", JSON.stringify(mergeConfig));

      for (let i = 0; i < pdfs.length; i++) {
        formData.append("pdfs", pdfs[i]);
      }

      const res = await axios.post('/api/generate', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });

      if (res.data.task_id) {
        setTaskId(res.data.task_id);
      } else {
        setErrorMsg("Failed to start generation. No task id returned.");
      }
    } catch (err) {
        console.error(err);
      setErrorMsg(err?.response?.data?.detail?.[0]?.msg || err?.response?.data?.detail || err.message || "An error occurred");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="bg-card shadow-xl rounded-2xl overflow-hidden border border-border">
      <div className="bg-primary/5 p-6 border-b border-border flex items-center justify-between">
         <h2 className="text-xl font-semibold flex items-center gap-2">
            <Cpu className="text-primary" /> Setup Project Parameters
         </h2>
      </div>
      
      <form onSubmit={handleSubmit} className="p-6 space-y-6">
        
        {/* Basic Settings */}
        <div className="space-y-4">
            <div>
                <label className="block text-sm font-medium mb-1">Project Concept / Prompt *</label>
                <textarea 
                    rows={3} 
                    required
                    value={prompt}
                    onChange={(e) => setPrompt(e.target.value)}
                    className="w-full rounded-md border border-border bg-background p-3 text-sm outline-none focus:border-primary focus:ring-1 focus:ring-primary"
                    placeholder="e.g. Build an e-commerce website with user auth, cart, and stripe checkout..."
                />
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                    <label className="block text-sm font-medium mb-1 flex items-center gap-1">
                        <Github size={16} /> GitHub Reference URLs
                    </label>
                    <input 
                        type="text" 
                        value={githubUrls}
                        onChange={(e) => setGithubUrls(e.target.value)}
                        className="w-full rounded-md border border-border bg-background p-3 text-sm outline-none focus:border-primary focus:ring-1 focus:ring-primary"
                        placeholder="Comma separated URLs"
                    />
                </div>
                <div>
                    <label className="block text-sm font-medium mb-1">Target Tech Stack</label>
                    <input 
                        type="text" 
                        value={techStack}
                        onChange={(e) => setTechStack(e.target.value)}
                        className="w-full rounded-md border border-border bg-background p-3 text-sm outline-none focus:border-primary focus:ring-1 focus:ring-primary"
                        placeholder="e.g. React.js, Express, MongoDB"
                    />
                </div>
            </div>

            <div>
                <label className="block text-sm font-medium mb-2 flex items-center gap-1">
                    <UploadCloud size={16} /> Literature Review PDFs
                </label>
                <input 
                    type="file" 
                    multiple
                    accept=".pdf"
                    onChange={(e) => setPdfs(e.target.files)}
                    className="w-full text-sm file:mr-4 file:py-2 file:px-4 file:rounded-md file:border-0 file:text-sm file:font-semibold file:bg-primary/10 file:text-primary hover:file:bg-primary/20 bg-background border border-border rounded-md p-2 outline-none focus:border-primary focus:ring-1 focus:ring-primary cursor-pointer"
                />
            </div>
        </div>

        {/* Advanced Config Toggle */}
        <div className="pt-2">
            <button 
                type="button" 
                onClick={() => setShowAdvanced(!showAdvanced)}
                className="flex items-center gap-2 text-sm text-primary hover:underline font-medium"
            >
                <Settings2 size={16} /> 
                {showAdvanced ? "Hide Selective Merging UI" : "Show Selective Merging UI"}
            </button>
        </div>

        {/* Selective Merging Preferences */}
        {showAdvanced && (
            <div className="p-4 bg-primary/5 rounded-lg border border-primary/20 space-y-4 animate-in fade-in zoom-in-95 duration-200">
                <p className="text-xs text-foreground/70 mb-4">
                   Override automatic backend conflict decisions. Force the system to use specific methodology or code layers from specific sources.
                </p>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div>
                        <label className="block text-sm font-medium mb-1">Force Auth System From</label>
                        <input 
                            type="text" 
                            value={useAuthFrom}
                            onChange={(e) => setUseAuthFrom(e.target.value)}
                            className="w-full rounded-md border border-border bg-background p-2.5 text-sm outline-none focus:border-primary"
                            placeholder="e.g. Repo A, or Paper B"
                        />
                    </div>
                    <div>
                        <label className="block text-sm font-medium mb-1">Force DB Schema From</label>
                        <input 
                            type="text" 
                            value={useDbSchemaFrom}
                            onChange={(e) => setUseDbSchemaFrom(e.target.value)}
                            className="w-full rounded-md border border-border bg-background p-2.5 text-sm outline-none focus:border-primary"
                            placeholder="e.g. Repo B"
                        />
                    </div>
                </div>
                <div className="pt-2">
                    <label className="flex items-center gap-2 text-sm font-medium cursor-pointer w-max">
                        <input 
                            type="checkbox" 
                            checked={addFeatureFromPrompt}
                            onChange={(e) => setAddFeatureFromPrompt(e.target.checked)}
                            className="rounded border-border text-primary focus:ring-primary cursor-pointer w-4 h-4"
                        />
                        Always merge extra features requested in prompt
                    </label>
                </div>
            </div>
        )}

        {errorMsg && (
            <div className="p-3 bg-red-100 dark:bg-red-900 border border-red-500 rounded text-red-700 dark:text-red-200 text-sm">
                {errorMsg}
            </div>
        )}

        {/* Submit */}
        <div className="pt-4 border-t border-border flex justify-end">
             <button 
                type="submit" 
                disabled={loading}
                className="bg-primary hover:bg-primary/90 text-primary-foreground px-6 py-3 rounded-lg font-semibold flex items-center gap-2 transition-all disabled:opacity-70"
            >
                {loading ? <Loader2 className="animate-spin" size={20} /> : <PlayCircle size={20} />}
                Generate System
             </button>
        </div>
      </form>
    </div>
  );
}
