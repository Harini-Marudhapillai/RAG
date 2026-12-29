
from mcp.server.mcpserver import MCPServer
from pydantic import BaseModel, Field, ValidationError

mcp = MCPServer("Vehicle Rental Management")

vehicles = []
rentals = []


# Pydantic models
class Vehicle(BaseModel):
    vehicle_id: int = Field(gt=0)
    model: str = Field(min_length=2)
    type: str = Field(min_length=2)
    rental_price: float = Field(gt=0)


class Rental(BaseModel):
    vehicle_id: int = Field(gt=0)
    customer_name: str = Field(min_length=2)
    days: int = Field(gt=0)


# Add vehicle
@mcp.tool()
def add_vehicle(vehicle_id: int, model: str,
                type: str, rental_price: float):
    """Add a new vehicle to the rental system."""

    try:
        vehicle = Vehicle(
            vehicle_id=vehicle_id,
            model=model,
            type=type,
            rental_price=rental_price
        )
    except ValidationError as e:
        return str(e)

    for v in vehicles:
        if v["vehicle_id"] == vehicle_id:
            return "Vehicle ID already exists"

    data = vehicle.model_dump()
    data["available"] = True
    vehicles.append(data)

    return "Vehicle added successfully"


# View all vehicles
@mcp.tool()
def view_vehicles():
    """View all vehicles."""

    return vehicles


# Search vehicle by type
@mcp.tool()
def search_vehicle(vehicle_type: str):
    """Search vehicles by type such as Car or Bike."""

    result = []

    for v in vehicles:
        if v["type"].lower() == vehicle_type.lower():
            result.append(v)

    return result


# Rent vehicle
@mcp.tool()
def rent_vehicle(vehicle_id: int, customer_name: str, days: int):
    """Rent a vehicle and calculate the total rental cost."""

    try:
        rental = Rental(
            vehicle_id=vehicle_id,
            customer_name=customer_name,
            days=days
        )
    except ValidationError as e:
        return str(e)

    for v in vehicles:
        if v["vehicle_id"] == vehicle_id:

            if not v["available"]:
                return "Vehicle is already rented"

            cost = v["rental_price"] * days
            v["available"] = False

            rental_data = {
                "vehicle_id": vehicle_id,
                "customer_name": customer_name,
                "days": days,
                "total_cost": cost,
                "status": "Rented"
            }

            rentals.append(rental_data)

            return {
                "message": "Vehicle rented successfully",
                "rental_details": rental_data
            }

    return "Vehicle not found"


# Return vehicle
@mcp.tool()
def return_vehicle(vehicle_id: int):
    """Return a rented vehicle."""

    for v in vehicles:
        if v["vehicle_id"] == vehicle_id:

            if v["available"]:
                return "Vehicle is not currently rented"

            v["available"] = True

            for r in rentals:
                if r["vehicle_id"] == vehicle_id and r["status"] == "Rented":
                    r["status"] = "Returned"
                    break

            return "Vehicle returned successfully"

    return "Vehicle not found"


# Update vehicle
@mcp.tool()
def update_vehicle(vehicle_id: int, model: str,
                   type: str, rental_price: float):
    """Update vehicle details."""

    try:
        vehicle = Vehicle(
            vehicle_id=vehicle_id,
            model=model,
            type=type,
            rental_price=rental_price
        )
    except ValidationError as e:
        return str(e)

    for v in vehicles:
        if v["vehicle_id"] == vehicle_id:

            if not v["available"]:
                return "Cannot update a rented vehicle"

            v.update(vehicle.model_dump())
            return "Vehicle updated successfully"

    return "Vehicle not found"


# Delete vehicle
@mcp.tool()
def delete_vehicle(vehicle_id: int):
    """Delete an available vehicle."""

    for v in vehicles:
        if v["vehicle_id"] == vehicle_id:

            if not v["available"]:
                return "Cannot delete a rented vehicle"

            vehicles.remove(v)
            return "Vehicle deleted successfully"

    return "Vehicle not found"


# View rental details
@mcp.tool()
def view_rentals():
    """View all rental records and their status."""

    return rentals


if __name__ == "__main__":
    mcp.run()
