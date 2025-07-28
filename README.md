# Mo Solar Technologies E-commerce Platform

A comprehensive Flask-based e-commerce platform specializing in solar energy solutions for the Kenyan market. Features dual payment processing (M-Pesa and Stripe), role-based user management, transportation cost calculation, and complete order management.

## 🌟 Features

### 💳 Payment Processing
- **M-Pesa Integration** - Mobile money payments for Kenyan customers
- **Stripe Credit Cards** - Visa, Mastercard, American Express support
- **Dual Payment Options** - Customers can choose their preferred method
- **Demo Mode** - Fallback for testing without real API credentials

### 👥 Role-Based Access Control
- **Admin** - Full system management and analytics
- **Support** - Customer service and order assistance  
- **Customer** - Shopping, orders, and account management
- **Installer** - Installation tracking and progress updates
- **Driver** - Delivery management with GPS tracking

### 🛒 E-commerce Features
- **Product Catalog** - Solar panels, inverters, batteries, accessories
- **Shopping Cart** - Persistent cart with quantity management
- **Order Management** - Complete order lifecycle tracking
- **Inventory Control** - Stock management with alerts
- **Review System** - Customer product reviews and ratings

### 🚚 Delivery & Installation
- **Transportation Calculator** - Real-time delivery cost calculation
- **Multiple Vehicle Types** - Motorcycle, van, lorry options
- **GPS Integration** - Driver dashboard with map routing
- **Installation Tracking** - Progress updates and completion status
- **Comment System** - Communication between drivers, installers, and support

### 📊 Business Management
- **Dashboard Analytics** - Revenue, orders, inventory insights
- **Invoice Generation** - Professional PDF invoices
- **Customer Support** - Live chat and ticket system
- **Environmental Impact** - CO₂ savings calculator for Kenya

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- PostgreSQL database
- Stripe account (optional for testing)
- M-Pesa API credentials (optional for testing)

### Local Development

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/mo-solar-technologies.git
   cd mo-solar-technologies
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your database and API credentials
   ```

4. **Initialize database**
   ```bash
   python -c "from app import app, db; import models; app.app_context().push(); db.create_all()"
   ```

5. **Run the application**
   ```bash
   python main.py
   ```

6. **Access the application**
   - Open http://localhost:5000
   - Default admin login: admin / Admin123!

## 🌐 Production Deployment

### Deploy to Render (Recommended)

This project includes complete Render deployment configuration:

1. **Quick Deploy Button**
   [![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy)

2. **Manual Deployment**
   - Read the complete [Render Deployment Guide](RENDER_DEPLOYMENT.md)
   - Estimated cost: $14/month for production

### Alternative Hosting Options
- **Heroku** - Easy deployment with PostgreSQL
- **Railway** - Modern alternative with great free tier
- **DigitalOcean** - App Platform with managed databases
- **Vercel** - Serverless deployment option

## 👤 User Accounts

The system includes pre-configured user accounts for testing:

| Role | Username | Password | Description |
|------|----------|----------|-------------|
| Admin | admin | Admin123! | Full system access |
| Support | support | Support123! | Customer service tools |
| Customer | customer | Customer123! | Shopping and orders |
| Installer | installer | Installer123! | Installation management |
| Driver | driver | Driver123! | Delivery tracking |

## 🛠️ Technical Architecture

### Backend
- **Framework**: Flask with SQLAlchemy ORM
- **Database**: PostgreSQL with connection pooling
- **Authentication**: Flask-Login with role-based access
- **Payment Processing**: Stripe API and M-Pesa Daraja API
- **PDF Generation**: ReportLab for invoices

### Frontend
- **Templates**: Jinja2 with responsive design
- **Styling**: Tailwind CSS framework
- **JavaScript**: Vanilla JS with modern features
- **Maps**: Leaflet.js for delivery tracking

### Infrastructure
- **Web Server**: Gunicorn WSGI server
- **Static Files**: Local asset serving
- **Environment**: Docker-ready configuration
- **Monitoring**: Built-in health checks

## 📱 Mobile Optimization

- **Responsive Design** - Works on all device sizes
- **Mobile Navigation** - Touch-friendly interface
- **M-Pesa Integration** - Native mobile payment experience
- **Progressive Enhancement** - Works without JavaScript

## 🔐 Security Features

- **Password Hashing** - Werkzeug secure password storage
- **Session Management** - Secure cookie configuration
- **Environment Variables** - Sensitive data protection
- **Role Validation** - Access control on all endpoints
- **CSRF Protection** - Form security with Flask-WTF

## 🌍 Kenyan Market Features

- **M-Pesa Payments** - Primary payment method in Kenya
- **Kenyan Phone Numbers** - +254 format validation
- **Local Currency** - KSh (Kenyan Shillings)
- **Delivery Zones** - Nairobi and surrounding areas
- **Environmental Impact** - CO₂ calculations for Kenya's grid

## 📊 Analytics & Reporting

- **Sales Dashboard** - Revenue and order analytics
- **Inventory Reports** - Stock levels and movement
- **Customer Insights** - Order history and preferences
- **Environmental Impact** - CO₂ savings tracking
- **Payment Analytics** - M-Pesa vs card payment trends

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

- **Documentation**: Check the [deployment guide](RENDER_DEPLOYMENT.md)
- **Issues**: Create an issue on GitHub
- **Contact**: info@mo-solar.co.ke

## 🙏 Acknowledgments

- **Safaricom** for M-Pesa API access
- **Stripe** for secure payment processing
- **Tailwind CSS** for beautiful styling
- **Flask Community** for excellent documentation

---

**Mo Solar Technologies** - Powering Kenya with Clean Energy Solutions ☀️