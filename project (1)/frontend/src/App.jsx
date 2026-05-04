import React, { useState, useEffect, useRef, useCallback } from 'react';
import './App.css';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const ALGORITHMS = [
  { name: 'Selection Sort', value: 'selection' },
  { name: 'Quick Sort', value: 'quick' },
  { name: 'Merge Sort', value: 'merge' },
  { name: 'Insertion Sort', value: 'insertion' },
];

function App() {
  const [arraySize, setArraySize] = useState(50);
  const [algorithm, setAlgorithm] = useState('quick');
  const [animationSpeed, setAnimationSpeed] = useState(100);
  const [array, setArray] = useState([]);
  const [isSorting, setIsSorting] = useState(false);
  const [message, setMessage] = useState('');
  const containerRef = useRef(null);
  const animationFrameId = useRef(null);
  const isMounted = useRef(true);

  const generateRandomArray = useCallback((size) => {
    const newArray = [];
    for (let i = 0; i < size; i++) {
      newArray.push(Math.floor(Math.random() * 90) + 5);
    }
    setArray(newArray);
    setMessage('');
  }, []);

  useEffect(() => {
    generateRandomArray(arraySize);
    return () => {
      if (animationFrameId.current) {
        cancelAnimationFrame(animationFrameId.current);
      }
    };
  }, [arraySize, generateRandomArray]);

  const updateBarStyles = useCallback((arr, pivotIndex = -1, swapIndices = [], sortedIndices = []) => {
    if (!containerRef.current) return;
    containerRef.current.innerHTML = ''; // Clear previous bars
    const maxValue = Math.max(...arr);
    const containerWidth = containerRef.current.clientWidth;
    const barWidth = containerWidth / arr.length;

    arr.forEach((value, index) => {
      const bar = document.createElement('div');
      bar.className = 'bar';
      bar.style.height = `${(value / maxValue) * 100}%`;
      bar.style.width = `${barWidth}px`;
      bar.style.backgroundColor = '#3498db'; // Default color

      if (sortedIndices.includes(index)) {
        bar.classList.add('sorted');
      } else if (swapIndices.includes(index)) {
        bar.classList.add('swapped');
      } else if (index === pivotIndex) {
        bar.classList.add('comparing');
      }

      containerRef.current.appendChild(bar);
    });
  }, []);

  const visualizeSort = useCallback(async () => {
    if (isSorting) return;
    setIsSorting(true);
    setMessage('Sorting...');

    try {
      const response = await fetch(`${API_URL}/sort`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ array: [...array], algorithm }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let buffer = '';

      while (true) {
        const { done, value } = await reader.read();
        buffer += decoder.decode(value, { stream: !done });

        let lines = buffer.split('\n');
        buffer = lines.pop() || ''; // Keep the last partial line

        for (const line of lines) {
          if (!line.trim()) continue;
          try {
            const data = JSON.parse(line);
            if (data.type === 'bars') {
              if (isMounted.current) {
                updateBarStyles(data.payload.array, data.payload.pivotIndex, data.payload.swapIndices, data.payload.sortedIndices);
              }
            } else if (data.type === 'message') {
              if (isMounted.current) {
                setMessage(data.payload);
              }
            }
          } catch (e) {
            console.error("Failed to parse JSON line:", line, e);
          }
        }

        if (done) {
          break;
        }

        // Use requestAnimationFrame for smoother animation updates
        await new Promise(resolve => setTimeout(resolve, animationSpeed));
      }

      if (isMounted.current) {
        setMessage('Sorting Complete!');
      }
    } catch (error) {
      console.error('Error during sorting visualization:', error);
      if (isMounted.current) {
        setMessage(`Error: ${error.message}`);
      }
    } finally {
      if (isMounted.current) {
        setIsSorting(false);
      }
    }
  }, [array, algorithm, animationSpeed, updateBarStyles]);

  const handleArraySizeChange = (e) => {
    const newSize = parseInt(e.target.value, 10);
    if (newSize >= 1 && newSize <= 200) {
      setArraySize(newSize);
      generateRandomArray(newSize);
    }
  };

  const handleAnimationSpeedChange = (e) => {
    const newSpeed = parseInt(e.target.value, 10);
    if (newSpeed >= 10 && newSpeed <= 1000) {
      setAnimationSpeed(newSpeed);
    }
  };

  useEffect(() => {
    return () => {
      isMounted.current = false;
    };
  }, []);

  return (
    <div className="app-container">
      <h1>DSA Sorting Visualizer</h1>
      <div className="controls">
        <div className="control-group">
          <label htmlFor="algorithm">Algorithm:</label>
          <select
            id="algorithm"
            value={algorithm}
            onChange={(e) => setAlgorithm(e.target.value)}
            disabled={isSorting}
          >
            {ALGORITHMS.map((alg) => (
              <option key={alg.value} value={alg.value}>
                {alg.name}
              </option>
            ))}
          </select>
        </div>
        <div className="control-group">
          <label htmlFor="arraySize">Array Size:</label>
          <input
            type="number"
            id="arraySize"
            value={arraySize}
            onChange={handleArraySizeChange}
            min="1"
            max="200"
            disabled={isSorting}
          />
        </div>
        <div className="control-group">
          <label htmlFor="animationSpeed">Speed (ms):</label>
          <input
            type="number"
            id="animationSpeed"
            value={animationSpeed}
            onChange={handleAnimationSpeedChange}
            min="10"
            max="1000"
            step="10"
            disabled={isSorting}
          />
        </div>
        <div className="control-group">
          <button onClick={() => generateRandomArray(arraySize)} disabled={isSorting}>
            New Array
          </button>
        </div>
        <div className="control-group">
          <button onClick={visualizeSort} disabled={isSorting}>
            {isSorting ? 'Sorting...' : 'Visualize Sort'}
          </button>
        </div>
      </div>
      <div className="visualization" ref={containerRef}>
        {/* Bars will be rendered here by updateBarStyles */}
      </div>
      <div className="status-message">
        {message}
      </div>
    </div>
  );
}

export default App;
