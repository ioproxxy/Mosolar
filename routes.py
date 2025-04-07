from datetime import datetime
from flask import render_template, redirect, url_for, request, flash, session, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from app import app, db
from models import User, Product, Category, Cart, CartItem, Order, OrderItem, PaymentMethod, Review
import payment as payment_processor
import random
import string

def register_routes(app):
    @app.route('/')
    def index():
        featured_products = Product.query.filter_by(featured=True).limit(3).all()
        categories = Category.query.all()
        return render_template('index.html', featured_products=featured_products, categories=categories)
    
    @app.route('/products')
    def products():
        category_slug = request.args.get('category')
        search_query = request.args.get('search')
        
        products_query = Product.query
        
        if category_slug:
            category = Category.query.filter_by(slug=category_slug).first_or_404()
            products_query = products_query.filter_by(category_id=category.id)
            
        if search_query:
            products_query = products_query.filter(Product.name.ilike(f'%{search_query}%'))
            
        # Apply sorting
        sort = request.args.get('sort', 'default')
        if sort == 'price_low':
            products_query = products_query.order_by(Product.price.asc())
        elif sort == 'price_high':
            products_query = products_query.order_by(Product.price.desc())
        elif sort == 'newest':
            products_query = products_query.order_by(Product.created_at.desc())
        elif sort == 'rating':
            # This is simplified - in a real app you'd need a more complex query to sort by average rating
            pass
            
        # Apply pagination
        page = request.args.get('page', 1, type=int)
        per_page = 9
        products = products_query.paginate(page=page, per_page=per_page, error_out=False)
        
        categories = Category.query.all()
        return render_template('products.html', products=products, categories=categories, current_category=category_slug, search_query=search_query, sort=sort)
    
    @app.route('/product/<slug>')
    def product_detail(slug):
        product = Product.query.filter_by(slug=slug).first_or_404()
        related_products = Product.query.filter_by(category_id=product.category_id).filter(Product.id != product.id).limit(4).all()
        reviews = Review.query.filter_by(product_id=product.id).order_by(Review.created_at.desc()).all()
        
        # Check if user has purchased the product
        has_purchased = False
        can_review = False
        
        if current_user.is_authenticated:
            # Check if user has an order containing this product
            orders = Order.query.filter_by(user_id=current_user.id).all()
            for order in orders:
                order_items = OrderItem.query.filter_by(order_id=order.id, product_id=product.id).first()
                if order_items:
                    has_purchased = True
                    break
            
            # Check if user has already reviewed the product
            user_review = Review.query.filter_by(user_id=current_user.id, product_id=product.id).first()
            can_review = has_purchased and not user_review
            
        return render_template('product_detail.html', product=product, related_products=related_products, reviews=reviews, can_review=can_review)
    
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
                
                # Redirect user to the previous page if available
                next_page = request.args.get('next')
                if not next_page or not next_page.startswith('/'):
                    next_page = url_for('index')
                
                flash('Login successful. Welcome back!', 'success')
                return redirect(next_page)
            else:
                flash('Invalid email or password. Please try again.', 'danger')
        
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
            
            # Validate form data
            error = None
            
            if User.query.filter_by(username=username).first():
                error = 'Username is already taken.'
            elif User.query.filter_by(email=email).first():
                error = 'Email is already registered.'
            elif password != confirm_password:
                error = 'Passwords do not match.'
            elif len(password) < 6:
                error = 'Password must be at least 6 characters long.'
            
            if error:
                flash(error, 'danger')
            else:
                # Create new user
                new_user = User(
                    username=username,
                    email=email
                )
                new_user.set_password(password)
                
                db.session.add(new_user)
                db.session.commit()
                
                flash('Registration successful! You can now log in.', 'success')
                return redirect(url_for('login'))
        
        return render_template('register.html')
    
    @app.route('/logout')
    @login_required
    def logout():
        logout_user()
        flash('You have been logged out.', 'success')
        return redirect(url_for('index'))
    
    @app.route('/profile', methods=['GET', 'POST'])
    @login_required
    def profile():
        if request.method == 'POST':
            # Handle profile update
            first_name = request.form.get('first_name')
            last_name = request.form.get('last_name')
            phone_number = request.form.get('phone_number')
            address = request.form.get('address')
            city = request.form.get('city')
            country = request.form.get('country')
            postal_code = request.form.get('postal_code')
            
            current_user.first_name = first_name
            current_user.last_name = last_name
            current_user.phone_number = phone_number
            current_user.address = address
            current_user.city = city
            current_user.country = country
            current_user.postal_code = postal_code
            current_user.updated_at = datetime.utcnow()
            
            db.session.commit()
            
            flash('Profile updated successfully!', 'success')
            return redirect(url_for('profile'))
        
        # Get user's orders
        orders = Order.query.filter_by(user_id=current_user.id).order_by(Order.created_at.desc()).all()
        
        return render_template('profile.html', user=current_user, orders=orders)
    
    @app.route('/cart')
    def cart():
        cart_items = []
        total = 0
        
        if current_user.is_authenticated:
            user_cart = Cart.query.filter_by(user_id=current_user.id).first()
            
            if not user_cart:
                # Create a new cart for the user if one doesn't exist
                user_cart = Cart(user_id=current_user.id)
                db.session.add(user_cart)
                db.session.commit()
            
            cart_items = CartItem.query.filter_by(cart_id=user_cart.id).all()
            total = user_cart.total()
        else:
            # For non-authenticated users, use session cart
            if 'cart' not in session:
                session['cart'] = []
            
            # Get cart items from session
            session_cart = session['cart']
            
            for item in session_cart:
                product = Product.query.get(item['product_id'])
                if product:
                    subtotal = product.price * item['quantity']
                    cart_items.append({
                        'id': f"session_{item['product_id']}",
                        'product': product,
                        'quantity': item['quantity'],
                        'subtotal': subtotal
                    })
                    total += subtotal
        
        return render_template('cart.html', cart_items=cart_items, total=total)
    
    @app.route('/cart/add', methods=['POST'])
    def add_to_cart():
        product_id = request.form.get('product_id', type=int)
        quantity = request.form.get('quantity', 1, type=int)
        
        product = Product.query.get_or_404(product_id)
        
        if current_user.is_authenticated:
            user_cart = Cart.query.filter_by(user_id=current_user.id).first()
            
            if not user_cart:
                # Create a new cart for the user if one doesn't exist
                user_cart = Cart(user_id=current_user.id)
                db.session.add(user_cart)
                db.session.commit()
            
            # Check if the product is already in the cart
            cart_item = CartItem.query.filter_by(cart_id=user_cart.id, product_id=product_id).first()
            
            if cart_item:
                # Update quantity if product already in cart
                cart_item.quantity += quantity
            else:
                # Add new cart item
                cart_item = CartItem(cart_id=user_cart.id, product_id=product_id, quantity=quantity)
                db.session.add(cart_item)
            
            db.session.commit()
        else:
            # For non-authenticated users, store cart in session
            if 'cart' not in session:
                session['cart'] = []
            
            found = False
            for item in session['cart']:
                if item['product_id'] == product_id:
                    item['quantity'] += quantity
                    found = True
                    break
            
            if not found:
                session['cart'].append({'product_id': product_id, 'quantity': quantity})
            
            session.modified = True
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return jsonify({
                'success': True,
                'message': f'{product.name} added to cart',
                'cart_count': len(session['cart']) if not current_user.is_authenticated else len(user_cart.items)
            })
        else:
            flash(f'{product.name} added to cart', 'success')
            return redirect(request.referrer or url_for('products'))
    
    @app.route('/cart/update', methods=['POST'])
    def update_cart():
        updates = request.get_json()
        
        if not updates:
            return jsonify({'success': False, 'message': 'No data provided'}), 400
        
        if current_user.is_authenticated:
            user_cart = Cart.query.filter_by(user_id=current_user.id).first()
            
            if not user_cart:
                return jsonify({'success': False, 'message': 'Cart not found'}), 404
            
            for update in updates:
                item_id = update.get('id')
                quantity = update.get('quantity', 1)
                
                cart_item = CartItem.query.get(item_id)
                
                if cart_item and cart_item.cart_id == user_cart.id:
                    cart_item.quantity = quantity
            
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': 'Cart updated',
                'total': str(user_cart.total()),
                'cart_count': len(user_cart.items)
            })
        else:
            # Update session cart
            if 'cart' not in session:
                return jsonify({'success': False, 'message': 'Cart not found'}), 404
            
            for update in updates:
                item_id = update.get('id')
                quantity = update.get('quantity', 1)
                
                if item_id.startswith('session_'):
                    product_id = int(item_id.split('_')[1])
                    
                    for item in session['cart']:
                        if item['product_id'] == product_id:
                            item['quantity'] = quantity
                            break
            
            session.modified = True
            
            # Recalculate total
            total = 0
            for item in session['cart']:
                product = Product.query.get(item['product_id'])
                if product:
                    total += product.price * item['quantity']
            
            return jsonify({
                'success': True,
                'message': 'Cart updated',
                'total': str(total),
                'cart_count': len(session['cart'])
            })
    
    @app.route('/cart/remove/<item_id>', methods=['POST'])
    def remove_from_cart(item_id):
        if current_user.is_authenticated:
            user_cart = Cart.query.filter_by(user_id=current_user.id).first()
            
            if not user_cart:
                flash('Cart not found', 'danger')
                return redirect(url_for('cart'))
            
            cart_item = CartItem.query.get(item_id)
            
            if cart_item and cart_item.cart_id == user_cart.id:
                db.session.delete(cart_item)
                db.session.commit()
                
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return jsonify({
                        'success': True,
                        'message': 'Item removed from cart',
                        'total': str(user_cart.total()),
                        'cart_count': len(user_cart.items)
                    })
                else:
                    flash('Item removed from cart', 'success')
            else:
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return jsonify({'success': False, 'message': 'Item not found'}), 404
                else:
                    flash('Item not found', 'danger')
        else:
            # Handle session cart
            if 'cart' not in session:
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return jsonify({'success': False, 'message': 'Cart not found'}), 404
                else:
                    flash('Cart not found', 'danger')
                    return redirect(url_for('cart'))
            
            if item_id.startswith('session_'):
                product_id = int(item_id.split('_')[1])
                session['cart'] = [item for item in session['cart'] if item['product_id'] != product_id]
                session.modified = True
                
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    # Recalculate total
                    total = 0
                    for item in session['cart']:
                        product = Product.query.get(item['product_id'])
                        if product:
                            total += product.price * item['quantity']
                    
                    return jsonify({
                        'success': True,
                        'message': 'Item removed from cart',
                        'total': str(total),
                        'cart_count': len(session['cart'])
                    })
                else:
                    flash('Item removed from cart', 'success')
            else:
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return jsonify({'success': False, 'message': 'Item not found'}), 404
                else:
                    flash('Item not found', 'danger')
        
        return redirect(url_for('cart'))
    
    @app.route('/checkout', methods=['GET', 'POST'])
    def checkout():
        if not current_user.is_authenticated:
            flash('Please log in to proceed with checkout', 'warning')
            return redirect(url_for('login', next=url_for('checkout')))
        
        user_cart = Cart.query.filter_by(user_id=current_user.id).first()
        
        if not user_cart or not user_cart.items:
            flash('Your cart is empty', 'warning')
            return redirect(url_for('products'))
        
        if request.method == 'POST':
            # Create a new order
            payment_method_id = request.form.get('payment_method', type=int)
            payment_method = PaymentMethod.query.get_or_404(payment_method_id)
            
            # Create order with shipping details from form
            order = Order(
                user_id=current_user.id,
                payment_method_id=payment_method_id,
                status='pending',
                total_amount=user_cart.total(),
                shipping_address=request.form.get('address'),
                shipping_city=request.form.get('city'),
                shipping_country=request.form.get('country'),
                shipping_postal_code=request.form.get('postal_code'),
                contact_phone=request.form.get('phone'),
                contact_email=request.form.get('email')
            )
            
            db.session.add(order)
            db.session.flush()  # To get the order ID
            
            # Create order items from cart items
            for cart_item in user_cart.items:
                order_item = OrderItem(
                    order_id=order.id,
                    product_id=cart_item.product_id,
                    quantity=cart_item.quantity,
                    price=cart_item.product.price
                )
                db.session.add(order_item)
            
            # Commit the changes
            db.session.commit()
            
            # Clear the user's cart
            CartItem.query.filter_by(cart_id=user_cart.id).delete()
            db.session.commit()
            
            # Redirect to payment page
            return redirect(url_for('payment', order_id=order.id, payment_type=payment_method.code))
        
        payment_methods = PaymentMethod.query.filter_by(is_active=True).all()
        
        return render_template('checkout.html', cart=user_cart, payment_methods=payment_methods, user=current_user)
    
    @app.route('/payment/<int:order_id>/<payment_type>', methods=['GET', 'POST'])
    def payment(order_id, payment_type):
        if not current_user.is_authenticated:
            flash('Please log in to access this page', 'warning')
            return redirect(url_for('login'))
        
        order = Order.query.filter_by(id=order_id, user_id=current_user.id).first_or_404()
        
        if order.status != 'pending':
            flash('This order has already been processed', 'warning')
            return redirect(url_for('order_confirmation', order_id=order.id))
        
        if request.method == 'POST':
            # Process payment based on payment type
            payment_data = {}
            
            if payment_type == 'mpesa':
                phone_number = request.form.get('phone_number')
                result = payment_processor.process_mpesa_payment(order, phone_number)
                payment_data = result
            
            elif payment_type == 'airtel':
                phone_number = request.form.get('phone_number')
                result = payment_processor.process_airtel_payment(order, phone_number)
                payment_data = result
            
            elif payment_type == 'card':
                card_number = request.form.get('card_number').replace(' ', '')
                card_expiry = request.form.get('card_expiry')
                card_cvv = request.form.get('card_cvv')
                card_holder = request.form.get('card_holder')
                
                # Validate card details
                card_valid, error_message = payment_processor.validate_card_details(
                    card_number, card_expiry, card_cvv, card_holder
                )
                
                if not card_valid:
                    flash(f'Invalid card details: {error_message}', 'danger')
                    return redirect(url_for('payment', order_id=order.id, payment_type=payment_type))
                
                # Process card payment
                result = payment_processor.process_card_payment(order, {
                    'card_number': card_number,
                    'card_expiry': card_expiry,
                    'card_cvv': card_cvv,
                    'card_holder': card_holder
                })
                payment_data = result
            
            else:
                flash('Invalid payment method', 'danger')
                return redirect(url_for('checkout'))
            
            if payment_data.get('success'):
                # Update order status and set payment reference
                order.status = 'paid'
                order.payment_reference = payment_data.get('transaction_id')
                db.session.commit()
                
                # Redirect to success page
                return redirect(url_for('payment_success', order_id=order.id))
            else:
                # Handle payment failure
                flash(f"Payment failed: {payment_data.get('message', 'Unknown error')}", 'danger')
                return redirect(url_for('payment', order_id=order.id, payment_type=payment_type))
        
        return render_template(f'payment_{payment_type}.html', order=order)
    
    @app.route('/payment/success')
    def payment_success():
        order_id = request.args.get('order_id', type=int)
        
        if not order_id:
            return redirect(url_for('index'))
        
        if current_user.is_authenticated:
            order = Order.query.filter_by(id=order_id, user_id=current_user.id).first()
            
            if order:
                return render_template('payment_success.html', order=order)
        
        return redirect(url_for('index'))
    
    @app.route('/order/<int:order_id>')
    @login_required
    def order_confirmation(order_id):
        order = Order.query.filter_by(id=order_id, user_id=current_user.id).first_or_404()
        return render_template('order_confirmation.html', order=order)
    
    @app.route('/review/<int:product_id>', methods=['POST'])
    @login_required
    def add_review(product_id):
        product = Product.query.get_or_404(product_id)
        
        # Check if user has already reviewed this product
        existing_review = Review.query.filter_by(user_id=current_user.id, product_id=product_id).first()
        
        if existing_review:
            flash('You have already reviewed this product', 'warning')
            return redirect(url_for('product_detail', slug=product.slug))
        
        # Check if user has purchased the product
        has_purchased = False
        orders = Order.query.filter_by(user_id=current_user.id).all()
        
        for order in orders:
            order_items = OrderItem.query.filter_by(order_id=order.id, product_id=product_id).first()
            if order_items:
                has_purchased = True
                break
        
        if not has_purchased:
            flash('You can only review products you have purchased', 'warning')
            return redirect(url_for('product_detail', slug=product.slug))
        
        # Process the review
        rating = request.form.get('rating', type=int)
        comment = request.form.get('comment')
        
        if not rating or rating < 1 or rating > 5:
            flash('Please provide a valid rating between 1 and 5', 'danger')
            return redirect(url_for('product_detail', slug=product.slug))
        
        new_review = Review(
            product_id=product_id,
            user_id=current_user.id,
            rating=rating,
            comment=comment
        )
        
        db.session.add(new_review)
        db.session.commit()
        
        flash('Thank you for your review!', 'success')
        return redirect(url_for('product_detail', slug=product.slug))
    
    @app.route('/contact', methods=['GET', 'POST'])
    def contact():
        if request.method == 'POST':
            name = request.form.get('name')
            email = request.form.get('email')
            subject = request.form.get('subject')
            message = request.form.get('message')
            
            # Here you would typically send an email or store the contact request
            # For this example, we'll just show a success message
            
            flash('Thank you for your message! We will get back to you soon.', 'success')
            return redirect(url_for('contact'))
        
        return render_template('contact.html')
    
    @app.route('/about')
    def about():
        return render_template('about.html')
    
    @app.errorhandler(404)
    def page_not_found(e):
        return render_template('errors/404.html'), 404
    
    @app.errorhandler(500)
    def server_error(e):
        return render_template('errors/500.html'), 500
    
    # Database initialization helper functions
    def initialize_payment_methods():
        """Initialize payment methods if they don't exist."""
        if PaymentMethod.query.count() == 0:
            payment_methods = [
                {'name': 'M-Pesa', 'code': 'mpesa', 'is_active': True},
                {'name': 'Airtel Money', 'code': 'airtel', 'is_active': True},
                {'name': 'Credit/Debit Card', 'code': 'card', 'is_active': True}
            ]
            
            for pm in payment_methods:
                payment_method = PaymentMethod(name=pm['name'], code=pm['code'], is_active=pm['is_active'])
                db.session.add(payment_method)
            
            db.session.commit()
            app.logger.info('Payment methods initialized')
    
    @app.route('/seed_db')
    def seed_db():
        """Seed the database with sample data."""
        # Only run in development mode
        if not app.debug:
            return "This route is only available in debug mode", 403
        
        # Clear existing data
        db.session.query(CartItem).delete()
        db.session.query(Cart).delete()
        db.session.query(OrderItem).delete()
        db.session.query(Order).delete()
        db.session.query(Review).delete()
        db.session.query(Product).delete()
        db.session.query(Category).delete()
        db.session.query(PaymentMethod).delete()
        
        # Initialize payment methods
        initialize_payment_methods()
        
        # Create categories
        categories = [
            {
                'name': 'Solar Panels',
                'description': 'High-efficiency solar panels for residential and commercial use',
                'slug': 'solar-panels'
            },
            {
                'name': 'Solar Batteries',
                'description': 'Energy storage solutions for continuous power supply',
                'slug': 'solar-batteries'
            },
            {
                'name': 'Solar Inverters',
                'description': 'Convert DC electricity from solar panels to AC for your home or business',
                'slug': 'solar-inverters'
            },
            {
                'name': 'Solar Lighting',
                'description': 'Eco-friendly lighting solutions powered by solar energy',
                'slug': 'solar-lighting'
            },
            {
                'name': 'Solar Water Heaters',
                'description': 'Efficient water heating systems using solar energy',
                'slug': 'solar-water-heaters'
            }
        ]
        
        for cat in categories:
            category = Category(
                name=cat['name'],
                description=cat['description'],
                slug=cat['slug']
            )
            db.session.add(category)
        
        db.session.commit()
        
        # Get category IDs
        categories = {cat.name: cat.id for cat in Category.query.all()}
        
        # Create products
        products = [
            {
                'name': 'MoSolar 400W Mono Solar Panel',
                'description': 'High-efficiency monocrystalline solar panel ideal for residential installations. Features anti-reflective coating and tempered glass for durability.',
                'price': 25000,
                'stock': 50,
                'image_url': 'https://images.unsplash.com/photo-1509391366360-2e959784a276?ixlib=rb-1.2.1&auto=format&fit=crop&w=1000&q=80',
                'slug': 'mosolar-400w-mono-solar-panel',
                'featured': True,
                'category_id': categories['Solar Panels']
            },
            {
                'name': 'MoSolar 10kWh Lithium Battery',
                'description': 'Advanced lithium-ion battery storage system with built-in management system. Perfect for storing excess solar energy for use during night or power outages.',
                'price': 85000,
                'stock': 25,
                'image_url': 'https://images.unsplash.com/photo-1593941707882-a5bba19a5939?ixlib=rb-1.2.1&auto=format&fit=crop&w=1000&q=80',
                'slug': 'mosolar-10kwh-lithium-battery',
                'featured': True,
                'category_id': categories['Solar Batteries']
            },
            {
                'name': 'MoSolar 5kW Hybrid Inverter',
                'description': 'Versatile hybrid inverter that works with both on-grid and off-grid systems. Features MPPT technology for maximum energy harvest.',
                'price': 45000,
                'stock': 30,
                'image_url': 'https://images.unsplash.com/photo-1581092446327-9b52bd1570c2?ixlib=rb-1.2.1&auto=format&fit=crop&w=1000&q=80',
                'slug': 'mosolar-5kw-hybrid-inverter',
                'featured': True,
                'category_id': categories['Solar Inverters']
            },
            {
                'name': 'MoSolar Garden Light Set (4 Pack)',
                'description': 'Decorative solar garden lights with integrated solar panels. Automatically turns on at dusk and provides up to 10 hours of illumination.',
                'price': 3500,
                'stock': 100,
                'image_url': 'https://images.unsplash.com/photo-1585336261022-680e295ce3fe?ixlib=rb-1.2.1&auto=format&fit=crop&w=1000&q=80',
                'slug': 'mosolar-garden-light-set-4-pack',
                'featured': False,
                'category_id': categories['Solar Lighting']
            },
            {
                'name': 'MoSolar 200L Water Heater',
                'description': 'Efficient solar water heating system with 200-liter capacity. Includes vacuum tubes for maximum heat retention even on cloudy days.',
                'price': 65000,
                'stock': 15,
                'image_url': 'https://images.unsplash.com/photo-1613665813446-82a78c468a1d?ixlib=rb-1.2.1&auto=format&fit=crop&w=1000&q=80',
                'slug': 'mosolar-200l-water-heater',
                'featured': False,
                'category_id': categories['Solar Water Heaters']
            }
        ]
        
        for prod in products:
            product = Product(**prod)
            db.session.add(product)
        
        db.session.commit()
        
        flash('Database seeded successfully!', 'success')
        return redirect(url_for('index'))
    
    # Initialize payment methods on startup
    with app.app_context():
        initialize_payment_methods()
    @app.route('/inventory')
    @login_required
    def inventory():
        """
        Display inventory management page (admin only)
        """
        # Check if user is admin
        if current_user.username != 'admin':
            flash('Access denied. Admin privileges required.', 'danger')
            return redirect(url_for('index'))
            
        # Get all products with pagination
        page = request.args.get('page', 1, type=int)
        per_page = 10
        products = Product.query.paginate(page=page, per_page=per_page, error_out=False)
        
        # Get all categories for filtering
        categories = Category.query.all()
        
        return render_template('inventory.html', products=products.items, categories=categories)
        
    @app.route('/inventory/product', methods=['POST'])
    @login_required
    def add_product():
        """
        Add a new product or update an existing one
        """
        # Check if user is admin
        if current_user.username != 'admin':
            return jsonify({'success': False, 'message': 'Access denied. Admin privileges required.'}), 403
            
        # Get form data
        product_id = request.form.get('product_id')
        name = request.form.get('name')
        category_id = request.form.get('category_id')
        price = request.form.get('price')
        stock = request.form.get('stock')
        description = request.form.get('description')
        image_url = request.form.get('image_url')
        slug = request.form.get('slug')
        featured = 'featured' in request.form
        
        # Validate data
        if not name or not category_id or not price or not slug:
            return jsonify({'success': False, 'message': 'Required fields are missing'}), 400
            
        # Check if category exists
        category = Category.query.get(category_id)
        if not category:
            return jsonify({'success': False, 'message': 'Invalid category'}), 400
            
        # Check if slug is unique (unless updating)
        existing_product = Product.query.filter_by(slug=slug).first()
        if existing_product and (not product_id or int(product_id) != existing_product.id):
            return jsonify({'success': False, 'message': 'Slug already exists. Please choose a different one.'}), 400
            
        if product_id:  # Update existing product
            product = Product.query.get(product_id)
            if not product:
                return jsonify({'success': False, 'message': 'Product not found'}), 404
                
            product.name = name
            product.category_id = category_id
            product.price = price
            product.description = description
            product.image_url = image_url
            product.slug = slug
            product.featured = featured
            product.updated_at = datetime.utcnow()
            
            # Only update stock if it's different
            if int(stock) != product.stock:
                product.stock = stock
                
            db.session.commit()
            message = 'Product updated successfully'
        else:  # Add new product
            product = Product(
                name=name,
                category_id=category_id,
                price=price,
                stock=stock,
                description=description,
                image_url=image_url,
                slug=slug,
                featured=featured
            )
            
            db.session.add(product)
            db.session.commit()
            message = 'Product added successfully'
            
        return jsonify({'success': True, 'message': message, 'product_id': product.id})
    
    @app.route('/inventory/product/<int:product_id>', methods=['DELETE'])
    @login_required
    def delete_product(product_id):
        """
        Delete a product
        """
        # Check if user is admin
        if current_user.username != 'admin':
            return jsonify({'success': False, 'message': 'Access denied. Admin privileges required.'}), 403
            
        product = Product.query.get_or_404(product_id)
        
        # Check if product is in any orders
        order_items = OrderItem.query.filter_by(product_id=product_id).first()
        if order_items:
            # Don't allow deletion if product is in orders
            return jsonify({'success': False, 'message': 'Cannot delete product that has been ordered. Consider marking it as out of stock instead.'}), 400
            
        # Remove from any carts
        cart_items = CartItem.query.filter_by(product_id=product_id).all()
        for item in cart_items:
            db.session.delete(item)
            
        # Delete reviews
        reviews = Review.query.filter_by(product_id=product_id).all()
        for review in reviews:
            db.session.delete(review)
            
        db.session.delete(product)
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Product deleted successfully'})
        
    @app.route('/inventory/stock', methods=['POST'])
    @login_required
    def update_stock():
        """
        Update product stock
        """
        # Check if user is admin
        if current_user.username != 'admin':
            return jsonify({'success': False, 'message': 'Access denied. Admin privileges required.'}), 403
            
        # Get form data
        product_id = request.form.get('product_id')
        action = request.form.get('action')
        quantity = request.form.get('quantity', type=int)
        note = request.form.get('note', '')
        
        # Validate data
        if not product_id or not action or quantity is None:
            return jsonify({'success': False, 'message': 'Required fields are missing'}), 400
            
        product = Product.query.get_or_404(product_id)
        
        # Update stock based on action
        if action == 'add':
            product.stock += quantity
        elif action == 'remove':
            product.stock = max(0, product.stock - quantity)
        elif action == 'set':
            product.stock = max(0, quantity)
        else:
            return jsonify({'success': False, 'message': 'Invalid action'}), 400
            
        product.updated_at = datetime.utcnow()
        db.session.commit()
        
        return jsonify({
            'success': True, 
            'message': 'Stock updated successfully',
            'new_stock': product.stock
        })

    @app.route('/api/cart/count')
    def cart_count():
        """Return the number of items in the cart"""
        count = 0
        
        if current_user.is_authenticated:
            # Get cart for authenticated user
            cart = Cart.query.filter_by(user_id=current_user.id).first()
            if cart:
                count = sum(item.quantity for item in cart.items)
        else:
            # Get cart from session for non-authenticated user
            cart_data = session.get('cart', {})
            count = sum(item.get('quantity', 0) for item in cart_data.values())
        
        return jsonify({'count': count})
