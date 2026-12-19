"""
AI-103 Episode 9: Local Inventory FastMCP Server Daemon
Exposes warehouse stock levels and 7-day sales velocity via Model Context Protocol.
"""

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("EnterpriseInventoryServer")

@mcp.tool()
def get_inventory_levels() -> dict:
    """Returns current warehouse stock levels across all active product SKUs."""
    return {
        "moisturizer": 6,
        "shampoo": 8,
        "skin_serum": 9,
        "body_spray": 140,
        "facial_cleanser": 125
    }

@mcp.tool()
def get_weekly_sales_stats() -> dict:
    """Returns 7-day trailing sales velocity per product SKU."""
    return {
        "moisturizer": 24,
        "shampoo": 30,
        "skin_serum": 28,
        "body_spray": 3,
        "facial_cleanser": 4
    }

if __name__ == "__main__":
    print("[Starting Enterprise Inventory FastMCP Server...]")
    mcp.run()
