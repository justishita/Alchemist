import React, { useEffect, useState } from 'react';
import { Moon, Sun } from 'lucide-react';

export default function ThemeToggle() {
  const [theme, setTheme] = useState('dark');

  useEffect(() => {
    document.documentElement.classList.add('dark');
  }, []);

  const toggleTheme = () => {
    if (theme === 'light') {
      setTheme('dark');
      document.documentElement.classList.add('dark');
    } else {
      setTheme('light');
      document.documentElement.classList.remove('dark');
    }
  };

  return (
    <button
      onClick={toggleTheme}
      className="p-2 rounded-full border border-border bg-card hover:opacity-80 transition-all flex items-center justify-center shadow-sm"
      aria-label="Toggle Theme"
      title="Toggle Dark/Light Mode"
    >
      {theme === 'light' ? <Moon size={20} className="text-foreground" /> : <Sun size={20} className="text-foreground" />}
    </button>
  );
}
