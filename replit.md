# Mo Solar Technologies E-commerce Platform

## Overview
Mo Solar Technologies is a Flask-based e-commerce platform designed for the Kenyan market, specializing in solar energy solutions. It offers a comprehensive online shopping experience for solar panels, accessories, and related products, featuring integrated payment processing for local methods like M-Pesa. The platform aims to provide a robust and user-friendly system for both customers and internal operations, including sophisticated inventory management, order processing, and role-based dashboards, while promoting environmental benefits.

## User Preferences
Preferred communication style: Simple, everyday language.

## System Architecture

### UI/UX Decisions
- **Frontend Framework**: Jinja2 templating with Flask.
- **CSS Framework**: Tailwind CSS for responsive, mobile-first design.
- **JavaScript**: Vanilla JavaScript for interactivity.
- **UI Components**: Modular template structure with reusable components.
- **Design Approach**: Focus on clear, intuitive interfaces tailored for various user roles.
- **Color Scheme**: Earthy tones and blues reflecting solar energy and sustainability.
- **Templates**: Professional invoice and PDF generation system.
- **Interactive Elements**: Live chat, support ticket system, interactive delivery maps (Leaflet.js), and Charts.js for data visualization (e.g., eco-impact).

### Technical Implementations
- **Backend Framework**: Flask (Python).
- **Database ORM**: SQLAlchemy with Flask-SQLAlchemy.
- **Authentication**: Flask-Login for user session management and password hashing (Werkzeug). Supports role-based access control (Admin, Support, Installer, Driver, Customer).
- **Database**: PostgreSQL with connection pooling.
- **File Structure**: Modular, separating models, routes, and utilities.
- **User Management**: Comprehensive user profiles, including specific roles for installers and drivers, with restricted access to shopping functionalities as appropriate.
- **Product Catalog**: Searchable, filterable, and categorized product listings with inventory management.
- **Shopping Cart**: Persistent cart functionality.
- **Order Processing**: Full checkout flow, including shipping address saving, order deletion for pending orders, and order history.
- **Payment Processing**: Modular handler for M-Pesa and card payments (Stripe/Flutterwave).
- **Inventory Management**: Stock tracking, alerts, and bulk operations.
- **Review System**: Customer product reviews and ratings.
- **Dashboards**: Five specialized, interactive dashboards for Admin, Support, Installer, Driver, and Customer roles, featuring grid, list, and chart views.
- **Eco-Impact Visualization**: Interactive dashboard with Kenya-specific CO₂ calculations and environmental metrics.
- **Delivery & Installation Management**: Driver dashboard with map integration and route optimization, installer dashboard for progress tracking and comments.
- **Communication**: Live chat and support ticket system.

### System Design Choices
- **Modularity**: Designed for easy extension and maintenance with clear separation of concerns.
- **Security**: Password hashing, secure session management, and environment-based secret key configuration.
- **Scalability**: PostgreSQL with connection pooling and optimized deployment strategy (e.g., Gunicorn for Render).
- **Localization**: Specific features and payment methods for the Kenyan market (M-Pesa).
- **Error Handling**: Robust error handling across payment systems, authentication, and database operations.
- **Deployment**: Production-ready configuration for Render deployment.

## External Dependencies

### Python Packages
- Flask and extensions (Flask-SQLAlchemy, Flask-Login)
- Werkzeug (for security utilities)
- python-slugify
- python-dotenv
- requests (for external API calls)
- ReportLab (for PDF generation)

### Frontend Dependencies
- Tailwind CSS (CDN)
- Font Awesome icons (CDN)
- Google Fonts (Poppins, Montserrat)
- Leaflet.js (for maps)
- Charts.js (for data visualization)

### Payment Providers
- Safaricom M-Pesa API
- Stripe (for card payments)
- Flutterwave (for card payments)

### Databases
- PostgreSQL
- Replit Database (for integration)

### APIs
- Nominatim API (for geocoding in transportation calculator)
- Google Maps API (for navigation)