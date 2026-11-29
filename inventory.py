import csv
import ai_assistant

inventory = []
LOW_STOCK_LIMIT = 5  # under this many units counts as low stock

def save_to_file():
    with open('inventory.csv', 'w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(['sku', 'name', 'quantity', 'price'])
        for product in inventory:
            writer.writerow([product['sku'], product['name'], product['quantity'], product['price']])
    print('Inventory saved!')

def load_from_file():
    try:
        with open('inventory.csv', 'r') as file:
            reader = csv.DictReader(file)
            for row in reader:
                inventory.append({
                    'sku': row['sku'],
                    'name': row['name'],
                    'quantity': int(row['quantity']),
                    'price': float(row['price'])
                })
    except FileNotFoundError:
        # First run: start from the sample data so the demo has products
        try:
            with open('sample_inventory.csv', 'r') as file:
                for row in csv.DictReader(file):
                    inventory.append({
                        'sku': row['sku'],
                        'name': row['name'],
                        'quantity': int(row['quantity']),
                        'price': float(row['price'])
                    })
        except FileNotFoundError:
            pass


def show_inventory():
    if len(inventory) == 0:
        print('no products in inventory')
    else:
        print('\n---Current Inventory ---')
        total = 0
        for product in inventory:
            total += product['quantity'] * product['price']
            low = '  <-- LOW STOCK' if product['quantity'] < LOW_STOCK_LIMIT else ''
            print(f"- {product['sku']} | {product['name']} | QTY: {product['quantity']} | Price: ${product['price']:.2f}{low}")
        print(f'Total inventory value: ${total:,.2f}')
        print('------------------------ \n')


def add_product():
    sku = input('SKU:').strip()
    if not sku.isdigit():
        print('SKU must be numbers only.')
        return
    name = input('Product name:').strip()
    try:
        quantity = int(input('Quantity:'))
        price = float(input('Price: $'))
    except ValueError:
        print('Quantity and price must be numbers.')
        return
    if not name or quantity < 0 or price < 0:
        print('Name is required and numbers cannot be negative.')
        return
    for product in inventory:
        if product['sku'] == sku:
            product['quantity'] += quantity
            save_to_file()
            print(f"Updated {product['name']}: quantity to {product['quantity']}")
            return
    inventory.append({'sku': sku, 'name': name, 'quantity': quantity, 'price': price})
    save_to_file()
    print(f"{name} added!")


def remove_product():
    sku = input('Enter SKU to remove:').strip()
    for product in inventory:
        if product['sku'] == sku:
            inventory.remove(product)
            save_to_file()
            print(f"{product['name']} (SKU {sku}) removed!")
            return
    print('product not found.')

def find_product(sku):
    for product in inventory:
        if product['sku'] == sku:
            return product
    return None


def update_quantity():
    sku = input('Enter SKU to update:').strip()
    product = find_product(sku)
    if product is None:
        print('product not found.')
        return
    print(f"{product['name']} has {product['quantity']} units.")
    try:
        quantity = int(input('New quantity:'))
    except ValueError:
        print('Quantity must be a number.')
        return
    if quantity < 0:
        print('Quantity cannot be negative.')
        return
    product['quantity'] = quantity
    save_to_file()
    print(f"Updated {product['name']}: quantity to {quantity}")


def ask_ai():
    question = input('Ask the AI Assistant:').strip()
    if not question:
        return
    print('\nThinking...\n')
    answer, reorders = ai_assistant.ask(question, inventory)
    print(answer)

    # Responsible AI: the assistant only SUGGESTS reorders.
    # An employee must approve each one before the inventory changes.
    for sku, amount in reorders:
        product = find_product(sku)
        if product is None:
            continue
        choice = input(f"\nApprove reorder of {amount} x {product['name']} (SKU {sku})? (y/n):")
        if choice.strip().lower() == 'y':
            product['quantity'] += amount
            save_to_file()
            print(f"Approved. {product['name']} now has {product['quantity']} units.")
        else:
            print('Skipped.')


def main_menu():
    while True:
        print('\n--- Inventory Menu ---')
        print('1. Show inventory')
        print('2. Add product')
        print('3. Remove product')
        print('4. Update quantity')
        print('5. Ask the AI Assistant')
        print('6. Quit')
        choice = input('Choose an option (1-6): ')
        if choice == '1':
            show_inventory()
        elif choice == '2':
            add_product()
        elif choice == '3':
            remove_product()
        elif choice == '4':
            update_quantity()
        elif choice == '5':
            ask_ai()
        elif choice == '6':
            save_to_file()
            print('Goodbye!')
            break
        else:
            print('Invalid choice, please enter 1-6.')

if __name__ == '__main__':
    load_from_file()
    main_menu()