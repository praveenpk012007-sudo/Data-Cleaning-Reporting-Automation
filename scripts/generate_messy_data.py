import os
import csv
import random
from datetime import datetime, timedelta

def generate_messy_data(output_path, num_rows=1000):
    # Ensure directory exists
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    categories = ['Electronics', 'Clothing', 'Home & Kitchen', 'Books', 'Sports & Outdoors']
    category_variations = {
        'Electronics': ['Electronics', 'electronics', 'ELECTRONICS', 'Elec.'],
        'Clothing': ['Clothing', 'clothing', 'CLOTHING', '  clothing  '],
        'Home & Kitchen': ['Home & Kitchen', 'home & kitchen', 'Home and Kitchen', 'HOME & KITCHEN'],
        'Books': ['Books', 'books', 'BOOKS', '  Books'],
        'Sports & Outdoors': ['Sports & Outdoors', 'sports & outdoors', 'SPORTS & OUTDOORS', 'Sports']
    }
    
    regions = ['North', 'South', 'East', 'West']
    region_variations = {
        'North': ['North', 'north', 'NORTH', '  North  '],
        'South': ['South', 'south', 'SOUTH', 'suoth'], # typo
        'East': ['East', 'east', 'EAST'],
        'West': ['West', 'west', 'WEST', '  west']
    }
    
    products = {
        'Electronics': ['Smartphone', 'Laptop', 'Wireless Headphones', 'Smartwatch', 'Bluetooth Speaker'],
        'Clothing': ['T-Shirt', 'Jeans', 'Jacket', 'Sneakers', 'Socks'],
        'Home & Kitchen': ['Coffee Maker', 'Blender', 'Toaster', 'Air Fryer', 'Dinnerware Set'],
        'Books': ['Fiction Novel', 'Science Textbook', 'Biography', 'Cookbook', 'Self-Help Book'],
        'Sports & Outdoors': ['Yoga Mat', 'Dumbbells', 'Water Bottle', 'Running Shoes', 'Camping Tent']
    }
    
    payment_methods = ['Credit Card', 'PayPal', 'Debit Card', 'Cash']
    payment_variations = {
        'Credit Card': ['Credit Card', 'credit card', 'CREDIT CARD', 'CC'],
        'PayPal': ['PayPal', 'paypal', 'PAYPAL'],
        'Debit Card': ['Debit Card', 'debit card', 'DEBIT CARD'],
        'Cash': ['Cash', 'cash', 'CASH']
    }
    
    first_names = ['John', 'Jane', 'Michael', 'Emily', 'David', 'Sarah', 'James', 'Jessica', 'Robert', 'Karen']
    last_names = ['Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Miller', 'Davis', 'Garcia', 'Rodriguez', 'Wilson']
    
    start_date = datetime(2025, 1, 1)
    
    # Write to CSV
    with open(output_path, mode='w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        # Header
        writer.writerow([
            'Transaction ID', 'Order Date', 'Customer Name', 'Customer Email', 
            'Product Category', 'Product Name', 'Units Sold', 'Unit Price', 
            'Total Revenue', 'Region', 'Payment Method'
        ])
        
        generated_transactions = []
        
        for i in range(1, num_rows + 1):
            # 1. Transaction ID
            # Sometimes missing or duplicated
            tx_id = f"TXN-{10000 + i}"
            if random.random() < 0.02:
                tx_id = "" # Missing ID
            
            # 2. Order Date
            # Multiple date formats or missing
            date_obj = start_date + timedelta(days=random.randint(0, 500))
            if random.random() < 0.03:
                order_date = "" # Missing
            else:
                rand_format = random.random()
                if rand_format < 0.40:
                    order_date = date_obj.strftime('%Y-%m-%d') # Standard ISO
                elif rand_format < 0.70:
                    order_date = date_obj.strftime('%m/%d/%Y') # US format
                elif rand_format < 0.85:
                    order_date = date_obj.strftime('%d-%m-%Y') # European format
                elif rand_format < 0.95:
                    order_date = date_obj.strftime('%Y/%m/%d') # Alternative slash
                else:
                    order_date = f"Date: {date_obj.strftime('%b %d, %Y')}" # Messy format
            
            # 3. Customer Name
            if random.random() < 0.03:
                cust_name = "" # Missing name
            else:
                cust_name = f"{random.choice(first_names)} {random.choice(last_names)}"
                if random.random() < 0.20:
                    # Casing variations or leading spaces
                    if random.random() < 0.5:
                        cust_name = cust_name.upper()
                    else:
                        cust_name = f"  {cust_name}  "
            
            # 4. Customer Email
            if cust_name:
                clean_name = "".join(c for c in cust_name if c.isalnum()).lower()
                email = f"{clean_name}@example.com"
                if random.random() < 0.05:
                    email = f"{clean_name}example.com" # Missing @
                elif random.random() < 0.05:
                    email = f" {email} " # Spaces
                elif random.random() < 0.05:
                    email = f"{clean_name.upper()}@EXAMPLE.COM" # Uppercase
            else:
                email = ""
                
            # 5. Category and Product
            cat = random.choice(categories)
            prod = random.choice(products[cat])
            
            cat_val = random.choice(category_variations[cat])
            if random.random() < 0.02:
                cat_val = "" # Missing category
            
            # 6. Units Sold
            # Numeric errors, missing, negative, decimals
            if random.random() < 0.04:
                units = "" # Missing
            else:
                if random.random() < 0.03:
                    units = -random.randint(1, 5) # Negative quantity
                elif random.random() < 0.05:
                    units = f"{random.randint(1, 10)}.0" # Decimal representation as string
                else:
                    units = random.randint(1, 10)
            
            # 7. Unit Price
            # Formatting as currency string, missing, negative
            base_price = random.uniform(10.0, 500.0)
            if random.random() < 0.04:
                price = "" # Missing
            else:
                if random.random() < 0.03:
                    price = f"-${base_price:.2f}" # Negative currency string
                elif random.random() < 0.30:
                    price = f"${base_price:.2f}" # Currency string
                else:
                    price = round(base_price, 2)
            
            # 8. Total Revenue
            # Often missing, sometimes wrong, or calculated later
            if random.random() < 0.50:
                tot_revenue = "" # To be computed
            else:
                try:
                    # Let's write a formula string or messy calculated value
                    u_val = float(str(units).replace('-', '')) if units else 1
                    p_val = float(str(price).replace('$', '').replace('-', '')) if price else 10.0
                    if random.random() < 0.05:
                        tot_revenue = u_val * p_val * 1.5 # Incorrect calculation
                    else:
                        tot_revenue = round(u_val * p_val, 2)
                except ValueError:
                    tot_revenue = ""
            
            # 9. Region
            reg_val = random.choice(region_variations[random.choice(regions)])
            if random.random() < 0.03:
                reg_val = "" # Missing region
            
            # 10. Payment Method
            pay_val = random.choice(payment_variations[random.choice(payment_methods)])
            if random.random() < 0.03:
                pay_val = "" # Missing payment method
                
            row_data = [tx_id, order_date, cust_name, email, cat_val, prod, units, price, tot_revenue, reg_val, pay_val]
            generated_transactions.append(row_data)
            writer.writerow(row_data)
            
        # 11. Add duplicate records explicitly (around 4% duplicates)
        for _ in range(int(num_rows * 0.04)):
            dup_row = random.choice(generated_transactions).copy()
            # Write exact duplicate
            writer.writerow(dup_row)
            
        # 12. Add some partial duplicates (same Transaction ID, different data)
        for _ in range(int(num_rows * 0.01)):
            dup_row = random.choice(generated_transactions).copy()
            if dup_row[0]: # If ID exists
                dup_row[6] = random.randint(1, 10) # Change units
                dup_row[8] = "" # Empty revenue to force cleaning recalculation
                writer.writerow(dup_row)

    print(f"Generated messy dataset at: {output_path}")

if __name__ == '__main__':
    generate_messy_data('data/raw_sales_data.csv', 1000)
