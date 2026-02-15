from sqlalchemy import Column, Integer, String, Float, ForeignKey, Text, Date, Boolean, DECIMAL, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .database import Base

class Customer(Base):
    __tablename__ = "customers"
    customer_id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    phone = Column(String)
    registration_date = Column(Date, server_default=func.current_date())
    is_active = Column(Boolean, default=True)

class Employee(Base):
    __tablename__ = "employees"
    employee_id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    position = Column(String, nullable=False)
    hire_date = Column(Date, nullable=False)
    salary = Column(DECIMAL(10, 2))
    email = Column(String, unique=True, nullable=False)

class ProductCategory(Base):
    __tablename__ = "productcategories"
    category_id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    description = Column(Text)
    parent_category_id = Column(Integer, ForeignKey("productcategories.category_id"), nullable=True)
    is_active = Column(Boolean, default=True)

class ProductType(Base):
    __tablename__ = "producttypes"
    type_id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    description = Column(Text)
    origin_country = Column(String)
    harvest_year = Column(Integer)
    is_organic = Column(Boolean, default=False)

class Product(Base):
    __tablename__ = "products"
    product_id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    price = Column(DECIMAL(10, 2), nullable=False) 
    description = Column(Text)
    type_id = Column(Integer, ForeignKey("producttypes.type_id"))
    category_id = Column(Integer, ForeignKey("productcategories.category_id"))

    reviews = relationship("Review", back_populates="product")
    inventory = relationship("Inventory", back_populates="product", uselist=False)

class Inventory(Base):
    __tablename__ = "inventory"
    inventory_id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.product_id"))
    quantity_available = Column(Integer, nullable=False)
    location = Column(String)
    min_stock_level = Column(Integer, default=10)
    last_update = Column(Date, server_default=func.current_date())

    product = relationship("Product", back_populates="inventory")

class Supply(Base):
    __tablename__ = "supplies"
    supply_id = Column(Integer, primary_key=True, index=True)
    supplier_name = Column(String, nullable=False)
    supply_date = Column(Date, nullable=False)
    product_id = Column(Integer, ForeignKey("products.product_id"))
    quantity = Column(Integer, nullable=False)
    cost = Column(DECIMAL(10, 2), nullable=False)

class Order(Base):
    __tablename__ = "orders"
    order_id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.customer_id"))
    order_date = Column(Date, server_default=func.current_date())
    total_amount = Column(DECIMAL(10, 2))
    status = Column(String, nullable=False)
    employee_id = Column(Integer, ForeignKey("employees.employee_id"), nullable=True)

    items = relationship("OrderItem", back_populates="order")

class OrderItem(Base):
    __tablename__ = "orderitems"
    item_id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.order_id"))
    product_id = Column(Integer, ForeignKey("products.product_id"))
    quantity = Column(Integer, nullable=False)
    price_per_unit = Column(DECIMAL(10, 2))
    subtotal = Column(DECIMAL(10, 2))

    order = relationship("Order", back_populates="items")

class Review(Base):
    __tablename__ = "reviews"
    review_id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.product_id"))
    customer_id = Column(Integer, ForeignKey("customers.customer_id"))
    rating = Column(Integer)
    comment = Column(Text)
    review_date = Column(Date, server_default=func.current_date())
    is_complaint = Column(Boolean, default=False)
    
    product = relationship("Product", back_populates="reviews")

class AuditLog(Base):
    __tablename__ = "auditlog"
    log_id = Column(Integer, primary_key=True, index=True)
    table_name = Column(String)
    operation = Column(String)
    row_id = Column(Integer)
    change_date = Column(DateTime, server_default=func.now())