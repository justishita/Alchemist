import fastapi
import fastapi.middleware.cors
import uvicorn
import json
import time
import random
from typing import List, Dict, Any

app = fastapi.FastAPI()

# CORS configuration to allow all origins for development
app.add_middleware(
    fastapi.middleware.cors.CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Sorting Algorithms ---

def selection_sort(arr: List[int]) -> List[Dict[str, Any]]:
    n = len(arr)
    steps = []
    arr_copy = arr[:]
    for i in range(n):
        min_idx = i
        for j in range(i + 1, n):
            steps.append({
                "type": "bars",
                "payload": {
                    "array": arr_copy,
                    "pivotIndex": j, # Highlight the current minimum candidate
                    "swapIndices": [i, j], # Highlight elements being compared
                    "sortedIndices": list(range(i))
                }
            })
            if arr_copy[j] < arr_copy[min_idx]:
                min_idx = j
        
        # Swap the found minimum element with the first element
        arr_copy[i], arr_copy[min_idx] = arr_copy[min_idx], arr_copy[i]
        steps.append({
            "type": "bars",
            "payload": {
                "array": arr_copy,
                "pivotIndex": -1,
                "swapIndices": [i, min_idx], # Highlight the swap
                "sortedIndices": list(range(i + 1))
            }
        })
    steps.append({"type": "message", "payload": "Selection Sort Complete!"})
    return steps

def quick_sort(arr: List[int]) -> List[Dict[str, Any]]:
    steps = []
    arr_copy = arr[:]
    n = len(arr_copy)
    
    def partition(low, high):
        pivot = arr_copy[high]
        i = low - 1
        
        steps.append({"type": "bars", "payload": {"array": arr_copy, "pivotIndex": high, "swapIndices": [], "sortedIndices": []}})

        for j in range(low, high):
            steps.append({"type": "bars", "payload": {"array": arr_copy, "pivotIndex": high, "swapIndices": [i + 1, j], "sortedIndices": []}})
            if arr_copy[j] < pivot:
                i = i + 1
                arr_copy[i], arr_copy[j] = arr_copy[j], arr_copy[i]
                steps.append({"type": "bars", "payload": {"array": arr_copy, "pivotIndex": high, "swapIndices": [i, j], "sortedIndices": []}})

        arr_copy[i + 1], arr_copy[high] = arr_copy[high], arr_copy[i + 1]
        steps.append({"type": "bars", "payload": {"array": arr_copy, "pivotIndex": -1, "swapIndices": [i + 1, high], "sortedIndices": []}})
        return i + 1

    def _quick_sort(low, high):
        if low < high:
            pi = partition(low, high)
            _quick_sort(low, pi - 1)
            _quick_sort(pi + 1, high)

    _quick_sort(0, n - 1)
    
    # Final sorted state
    steps.append({"type": "bars", "payload": {"array": arr_copy, "pivotIndex": -1, "swapIndices": [], "sortedIndices": list(range(n))}})
    steps.append({"type": "message", "payload": "Quick Sort Complete!"})
    return steps

def merge_sort(arr: List[int]) -> List[Dict[str, Any]]:
    steps = []
    arr_copy = arr[:]
    n = len(arr_copy)

    def merge(l, m, r):
        left = arr_copy[l:m+1]
        right = arr_copy[m+1:r+1]
        
        i = 0 # index for left subarray
        j = 0 # index for right subarray
        k = l # index for merged subarray

        while i < len(left) and j < len(right):
            steps.append({"type": "bars", "payload": {"array": arr_copy, "pivotIndex": -1, "swapIndices": [l+i, m+1+j], "sortedIndices": []}})
            if left[i] <= right[j]:
                arr_copy[k] = left[i]
                steps.append({"type": "bars", "payload": {"array": arr_copy, "pivotIndex": -1, "swapIndices": [k], "sortedIndices": []}})
                i += 1
            else:
                arr_copy[k] = right[j]
                steps.append({"type": "bars", "payload": {"array": arr_copy, "pivotIndex": -1, "swapIndices": [k], "sortedIndices": []}})
                j += 1
            k += 1

        while i < len(left):
            arr_copy[k] = left[i]
            steps.append({"type": "bars", "payload": {"array": arr_copy, "pivotIndex": -1, "swapIndices": [k], "sortedIndices": []}})
            i += 1
            k += 1

        while j < len(right):
            arr_copy[k] = right[j]
            steps.append({"type": "bars", "payload": {"array": arr_copy, "pivotIndex": -1, "swapIndices": [k], "sortedIndices": []}})
            j += 1
            k += 1

    def _merge_sort(l, r):
        if l < r:
            m = (l + r) // 2
            _merge_sort(l, m)
            _merge_sort(m + 1, r)
            merge(l, m, r)

    _merge_sort(0, n - 1)
    steps.append({"type": "bars", "payload": {"array": arr_copy, "pivotIndex": -1, "swapIndices": [], "sortedIndices": list(range(n))}})
    steps.append({"type": "message", "payload": "Merge Sort Complete!"})
    return steps

def insertion_sort(arr: List[int]) -> List[Dict[str, Any]]:
    steps = []
    arr_copy = arr[:]
    n = len(arr_copy)
    for i in range(1, n):
        key = arr_copy[i]
        j = i - 1
        
        steps.append({"type": "bars", "payload": {"array": arr_copy, "pivotIndex": i, "swapIndices": [i, j], "sortedIndices": list(range(i))}})

        while j >= 0 and key < arr_copy[j]:
            arr_copy[j + 1] = arr_copy[j]
            steps.append({"type": "bars", "payload": {"array": arr_copy, "pivotIndex": -1, "swapIndices": [j+1, j], "sortedIndices": list(range(i))}})
            j -= 1
        
        arr_copy[j + 1] = key
        steps.append({"type": "bars", "payload": {"array": arr_copy, "pivotIndex": -1, "swapIndices": [j+1], "sortedIndices": list(range(i+1))}})
    
    steps.append({"type": "bars", "payload": {"array": arr_copy, "pivotIndex": -1, "swapIndices": [], "sortedIndices": list(range(n))}})
    steps.append({"type": "message", "payload": "Insertion Sort Complete!"})
    return steps

# --- API Endpoint ---

@app.post("/sort")
async def sort_array(request: fastapi.Request):
    content = await request.json()
    array_to_sort = content.get("array")
    algorithm = content.get("algorithm", "quick")

    if not isinstance(array_to_sort, list) or not all(isinstance(x, int) for x in array_to_sort):
        raise fastapi.HTTPException(status_code=400, detail="Invalid array format. Must be a list of integers.")

    sort_function = {
        "selection": selection_sort,
        "quick": quick_sort,
        "merge": merge_sort,
        "insertion": insertion_sort,
    }.get(algorithm)

    if not sort_function:
        raise fastapi.HTTPException(status_code=400, detail=f"Unknown algorithm: {algorithm}")

    # Use a generator to stream steps
    async def stream_steps():
        steps = sort_function(array_to_sort)
        for step in steps:
            yield json.dumps(step) + "\n"
            # Simulate animation delay - in a real scenario, the frontend controls speed
            # For streaming, we send steps as fast as they are generated
            # The frontend will use setTimeout based on its animationSpeed setting
            await fastapi.concurrency.sleep(0.001) # Small delay to allow event loop to breathe

    return fastapi.responses.StreamingResponse(stream_steps(), media_type="application/x-ndjson")


@app.get("/health")
def health_check():
    return {"status": "ok"}

# --- Main Execution ---

if __name__ == "__main__":
    # For development, run with uvicorn
    # To run: uvicorn backend.main:app --reload --port 8000
    # The frontend will connect to http://localhost:8000
    uvicorn.run(app, host="0.0.0.0", port=8000)
