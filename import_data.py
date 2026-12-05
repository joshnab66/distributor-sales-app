import pandas as pd
from database import SessionLocal
from models import Retailer, Product, Sale

df = pd.read_excel("sales_clean_anonymized.xlsx")
db = SessionLocal()

# Clear old data so the script can be run again safely
db.query(Sale).delete()
db.query(Product).delete()
db.query(Retailer).delete()
db.commit()

import pandas as pd
from database import SessionLocal
from models import Retailer, Product, Sale

df = pd.read_excel("sales_clean_anonymized.xlsx")
df = df.fillna({"gross": 0, "scheme_disc": 0, "free_value": 0})
db = SessionLocal()

# Clear old data so the script can be run again safely
db.query(Sale).delete()
db.query(Product).delete()
db.query(Retailer).delete()
db.commit()

# 1. Retailers
for _, r in df.drop_duplicates("retailer_id").iterrows():
    db.add(Retailer(id=r["retailer_id"], sm_name=r["sm_name"], route_name=r["route_name"]))
db.commit()

# 2. Products
for _, p in df.drop_duplicates("product_code").iterrows():
    db.add(Product(
        product_code=int(p["product_code"]),
        product_description=p["product_description"],
        brand_name=p["brand_name"],
        mrp=int(p["mrp"]),
    ))
db.commit()

# 3. Sales and returns
for _, s in df.iterrows():
    db.add(Sale(
        bill_number=s["bill_number"],
        bill_date=s["bill_date"].date(),
        retailer_id=s["retailer_id"],
        product_code=int(s["product_code"]),
        record_type=s["record_type"],
        status=s["status"],
        total_qty_ea=int(s["total_qty_ea"]),
        taxable_value=float(s["taxable_value"]),
        tax_amount=float(s["tax_amount"]),
        net_amount=float(s["net_amount"]),
        gross=float(s["gross"]),
        scheme_disc=float(s["scheme_disc"]),
        free_value=float(s["free_value"]),
    ))
db.commit()
db.close()

print("Import complete.")