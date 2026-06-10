import os
from pydantic_ai import Agent
from dotenv import load_dotenv
from mock_database import ORDERS, INVENTORY

load_dotenv()

agent = Agent(
    os.getenv("AI_MODEL", "openai:gpt-5.4-mini"),
    system_prompt="""You are a customer service assistant. Use your tools to
    look up order information, check inventory, and calculate shipping costs.
    Always provide accurate, helpful responses based on the tool results.""",
)


@agent.tool_plain
def get_order_status(order_id: str) -> str:
    """
    Look up the current status of an order.

    Args:
        order_id: The unique identifier for the order (e.g., 'ORD-001')

    Returns:
        String containing order status and details, or error message
    """
    if order_id not in ORDERS:
        return f"Order ID '{order_id}' not found."

    order = ORDERS[order_id]
    status = order["status"]
    items = ", ".join(order["items"])
    total = order["total"]
    tracking = order.get("tracking", "N/A")

    return f"Order {order_id}: Status: {status}, Items: {items}, Total: ${total:.2f}, Tracking: {tracking}"

@agent.tool_plain
def check_inventory(product_name: str) -> str:
    """
    Check if a product is in stock and get its price.

    Args:
        product_name: Name of the product to check

    Returns:
        Availability and price information, or error if product not found
    """
    
    # Check if product exists
    if product_name not in INVENTORY:
        return f"Product '{product_name}' not found in inventory."

    # Retrieve product details
    product = INVENTORY[product_name]
    available = product["available"]
    price = product["price"]

    # Build response based on availability
    if available > 0:
        return f"{product_name}: In stock ({available} units available), Price: ${price:.2f}"
    else:
        return f"{product_name}: Out of stock, Price: ${price:.2f}"


@agent.tool_plain
def calculate_shipping(destination: str, weight_kg: float) -> str:
    """
    Calculate shipping cost based on destination and weight.

    Args:
        destination: Destination country code (US, CA, UK, etc.)
        weight_kg: Package weight in kilograms

    Returns:
        Estimated shipping cost and delivery time
    """
    # Validate weight
    if weight_kg <= 0:
        return "Error: Weight must be greater than 0 kg."

    if weight_kg > 30:
        return "Error: Package exceeds maximum weight limit (30 kg)."

    # Normalize destination
    destination = destination.upper()

    # Base rate lookup
    base_rates = {
        "US": 10.00,
        "CA": 12.00,
        "UK": 15.00,
        "MX": 18.00,
    }

    base_rate = base_rates.get(destination, 20.00)

    # Weight surcharge ($2 per kg above 1 kg)
    if weight_kg > 1:
        surcharge = (weight_kg - 1) * 2.00
    else:
        surcharge = 0.0

    total_cost = base_rate + surcharge

    # Delivery estimates
    delivery_times = {
        "US": "3-5 business days",
        "CA": "5-7 business days",
        "UK": "7-10 business days",
        "MX": "7-10 business days",
    }

    delivery_estimate = delivery_times.get(destination, "10-14 business days")

    return (
        f"Shipping to {destination}: ${total_cost:.2f}, "
        f"Estimated delivery: {delivery_estimate}"
    )

if __name__ == "__main__":
    print("=== Order Status Query ===")
    result = agent.run_sync("What is the status of order ORD-001?")
    print(result.output)

    print("\n=== Inventory Query (In Stock) ===")
    result = agent.run_sync("Do you have Laptop in stock?")
    print(result.output)

    
    print("\n=== Inventory Query (Not Found) ===")
    result = agent.run_sync("Is Tablet in stock?")
    print(result.output)

    print("\n=== Shipping Query (Valid)===")
    result = agent.run_sync("How much does it cost to ship 2kg to US?")
    print(result.output)

    print("\n=== Shipping Query (Invalid) ===")
    result = agent.run_sync("Calculate shipping cost to US for -1 kg")
    print(result.output)
    
    print("\n=== Shipping Query (Unsupported Country) ===")
    print(agent.run_sync("Calculate shipping cost to FR for 2 kg").output)

