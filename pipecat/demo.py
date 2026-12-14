"""Run the recorded example with a pipeline event log instead of the terminal UI."""
import asyncio

from tutor import run_turn

if __name__ == '__main__':
    asyncio.run(asyncio.wait_for(run_turn(), timeout=45))
