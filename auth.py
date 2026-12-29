"""Accounts: register and login"""
import customer

ADMIN_CODE = "SLOTWISE_2026"   # secret code needed to register as an admin

def is_valid_name(name):
    """A name may have letters, spaces, hyphens, apostrophes and dots.
    It needs at least 2 letters and at most 40 characters."""
    name = name.strip()
    if len(name) > 40:
        return False
    letters_only = name
    for symbol in [" ", "-", "'", "."]:
        letters_only = letters_only.replace(symbol, "")
    return len(letters_only) >= 2 and letters_only.isalpha()


def ask_name(prompt="Your name: "):
    """Keep asking until the user types a valid name."""
    while True:
        name = input(prompt)
        if is_valid_name(name):
            return name.strip()
        print("Invalid name. Use letters only (spaces, - and ' are allowed).")


def check_account_details(users, username, password, name):
    """Check the details of a new account. Returns (True/False, message)."""
    username = username.strip().lower()
    if name.strip() == "":
        return (False, "Name cannot be empty.")
    if any(char.isdigit() for char in name):
        return (False, "Name cannot contain digits")
    if "|" in name or "|" in username or "|" in password:
        return (False, "The character | is not allowed.")
    if len(username) < 3:
        return (False, "Username must have at least 3 characters.")
    if " " in username:
        return (False, "Username cannot contain spaces.")
    if username in users:
        return (False, "This username is already taken.")
    if len(password) < 6:
        return (False, "Password must have at least 6 characters.")
    return (True, "OK")


def register_account(users, username, password, role, name, customer_id=None):
    """Create one account. Returns (True/False, message)."""
    ok, message = check_account_details(users, username, password, name)
    if not ok:
        return (False, message)

    username = username.strip().lower()
    users[username] = {
        "username": username,
        "password": password,
        "role": role,
        "name": name.strip().title(),
        "customer_id": customer_id
    }
    return (True, "Account created.")


def check_login(users, username, password, role):
    """Return the user's record if the login is correct, otherwise None."""
    username = username.strip().lower()
    if username not in users:
        return None
    user = users[username]
    if user["password"] != password:
        return None
    if user["role"] != role:
        return None
    return user


def login_user(users, role):
    """Ask for username and password (3 tries).
    Returns the user's record, or None if the login failed."""
    print("\n--- " + role.upper() + " LOGIN ---")
    attempts = 0
    while attempts < 3:
        username = input("Username: ")
        password = input("Password: ")
        user = check_login(users, username, password, role)
        if user is not None:
            print("Login successful! Welcome, " + user["name"] + ".")
            return user
        attempts = attempts + 1
        print("Wrong username or password. Attempts left: " + str(3 - attempts))
    print("Too many wrong attempts. Going back.")
    return None

def register_admin(users):
    """Register a new admin. Needs the secret code.
    Returns True if an account was created, otherwise False."""
    print("\n--- ADMIN REGISTRATION ---")
    code = input("Admin secret code: ").strip()
    if code != ADMIN_CODE:
        print("Wrong secret code. Registration cancelled.")
        return False
    name = input("Your name: ")
    if any(char.isdigit() for char in name):
        print("Name cannot contain digits")
        return False
    username = input("Choose a username: ")
    password = input("Choose a password (at least 6 characters): ")
    ok, message = register_account(users, username, password, "admin", name)
    print(message)
    return ok


def register_customer_account(users, customers):
    """Register a new customer: a customer record AND a login account.
    Returns True if an account was created, otherwise False."""
    print("\n--- CUSTOMER REGISTRATION ---")
    name = input("Your name: ")
    if any(char.isdigit() for char in name):
        print("Name cannot contain digits")
        return False
    phone = input("Phone number (11 digits): ").strip()
    if not phone.isdigit() or len(phone) != 11:
        print("Phone number must be exactly 11 digits.")
        return False

    # does this phone number already have an account?
    old_id = customer.find_customer(phone, customers)
    if old_id is not None:
        for user in users.values():
            if user["customer_id"] == old_id:
                print("This phone number already has an account.")
                return False

    username = input("Choose a username: ")
    password = input("Choose a password (at least 6 characters): ")

    # check the account details BEFORE creating the customer record
    ok, message = check_account_details(users, username, password, name)
    if not ok:
        print(message)
        return False

    customer_id = customer.register_customer(customers, name, phone)
    if customer_id is None:
        return False
    register_account(users, username, password, "customer", name, customer_id)
    print("Account created! You can now login.")
    return True