import os
import json
import logging
from decimal import Decimal
from datetime import datetime
from flask import render_template, redirect, url_for, request, flash, session, jsonify, abort
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash
from sqlalchemy.exc import SQLAlchemyError

from app import db
from models import User, Product, Category, Order, OrderItem, Cart, CartItem, PaymentMethod, Review
from payment import (
    process_mpesa_payment, 
    process_airtel_payment, 
    process_card_payment,
    validate_card_details
)

logger = logging.getLogger(__name__)

def register_routes(app):
    # Home page
    @app.route('/')
    def index():
        featured_products = Product.query.filter_by(featured=True).limit(6).all()
        categories = Category.query.all()
        return render_template('index.html', 
                               featured_products=featured_products, 
                               categories=categories)

    # Product catalog
    @app.route('/products')
    def products():
        page = request.args.get('page', 1, type=int)
        per_page = 12
        
        category_slug = request.args.get('category')
        search_query = request.args.get('q')
        
        query = Product.query
        
        if category_slug:
            category = Category.query.filter_by(slug=category_slug).first_or_404()
            query = query.filter_by(category_id=category.id)
        
        if search_query:
            search = f"%{search_query}%"
            query = query.filter(Product.name.ilike(search) | Product.description.ilike(search))
        
        products_pagination = query.paginate(page=page, per_page=per_page)
        categories = Category.query.all()
        
        return render_template('products.html', 
                               products=products_pagination.items, 
                               pagination=products_pagination,
                               categories=categories,
                               current_category=category_slug,
                               search_query=search_query)

    # Product detail
    @app.route('/product/<string:slug>')
    def product_detail(slug):
        product = Product.query.filter_by(slug=slug).first_or_404()
        related_products = Product.query.filter_by(category_id=product.category_id).filter(Product.id != product.id).limit(4).all()
        reviews = Review.query.filter_by(product_id=product.id).order_by(Review.created_at.desc()).all()
        
        return render_template('product_detail.html', 
                               product=product, 
                               related_products=related_products,
                               reviews=reviews)

    # User authentication
    @app.route('/login', methods=['GET', 'POST'])
    def login():
        if current_user.is_authenticated:
            return redirect(url_for('index'))
        
        if request.method == 'POST':
            email = request.form.get('email')
            password = request.form.get('password')
            remember = 'remember' in request.form
            
            user = User.query.filter_by(email=email).first()
            
            if user and user.check_password(password):
                login_user(user, remember=remember)
                next_page = request.args.get('next')
                return redirect(next_page or url_for('index'))
            else:
                flash('Invalid email or password', 'danger')
        
        return render_template('login.html')

    @app.route('/register', methods=['GET', 'POST'])
    def register():
        if current_user.is_authenticated:
            return redirect(url_for('index'))
        
        if request.method == 'POST':
            username = request.form.get('username')
            email = request.form.get('email')
            password = request.form.get('password')
            confirm_password = request.form.get('confirm_password')
            
            if password != confirm_password:
                flash('Passwords do not match', 'danger')
                return render_template('register.html')
            
            user_exists = User.query.filter((User.username == username) | (User.email == email)).first()
            if user_exists:
                flash('Username or email already exists', 'danger')
                return render_template('register.html')
            
            new_user = User(
                username=username,
                email=email
            )
            new_user.set_password(password)
            
            try:
                db.session.add(new_user)
                db.session.commit()
                
                # Create cart for new user
                new_cart = Cart(user_id=new_user.id)
                db.session.add(new_cart)
                db.session.commit()
                
                login_user(new_user)
                flash('Registration successful!', 'success')
                return redirect(url_for('index'))
            except SQLAlchemyError as e:
                db.session.rollback()
                logger.error(f"Error registering user: {e}")
                flash('An error occurred during registration', 'danger')
        
        return render_template('register.html')

    @app.route('/logout')
    @login_required
    def logout():
        logout_user()
        return redirect(url_for('index'))

    @app.route('/profile', methods=['GET', 'POST'])
    @login_required
    def profile():
        if request.method == 'POST':
            current_user.first_name = request.form.get('first_name')
            current_user.last_name = request.form.get('last_name')
            current_user.phone_number = request.form.get('phone_number')
            current_user.address = request.form.get('address')
            current_user.city = request.form.get('city')
            current_user.country = request.form.get('country')
            current_user.postal_code = request.form.get('postal_code')
            
            try:
                db.session.commit()
                flash('Profile updated successfully', 'success')
            except SQLAlchemyError as e:
                db.session.rollback()
                logger.error(f"Error updating profile: {e}")
                flash('An error occurred while updating your profile', 'danger')
        
        orders = Order.query.filter_by(user_id=current_user.id).order_by(Order.created_at.desc()).all()
        return render_template('profile.html', user=current_user, orders=orders)

    # Cart functionality
    @app.route('/cart')
    def cart():
        if current_user.is_authenticated:
            user_cart = Cart.query.filter_by(user_id=current_user.id).first()
            if not user_cart:
                user_cart = Cart(user_id=current_user.id)
                db.session.add(user_cart)
                db.session.commit()
            
            cart_items = CartItem.query.filter_by(cart_id=user_cart.id).all()
        else:
            # For non-authenticated users, use session
            cart_data = session.get('cart', {})
            cart_items = []
            
            for product_id, quantity in cart_data.items():
                product = Product.query.get(int(product_id))
                if product:
                    item = CartItem(product_id=product.id, quantity=quantity)
                    item.product = product
                    item.subtotal = product.price * quantity
                    cart_items.append(item)
        
        return render_template('cart.html', cart_items=cart_items)

    @app.route('/cart/add', methods=['POST'])
    def add_to_cart():
        product_id = request.form.get('product_id', type=int)
        quantity = request.form.get('quantity', 1, type=int)
        
        product = Product.query.get_or_404(product_id)
        
        if current_user.is_authenticated:
            user_cart = Cart.query.filter_by(user_id=current_user.id).first()
            if not user_cart:
                user_cart = Cart(user_id=current_user.id)
                db.session.add(user_cart)
                db.session.commit()
            
            cart_item = CartItem.query.filter_by(cart_id=user_cart.id, product_id=product_id).first()
            
            if cart_item:
                cart_item.quantity += quantity
            else:
                cart_item = CartItem(cart_id=user_cart.id, product_id=product_id, quantity=quantity)
                db.session.add(cart_item)
            
            try:
                db.session.commit()
                flash(f"{product.name} added to cart", "success")
            except SQLAlchemyError as e:
                db.session.rollback()
                logger.error(f"Error adding to cart: {e}")
                flash("Failed to add product to cart", "danger")
        else:
            # For non-authenticated users, use session
            cart_data = session.get('cart', {})
            product_id_str = str(product_id)
            
            if product_id_str in cart_data:
                cart_data[product_id_str] += quantity
            else:
                cart_data[product_id_str] = quantity
            
            session['cart'] = cart_data
            flash(f"{product.name} added to cart", "success")
        
        return redirect(request.referrer or url_for('products'))

    @app.route('/cart/update', methods=['POST'])
    def update_cart():
        item_id = request.form.get('item_id', type=int)
        quantity = request.form.get('quantity', 1, type=int)
        
        if current_user.is_authenticated:
            cart_item = CartItem.query.get_or_404(item_id)
            
            # Ensure the cart item belongs to the current user
            user_cart = Cart.query.filter_by(user_id=current_user.id).first()
            if not user_cart or cart_item.cart_id != user_cart.id:
                flash("You don't have permission to update this cart item", "danger")
                return redirect(url_for('cart'))
            
            if quantity > 0:
                cart_item.quantity = quantity
            else:
                db.session.delete(cart_item)
            
            try:
                db.session.commit()
                flash("Cart updated", "success")
            except SQLAlchemyError as e:
                db.session.rollback()
                logger.error(f"Error updating cart: {e}")
                flash("Failed to update cart", "danger")
        else:
            # For non-authenticated users, use session
            cart_data = session.get('cart', {})
            product_id = request.form.get('product_id', type=int)
            product_id_str = str(product_id)
            
            if product_id_str in cart_data:
                if quantity > 0:
                    cart_data[product_id_str] = quantity
                else:
                    del cart_data[product_id_str]
                
                session['cart'] = cart_data
                flash("Cart updated", "success")
        
        return redirect(url_for('cart'))

    @app.route('/cart/remove/<int:item_id>', methods=['POST'])
    def remove_from_cart(item_id):
        if current_user.is_authenticated:
            cart_item = CartItem.query.get_or_404(item_id)
            
            # Ensure the cart item belongs to the current user
            user_cart = Cart.query.filter_by(user_id=current_user.id).first()
            if not user_cart or cart_item.cart_id != user_cart.id:
                flash("You don't have permission to remove this cart item", "danger")
                return redirect(url_for('cart'))
            
            try:
                db.session.delete(cart_item)
                db.session.commit()
                flash("Item removed from cart", "success")
            except SQLAlchemyError as e:
                db.session.rollback()
                logger.error(f"Error removing from cart: {e}")
                flash("Failed to remove item from cart", "danger")
        else:
            # For non-authenticated users, use session
            cart_data = session.get('cart', {})
            product_id = request.form.get('product_id', type=int)
            product_id_str = str(product_id)
            
            if product_id_str in cart_data:
                del cart_data[product_id_str]
                session['cart'] = cart_data
                flash("Item removed from cart", "success")
        
        return redirect(url_for('cart'))

    # Checkout process
    @app.route('/checkout', methods=['GET', 'POST'])
    def checkout():
        # Redirect to login if user is not authenticated
        if not current_user.is_authenticated:
            flash("Please login to proceed with checkout", "warning")
            return redirect(url_for('login', next=url_for('checkout')))
        
        user_cart = Cart.query.filter_by(user_id=current_user.id).first()
        if not user_cart or not user_cart.items:
            flash("Your cart is empty", "warning")
            return redirect(url_for('products'))
        
        payment_methods = PaymentMethod.query.filter_by(is_active=True).all()
        
        if request.method == 'POST':
            payment_method_id = request.form.get('payment_method_id', type=int)
            shipping_address = request.form.get('shipping_address')
            shipping_city = request.form.get('shipping_city')
            shipping_country = request.form.get('shipping_country')
            shipping_postal_code = request.form.get('shipping_postal_code')
            contact_phone = request.form.get('contact_phone')
            contact_email = request.form.get('contact_email')
            
            # Validate form data
            if not all([payment_method_id, shipping_address, shipping_city, 
                        shipping_country, shipping_postal_code, contact_phone, contact_email]):
                flash("Please fill in all required fields", "danger")
                return render_template('checkout.html', 
                                     cart_items=user_cart.items,
                                     cart_total=user_cart.total,
                                     payment_methods=payment_methods)
            
            payment_method = PaymentMethod.query.get_or_404(payment_method_id)
            
            # Create order
            new_order = Order(
                user_id=current_user.id,
                payment_method_id=payment_method_id,
                total_amount=user_cart.total,
                shipping_address=shipping_address,
                shipping_city=shipping_city,
                shipping_country=shipping_country,
                shipping_postal_code=shipping_postal_code,
                contact_phone=contact_phone,
                contact_email=contact_email
            )
            
            # Add order items
            for cart_item in user_cart.items:
                new_order_item = OrderItem(
                    product_id=cart_item.product_id,
                    quantity=cart_item.quantity,
                    price=cart_item.product.price
                )
                new_order.items.append(new_order_item)
            
            try:
                db.session.add(new_order)
                db.session.commit()
                
                # Redirect to appropriate payment method
                if payment_method.code == 'mpesa':
                    return redirect(url_for('payment', order_id=new_order.id, payment_type='mpesa'))
                elif payment_method.code == 'airtel':
                    return redirect(url_for('payment', order_id=new_order.id, payment_type='airtel'))
                elif payment_method.code == 'card':
                    return redirect(url_for('payment', order_id=new_order.id, payment_type='card'))
                else:
                    flash("Unsupported payment method", "danger")
                    return redirect(url_for('checkout'))
                
            except SQLAlchemyError as e:
                db.session.rollback()
                logger.error(f"Error creating order: {e}")
                flash("Failed to create order", "danger")
        
        return render_template('checkout.html', 
                             cart_items=user_cart.items,
                             cart_total=user_cart.total,
                             payment_methods=payment_methods,
                             user=current_user)

    # Payment processing
    @app.route('/payment/<int:order_id>/<payment_type>', methods=['GET', 'POST'])
    @login_required
    def payment(order_id, payment_type):
        order = Order.query.get_or_404(order_id)
        
        # Ensure the order belongs to the current user
        if order.user_id != current_user.id:
            flash("You don't have permission to access this order", "danger")
            return redirect(url_for('index'))
        
        if payment_type == 'mpesa':
            if request.method == 'POST':
                phone_number = request.form.get('phone_number')
                
                # Process M-Pesa payment
                result = process_mpesa_payment(order, phone_number)
                
                if result.get('success'):
                    order.payment_reference = result.get('reference')
                    order.status = 'paid'
                    
                    # Clear cart after successful payment
                    user_cart = Cart.query.filter_by(user_id=current_user.id).first()
                    if user_cart:
                        for item in user_cart.items:
                            db.session.delete(item)
                    
                    db.session.commit()
                    
                    return redirect(url_for('order_confirmation', order_id=order.id))
                else:
                    flash(f"Payment failed: {result.get('message')}", "danger")
            
            return render_template('payment.html', order=order, payment_type=payment_type)
        
        elif payment_type == 'airtel':
            if request.method == 'POST':
                phone_number = request.form.get('phone_number')
                
                # Process Airtel Money payment
                result = process_airtel_payment(order, phone_number)
                
                if result.get('success'):
                    order.payment_reference = result.get('reference')
                    order.status = 'paid'
                    
                    # Clear cart after successful payment
                    user_cart = Cart.query.filter_by(user_id=current_user.id).first()
                    if user_cart:
                        for item in user_cart.items:
                            db.session.delete(item)
                    
                    db.session.commit()
                    
                    return redirect(url_for('order_confirmation', order_id=order.id))
                else:
                    flash(f"Payment failed: {result.get('message')}", "danger")
            
            return render_template('payment.html', order=order, payment_type=payment_type)
        
        elif payment_type == 'card':
            # Process card payment directly
            if request.method == 'POST':
                # Get card details from the form
                card_number = request.form.get('card_number', '')
                expiry = request.form.get('expiry', '')
                cvv = request.form.get('cvv', '')
                card_holder = request.form.get('card_holder', '')
                
                # Basic card validation
                is_valid, error_message = validate_card_details(card_number, expiry, cvv, card_holder)
                
                if not is_valid:
                    flash(f"Invalid card details: {error_message}", "danger")
                    return render_template('payment.html', order=order, payment_type=payment_type, 
                                          validation_error=error_message)
                
                # Process the card payment with the provided details
                card_data = {
                    'card_number': card_number,
                    'expiry': expiry,
                    'cvv': cvv,
                    'card_holder': card_holder
                }
                
                result = process_card_payment(order, card_data)
                
                if result.get('success'):
                    # Update order status to paid
                    order.status = 'paid'
                    order.payment_reference = result.get('reference')
                    
                    try:
                        db.session.commit()
                        flash("Payment successful!", "success")
                        
                        # Clear cart after successful payment
                        user_cart = Cart.query.filter_by(user_id=current_user.id).first()
                        if user_cart:
                            CartItem.query.filter_by(cart_id=user_cart.id).delete()
                            db.session.commit()
                        
                        return redirect(url_for('order_confirmation', order_id=order.id))
                    except SQLAlchemyError as e:
                        db.session.rollback()
                        logger.error(f"Error updating order status: {e}")
                        flash("Payment was processed, but we couldn't update your order status", "warning")
                else:
                    error_message = result.get('message', 'Unknown error occurred')
                    flash(f"Payment failed: {error_message}", "danger")
            
            # Display the payment page
            return render_template('payment.html', order=order, payment_type=payment_type)
        
        else:
            flash("Unsupported payment method", "danger")
            return redirect(url_for('checkout'))

    @app.route('/payment/success')
    def payment_success():
        order_id = request.args.get('order_id')
        payment_reference = request.args.get('reference')
        
        if not order_id:
            flash("Invalid order", "danger")
            return redirect(url_for('index'))
        
        order = Order.query.get_or_404(int(order_id))
        
        # Ensure the order belongs to the current user if authenticated
        if current_user.is_authenticated and order.user_id != current_user.id:
            flash("You don't have permission to access this order", "danger")
            return redirect(url_for('index'))
        
        order.payment_reference = payment_reference
        order.status = 'paid'
        
        # Clear cart after successful payment
        if current_user.is_authenticated:
            user_cart = Cart.query.filter_by(user_id=current_user.id).first()
            if user_cart:
                for item in user_cart.items:
                    db.session.delete(item)
        else:
            session.pop('cart', None)
        
        db.session.commit()
        
        return redirect(url_for('order_confirmation', order_id=order.id))

    # Order confirmation
    @app.route('/order/<int:order_id>/confirmation')
    @login_required
    def order_confirmation(order_id):
        order = Order.query.get_or_404(order_id)
        
        # Ensure the order belongs to the current user
        if order.user_id != current_user.id:
            flash("You don't have permission to access this order", "danger")
            return redirect(url_for('index'))
        
        return render_template('order_confirmation.html', order=order)

    # Product review
    @app.route('/product/<int:product_id>/review', methods=['POST'])
    @login_required
    def add_review(product_id):
        product = Product.query.get_or_404(product_id)
        
        rating = request.form.get('rating', type=int)
        comment = request.form.get('comment')
        
        if not rating or rating < 1 or rating > 5:
            flash("Please provide a valid rating between 1 and 5", "danger")
            return redirect(url_for('product_detail', slug=product.slug))
        
        # Check if user already reviewed this product
        existing_review = Review.query.filter_by(product_id=product_id, user_id=current_user.id).first()
        
        if existing_review:
            existing_review.rating = rating
            existing_review.comment = comment
            existing_review.created_at = datetime.utcnow()
            flash("Your review has been updated", "success")
        else:
            new_review = Review(
                product_id=product_id,
                user_id=current_user.id,
                rating=rating,
                comment=comment
            )
            db.session.add(new_review)
            flash("Your review has been added", "success")
        
        try:
            db.session.commit()
        except SQLAlchemyError as e:
            db.session.rollback()
            logger.error(f"Error adding review: {e}")
            flash("Failed to add review", "danger")
        
        return redirect(url_for('product_detail', slug=product.slug))
    
    # Contact page
    @app.route('/contact', methods=['GET', 'POST'])
    def contact():
        if request.method == 'POST':
            name = request.form.get('name')
            email = request.form.get('email')
            subject = request.form.get('subject')
            message = request.form.get('message')
            
            # Here you would normally send an email or save to a database
            # For now, we'll just flash a success message
            
            flash("Thank you for your message! We'll get back to you soon.", "success")
            return redirect(url_for('contact'))
        
        return render_template('contact.html')
    
    # About page
    @app.route('/about')
    def about():
        return render_template('about.html')
    
    # Error handlers
    @app.errorhandler(404)
    def page_not_found(e):
        return render_template('error.html', error_code=404, error_message="Page not found"), 404
    
    @app.errorhandler(500)
    def server_error(e):
        return render_template('error.html', error_code=500, error_message="Internal server error"), 500

    # Initialize payment methods
    def initialize_payment_methods():
        try:
            # Check if payment methods already exist
            if PaymentMethod.query.count() == 0:
                payment_methods = [
                    PaymentMethod(name='M-Pesa', code='mpesa'),
                    PaymentMethod(name='Airtel Money', code='airtel'),
                    PaymentMethod(name='Credit/Debit Card', code='card')
                ]
                db.session.bulk_save_objects(payment_methods)
                db.session.commit()
                logger.info("Payment methods initialized")
        except SQLAlchemyError as e:
            db.session.rollback()
            logger.error(f"Error initializing payment methods: {e}")
    
    # Call initialize_payment_methods when routes are registered
    with app.app_context():
        initialize_payment_methods()

    # Data seeding (for demo purposes)
    @app.cli.command("seed-db")
    def seed_db():
        """Seed the database with sample data."""
        try:
            # Add categories
            categories = [
                Category(name='Solar Panels', slug='solar-panels', description='High-efficiency solar panels for residential and commercial use'),
                Category(name='Solar Batteries', slug='solar-batteries', description='Energy storage solutions for solar power systems'),
                Category(name='Solar Inverters', slug='solar-inverters', description='Convert DC power from solar panels to AC power for home use'),
                Category(name='Solar Lighting', slug='solar-lighting', description='Solar-powered lighting solutions for indoor and outdoor use'),
                Category(name='Solar Water Heaters', slug='solar-water-heaters', description='Efficient water heating using solar energy'),
                Category(name='Solar Accessories', slug='solar-accessories', description='Mounts, cables, and other accessories for solar systems')
            ]
            
            db.session.bulk_save_objects(categories)
            db.session.commit()
            
            # Add products
            products = [
                # Solar Panels
                Product(
                    name='High-Efficiency 400W Monocrystalline Solar Panel',
                    slug='high-efficiency-400w-monocrystalline-solar-panel',
                    description='Premium 400W monocrystalline solar panel with 20% efficiency rating. Ideal for residential installations.',
                    price=299.99,
                    stock=50,
                    image_url='https://cdn.pixabay.com/photo/2016/03/31/21/40/blue-1296556_1280.png',
                    category_id=1,
                    featured=True
                ),
                Product(
                    name='Flexible 100W Solar Panel',
                    slug='flexible-100w-solar-panel',
                    description='Bendable solar panel, perfect for curved surfaces like RVs, boats, or cabins.',
                    price=149.99,
                    stock=30,
                    image_url='https://cdn.pixabay.com/photo/2016/03/31/21/40/blue-1296556_1280.png',
                    category_id=1
                ),
                Product(
                    name='Ground-Mount Solar Panel Kit (1kW)',
                    slug='ground-mount-solar-panel-kit-1kw',
                    description='Complete 1kW ground-mounted solar system including panels, mounts, and wiring.',
                    price=899.99,
                    stock=15,
                    image_url='https://cdn.pixabay.com/photo/2016/03/31/21/40/blue-1296556_1280.png',
                    category_id=1
                ),
                
                # Solar Batteries
                Product(
                    name='Lithium Solar Battery 5kWh',
                    slug='lithium-solar-battery-5kwh',
                    description='5kWh lithium battery for solar energy storage with 10-year warranty.',
                    price=2499.99,
                    stock=20,
                    image_url='https://cdn.pixabay.com/photo/2012/04/11/17/44/battery-29067_1280.png',
                    category_id=2,
                    featured=True
                ),
                Product(
                    name='Deep Cycle AGM Battery 200Ah',
                    slug='deep-cycle-agm-battery-200ah',
                    description='Maintenance-free AGM battery for solar applications, 200Ah capacity.',
                    price=349.99,
                    stock=25,
                    image_url='https://cdn.pixabay.com/photo/2012/04/11/17/44/battery-29067_1280.png',
                    category_id=2
                ),
                
                # Solar Inverters
                Product(
                    name='3kW Hybrid Solar Inverter',
                    slug='3kw-hybrid-solar-inverter',
                    description='Smart grid-tie inverter with battery backup capabilities, 3kW capacity.',
                    price=1299.99,
                    stock=15,
                    image_url='https://cdn.pixabay.com/photo/2021/12/04/10/58/inverter-6845459_1280.png',
                    category_id=3,
                    featured=True
                ),
                Product(
                    name='1kW Off-Grid Inverter',
                    slug='1kw-off-grid-inverter',
                    description='Pure sine wave inverter for off-grid solar systems, 1kW power output.',
                    price=399.99,
                    stock=20,
                    image_url='https://cdn.pixabay.com/photo/2021/12/04/10/58/inverter-6845459_1280.png',
                    category_id=3
                ),
                
                # Solar Lighting
                Product(
                    name='Solar Security Floodlight with Motion Sensor',
                    slug='solar-security-floodlight-with-motion-sensor',
                    description='Bright LED security light with solar charging and motion detection.',
                    price=79.99,
                    stock=40,
                    image_url='https://cdn.pixabay.com/photo/2017/04/03/15/52/light-bulb-2198575_1280.png',
                    category_id=4
                ),
                Product(
                    name='Solar Garden Path Lights (Set of 6)',
                    slug='solar-garden-path-lights-set-of-6',
                    description='Decorative solar-powered path lights for garden illumination.',
                    price=49.99,
                    stock=35,
                    image_url='https://cdn.pixabay.com/photo/2017/04/03/15/52/light-bulb-2198575_1280.png',
                    category_id=4,
                    featured=True
                ),
                
                # Solar Water Heaters
                Product(
                    name='200L Evacuated Tube Solar Water Heater',
                    slug='200l-evacuated-tube-solar-water-heater',
                    description='Efficient evacuated tube water heating system with 200L tank capacity.',
                    price=799.99,
                    stock=10,
                    image_url='https://cdn.pixabay.com/photo/2018/09/26/18/24/ecology-3704877_1280.jpg',
                    category_id=5
                ),
                Product(
                    name='100L Flat Plate Solar Water Heater',
                    slug='100l-flat-plate-solar-water-heater',
                    description='Flat plate collector water heater, ideal for residential use, 100L capacity.',
                    price=599.99,
                    stock=12,
                    image_url='https://cdn.pixabay.com/photo/2018/09/26/18/24/ecology-3704877_1280.jpg',
                    category_id=5,
                    featured=True
                ),
                
                # Solar Accessories
                Product(
                    name='Solar Panel Mounting Brackets (Set)',
                    slug='solar-panel-mounting-brackets-set',
                    description='Adjustable mounting brackets for roof installation of solar panels.',
                    price=89.99,
                    stock=50,
                    image_url='https://cdn.pixabay.com/photo/2022/02/17/06/55/solar-panel-7018043_1280.png',
                    category_id=6
                ),
                Product(
                    name='Solar Charge Controller 30A MPPT',
                    slug='solar-charge-controller-30a-mppt',
                    description='MPPT charge controller for efficient battery charging from solar panels.',
                    price=129.99,
                    stock=30,
                    image_url='https://cdn.pixabay.com/photo/2022/02/17/06/55/solar-panel-7018043_1280.png',
                    category_id=6
                )
            ]
            
            db.session.bulk_save_objects(products)
            db.session.commit()
            
            # Add payment methods
            payment_methods = [
                PaymentMethod(name='M-Pesa', code='mpesa'),
                PaymentMethod(name='Airtel Money', code='airtel'),
                PaymentMethod(name='Credit/Debit Card', code='card')
            ]
            
            db.session.bulk_save_objects(payment_methods)
            db.session.commit()
            
            print("Database seeded successfully!")
        except Exception as e:
            db.session.rollback()
            print(f"Error seeding database: {e}")
