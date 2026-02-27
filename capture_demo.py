"""Capture the offline demo output to a JSON file for the HTML terminal viewer."""
import asyncio
import sys
import os
import json
import re

# Override print functions to capture output
captured_lines = []

class OutputCapture:
    def __init__(self):
        self.lines = []
    
    def write(self, text):
        self.lines.append(text)
        sys.__stdout__.write(text)
        sys.__stdout__.flush()
    
    def flush(self):
        sys.__stdout__.flush()

async def main():
    os.system("")
    capture = OutputCapture()
    old_stdout = sys.stdout
    sys.stdout = capture
    
    # Monkey-patch time.sleep to reduce delays for capture
    import time
    original_sleep = time.sleep
    time.sleep = lambda x: original_sleep(min(x, 0.05))
    
    # Run the demo
    import demo_offline
    await demo_offline.run_demo()
    
    sys.stdout = old_stdout
    time.sleep = original_sleep
    
    # Combine captured output
    raw_output = "".join(capture.lines)
    
    # Split into lines and create JSON
    lines = raw_output.split("\n")
    
    # Save as JSON for the HTML viewer
    with open("demo_output.json", "w", encoding="utf-8") as f:
        json.dump({"lines": lines, "total": len(lines)}, f, ensure_ascii=False, indent=2)
    
    # Also save raw text
    with open("demo_output.txt", "w", encoding="utf-8") as f:
        f.write(raw_output)
    
    print(f"\n✓ Captured {len(lines)} lines to demo_output.json and demo_output.txt")

if __name__ == "__main__":
    asyncio.run(main())
