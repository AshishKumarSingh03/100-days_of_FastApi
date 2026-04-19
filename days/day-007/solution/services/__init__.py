# Services for E-commerce API
from schemas import CustomerResponse, ProductResponse, OrderResponse
from datetime import datetime


class CustomerService:
    """Service layer for customer business logic"""
    
    def __init__(self, db: list):
        self.db = db
    
    async def get_customer(self, customer_id: int) -> CustomerResponse | None:
        """Get customer by ID"""
        for customer in self.db:
            if customer["id"] == customer_id:
                return CustomerResponse(**customer)
        return None
    
    async def create_customer(self, customer_data: dict) -> CustomerResponse:
        """Create new customer"""
        customer_data["created_at"] = datetime.now()
        self.db.append(customer_data)
        return CustomerResponse(**customer_data)


class ProductService:
    """Service layer for product business logic"""
    
    def __init__(self, db: list):
        self.db = db
    
    async def get_product(self, product_id: int) -> ProductResponse | None:
        """Get product by ID"""
        for product in self.db:
            if product["id"] == product_id:
                return ProductResponse(**product)
        return None
    
    async def check_availability(self, product_id: int, quantity: int) -> bool:
        """Check if product is available in requested quantity"""
        product = await self.get_product(product_id)
        return product and product.stock >= quantity
    
    async def update_stock(self, product_id: int, quantity: int):
        """Update product stock after order"""
        for product in self.db:
            if product["id"] == product_id:
                product["stock"] -= quantity


class OrderService:
    """Service layer for order business logic"""
    
    def __init__(self, db: list, product_service: ProductService):
        self.db = db
        self.product_service = product_service
    
    async def create_order(
        self,
        customer_id: int,
        product_id: int,
        quantity: int
    ) -> OrderResponse | None:
        """
        Create order with business logic:
        - Check product availability
        - Calculate total price
        - Update stock
        """
        # Check availability
        available = await self.product_service.check_availability(
            product_id, quantity
        )
        if not available:
            return None
        
        # Get product for pricing
        product = await self.product_service.get_product(product_id)
        
        # Create order
        order_data = {
            "id": len(self.db) + 1,
            "customer_id": customer_id,
            "product_id": product_id,
            "quantity": quantity,
            "total_price": product.price * quantity,
            "status": "confirmed",
            "created_at": datetime.now()
        }
        
        # Update stock
        await self.product_service.update_stock(product_id, quantity)
        
        self.db.append(order_data)
        return OrderResponse(**order_data)
