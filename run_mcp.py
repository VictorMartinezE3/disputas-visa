import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.mcp.servidor import mcp

if __name__ == "__main__":
    print("Iniciando servidor MCP...")
    mcp.run()
