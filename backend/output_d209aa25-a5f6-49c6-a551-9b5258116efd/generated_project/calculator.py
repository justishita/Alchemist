def add(x, y):
    """Adds two numbers together."""
    return x + y

def subtract(x, y):
    """Subtracts the second number from the first."""
    return x - y

def multiply(x, y):
    """Multiplies two numbers."""
    return x * y

def divide(x, y):
    """Divides the first number by the second. Handles division by zero."""
    if y == 0:
        return "Error: Division by zero"
    return x / y

def calculator():
    """Runs the simple calculator application."""
    print("Simple Calculator")
    print("Operations: +, -, *, /")

    while True:
        try:
            num1 = float(input("Enter first number: "))
            op = input("Enter operation (+, -, *, /): ")
            num2 = float(input("Enter second number: "))

            if op == '+':
                result = add(num1, num2)
            elif op == '-':
                result = subtract(num1, num2)
            elif op == '*':
                result = multiply(num1, num2)
            elif op == '/':
                result = divide(num1, num2)
            else:
                result = "Error: Invalid operation"

            print(f"Result: {result}")

        except ValueError:
            print("Error: Invalid input. Please enter numbers only.")
        except Exception as e:
            print(f"An unexpected error occurred: {e}")

        another = input("Do you want to perform another calculation? (yes/no): ").lower()
        if another != 'yes':
            break

    print("Calculator closed.")

if __name__ == "__main__":
    calculator()
