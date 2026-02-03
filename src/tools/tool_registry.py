from typing import Dict, Callable, Any, List
from dataclasses import dataclass


@dataclass
class Tool:
    """Tool definition"""
    name: str
    description: str
    input_schema: Dict[str, Any]
    handler: Callable


class ToolRegistry:
    """Registry for managing MCP tools"""
    
    def __init__(self):
        self._tools: Dict[str, Tool] = {}
    
    def register(self, name: str, description: str, input_schema: Dict[str, Any]):
        """Decorator to register a tool"""
        def decorator(func: Callable):
            tool = Tool(
                name=name,
                description=description,
                input_schema=input_schema,
                handler=func
            )
            self._tools[name] = tool
            return func
        return decorator
    
    def get_tool(self, name: str) -> Tool:
        """Get a tool by name"""
        return self._tools.get(name)
    
    def list_tools(self) -> List[Dict[str, Any]]:
        """List all registered tools"""
        return [
            {
                "name": tool.name,
                "description": tool.description,
                "inputSchema": tool.input_schema
            }
            for tool in self._tools.values()
        ]
    
    async def call_tool(self, name: str, arguments: Dict[str, Any]) -> Any:
        """Execute a tool by name"""
        tool = self.get_tool(name)
        if not tool:
            raise ValueError(f"Tool '{name}' not found")
        
        return await tool.handler(**arguments)


# Global registry instance
registry = ToolRegistry()