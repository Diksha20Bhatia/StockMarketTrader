import httpx
from typing import Dict, Any
import os

class MCPClient:
    """
    Client for interacting with MCP servers.
    Each MCP server exposes tools via HTTP endpoints.
    """
    
    def __init__(self):
        self.base_urls = {
            "market-data-mcp": os.getenv("MARKET_DATA_MCP_URL", "http://localhost:8001"),
            "broker-mcp": os.getenv("BROKER_MCP_URL", "http://localhost:8002"),
            "news-mcp": os.getenv("NEWS_MCP_URL", "http://localhost:8003"),
            "notify-mcp": os.getenv("NOTIFY_MCP_URL", "http://localhost:8004")
        }
        self.timeout = 30.0
    
    async def call_tool(self, server: str, tool: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Call a tool on an MCP server.
        
        Args:
            server: MCP server name (e.g., "market-data-mcp")
            tool: Tool name (e.g., "get_stock_price")
            params: Tool parameters
        
        Returns:
            Tool execution result
        """
        if server not in self.base_urls:
            raise ValueError(f"Unknown MCP server: {server}")
        
        url = f"{self.base_urls[server]}/tools/{tool}"
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                response = await client.post(url, json=params)
                response.raise_for_status()
                return response.json()
            except httpx.HTTPError as e:
                print(f"Error calling {server}.{tool}: {e}")
                return {"error": str(e)}
    
    async def list_tools(self, server: str) -> Dict[str, Any]:
        """
        List available tools on an MCP server.
        """
        if server not in self.base_urls:
            raise ValueError(f"Unknown MCP server: {server}")
        
        url = f"{self.base_urls[server]}/tools"
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                response = await client.get(url)
                response.raise_for_status()
                return response.json()
            except httpx.HTTPError as e:
                print(f"Error listing tools for {server}: {e}")
                return {"error": str(e)}
