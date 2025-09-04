from flask import Flask, flash, render_template, request, redirect, session, url_for
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
import mysql.connector
from flask import redirect, url_for

app = Flask(__name__)
app.secret_key = "supersecretkey"  # session key

#SQL connection
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",             # change if needed
        password="Madman_2102!", 
        database="RetailDB",
        port=3306
    )

#Flask-Login Setup
login_manager = LoginManager()
login_manager.init_app(app) #Connects to Flask app
login_manager.login_view = "login"

class User(UserMixin): #defines methods like is_authenticated
    def __init__(self, id, username, role): #stores id, username and role
        self.id = id
        self.username = username
        self.role = role

@app.route("/")
def index():
     # Send users to the login page by default
    return redirect(url_for("login"))

@login_manager.user_loader #Required by Flask-Login
#Given user ID, fetches from MySQL and returns a User object
def load_user(user_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM Users WHERE id=%s", (user_id,))
    user = cursor.fetchone()
    conn.close()
    if user:
        return User(user["id"], user["username"], user["role"])
    return None

@app.route("/login", methods=["GET", "POST"])
#GET - show login form, POST - handle form submission
def login():
    #reads submitted form data
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        
        #Queries MySQL to check if user exists with provided credentials
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True) #allows accessing columns by name (user["username"])
        cursor.execute("SELECT * FROM Users WHERE username=%s AND password=%s", (username, password))
        user = cursor.fetchone()
        conn.close()

        if user:
            user_obj = User(user["id"], user["username"], user["role"])
            login_user(user_obj)
            return redirect(url_for("products"))
        else:
            return "Invalid credentials", 401

    return render_template("login.html") 

#Logs out the current user
@app.route("/logout")
@login_required #ensures only logged in users can access this route
def logout():
    logout_user()
    return redirect(url_for("login"))

#Product Routes

#Displays all products
@app.route("/products")
@login_required
def products():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM Products")
    products = cursor.fetchall()
    conn.close()
    #current_user is passed to the template to show the logged-in user info
    return render_template("products.html", products=products, user=current_user)

@app.route("/add", methods=["GET", "POST"])
@login_required
def add():
    #Only employees can add products (role check)
    if current_user.role != "employee":
        return "Unauthorised", 403
    #Inserts a new product into the database and redirects back to /products
    if request.method == "POST":
        name = request.form["name"]
        price = request.form["price"]
        stock = request.form["stock"]

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO Products (name, price, stock) VALUES (%s, %s, %s)", (name, price, stock))
        conn.commit()
        conn.close()
        flash("Product added successfully!", "Success")
        return redirect(url_for("products")) # ✅ after POST, go back to products list
    #GET - show the add form
    return render_template("add.html")   # ✅ always return something

@app.route("/edit/<int:id>", methods=["GET", "POST"])
@login_required
def edit(id):
    #Only employees can edit, and id is passed in the URL
    if current_user.role != "employee":
        return "Unauthorized", 403
    
    #Fetches the product to pre-fill the edit form
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM Products WHERE id=%s", (id,))
    product = cursor.fetchone()

    #Updates product info in the database when form is submitted
    if request.method == "POST":
        name = request.form["name"]
        price = request.form["price"]
        stock = request.form["stock"]

        cursor.execute("UPDATE Products SET name=%s, price=%s, stock=%s WHERE id=%s",
                       (name, price, stock, id))
        conn.commit()
        conn.close()
        return redirect(url_for("products"))
    
    #If GET request - show edit form with current product data
    conn.close()
    return render_template("edit.html", product=product)

#Uses POST to avoid deletion via URL
@app.route("/delete/<int:id>", methods=["POST"])
@login_required
def delete(id):
    #Deletes a product (employees only)
    if current_user.role != "employee":
        return "Unauthorized", 403

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM Products WHERE id=%s", (id,))
    conn.commit()
    conn.close()
    return redirect(url_for("products"))

@app.route("/orders", methods=["GET", "POST"])
@login_required
def orders():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == "POST":
        product_id = request.form["product_id"]
        quantity = int(request.form["quantity"])

        # Create new order
        cursor.execute("INSERT INTO Orders (user_id) VALUES (%s)", (current_user.id,))
        order_id = cursor.lastrowid

        # Add item to order
        cursor.execute(
            "INSERT INTO OrderItems (order_id, product_id, quantity) VALUES (%s, %s, %s)",
            (order_id, product_id, quantity)
        )

        # Decrease stock
        cursor.execute(
            "UPDATE Products SET stock = stock - %s WHERE id = %s",
            (quantity, product_id)
        )

        conn.commit()
        flash("Order placed successfully!", "success")
        return redirect(url_for("orders"))

    # Fetch products for the dropdown
    cursor.execute("SELECT * FROM Products")
    products = cursor.fetchall()

    # Fetch user orders
    cursor.execute("""
        SELECT o.id, o.order_date, p.name, oi.quantity
        FROM Orders o
        JOIN OrderItems oi ON o.id = oi.order_id
        JOIN Products p ON oi.product_id = p.id
        WHERE o.user_id = %s
        ORDER BY o.order_date DESC
    """, (current_user.id,))
    orders = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("orders.html", orders=orders, products=products)

#Starts the Flask app in debug mode to see errors and reload automatically
if __name__ == "__main__":
    app.run(debug=True)

