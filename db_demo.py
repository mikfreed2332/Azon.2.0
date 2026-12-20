from db.db_manager import DBManager

db = DBManager()

try:
    product = db.product.get_product_by_sku("EL-002")
    print(product)

    print(db.auth.count_users_by_role("ADMIN"))
finally:
    db.close()