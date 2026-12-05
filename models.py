from sqlalchemy import Column, Integer, String, Float, Date, ForeignKey
from sqlalchemy.orm import relationship
from database import Base


class Retailer(Base):
    __tablename__ = "retailers"

    id = Column(String, primary_key=True)
    sm_name = Column(String)
    route_name = Column(String)


class Product(Base):
    __tablename__ = "products"

    product_code = Column(Integer, primary_key=True)
    product_description = Column(String)
    brand_name = Column(String)
    mrp = Column(Integer)


class Sale(Base):
    __tablename__ = "sales"

    id = Column(Integer, primary_key=True, index=True)
    bill_number = Column(String, nullable=False)
    bill_date = Column(Date, nullable=False)
    retailer_id = Column(String, ForeignKey("retailers.id"), nullable=False)
    product_code = Column(Integer, ForeignKey("products.product_code"), nullable=False)
    record_type = Column(String, nullable=False)
    status = Column(String)
    total_qty_ea = Column(Integer)
    taxable_value = Column(Float)
    tax_amount = Column(Float)
    net_amount = Column(Float)
    gross = Column(Float)
    scheme_disc = Column(Float)
    free_value = Column(Float)

    retailer = relationship("Retailer")
    product = relationship("Product")