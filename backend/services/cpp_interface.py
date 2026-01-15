"""
C++ Interface - Subprocess wrapper for C++ ABC implementation
"""

import asyncio
import json
import logging
import subprocess
from pathlib import Path
from typing import Dict, Any, Optional

from ..config import settings

logger = logging.getLogger(__name__)


class CppInterface:
    def __init__(self):
        self.executable = Path(settings.CPP_EXECUTABLE)
        self.timeout = 300  # 5 minutes max
    
    def is_available(self) -> bool:
        """Check if C++ executable is available"""
        return self.executable.exists()
    
    async def run(self, 
                  function: str,
                  dimension: int,
                  colony_size: int = 50,
                  max_iterations: int = 1000,
                  trial_limit: int = 100,
                  seed: Optional[int] = None) -> Optional[Dict[str, Any]]:
        """Run C++ ABC implementation"""
        
        if not self.is_available():
            logger.warning(f"C++ executable not found at {self.executable}")
            return None
        
        cmd = [
            str(self.executable),
            "--function", function,
            "--dimension", str(dimension),
            "--colony", str(colony_size),
            "--iterations", str(max_iterations),
            "--trial", str(trial_limit),
            "--json"
        ]
        
        if seed is not None:
            cmd.extend(["--seed", str(seed)])
        
        try:
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await asyncio.wait_for(
                process.communicate(),
                timeout=self.timeout
            )
            
            if process.returncode != 0:
                logger.error(f"C++ process failed: {stderr.decode()}")
                return None
            
            output = stdout.decode().strip()
            result = json.loads(output)
            return result
            
        except asyncio.TimeoutError:
            logger.error("C++ process timed out")
            process.kill()
            return None
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse C++ output: {e}")
            return None
        except Exception as e:
            logger.error(f"C++ interface error: {e}")
            return None
    
    async def run_batch(self, configs: list) -> list:
        """Run multiple C++ experiments in parallel"""
        tasks = [self.run(**config) for config in configs]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        return [r if not isinstance(r, Exception) else None for r in results]
