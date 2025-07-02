# Mo Solar Technologies - User Account Profiles

## User Roles Overview

Your Mo Solar Technologies platform now has three distinct user roles with different access levels:

### 1. 🔐 ADMIN USER (Super User)
**Access Level:** Full system administration

**Login Credentials:**
- **Username:** `admin`
- **Password:** `Admin123!`
- **Email:** admin@mosolar.co.ke

**Profile Details:**
- **Name:** Moses Kiprotich
- **Phone:** +254722123456
- **Address:** Industrial Area, Off Mombasa Road, Nairobi
- **Role:** Administrator

**Permissions:**
- Full access to inventory management
- Product creation, editing, and deletion
- Order management and tracking
- User account management
- System settings and configuration
- Access to all admin dashboards

---

### 2. 🎧 HELP DESK USER (Customer Support)
**Access Level:** Customer support operations

**Login Credentials:**
- **Username:** `support`
- **Password:** `Support123!`
- **Email:** support@mosolar.co.ke

**Profile Details:**
- **Name:** Grace Wanjiku
- **Phone:** +254733456789
- **Address:** CBD, Kimathi Street, Nairobi
- **Role:** Help Desk

**Permissions:**
- View customer orders and order history
- Process order status updates
- Access customer information for support
- Handle product inquiries
- Live chat support capabilities
- Limited inventory viewing (read-only)

---

### 3. 👤 CUSTOMER USER (General User)
**Access Level:** Standard customer shopping experience

**Login Credentials:**
- **Username:** `customer`
- **Password:** `Customer123!`
- **Email:** john.mwangi@gmail.com

**Profile Details:**
- **Name:** John Mwangi
- **Phone:** +254700987654
- **Address:** Karen Shopping Centre, Nairobi
- **Role:** Customer

**Permissions:**
- Browse product catalog
- Add items to shopping cart
- Complete purchases with payment options
- View personal order history
- Leave product reviews and ratings
- Update personal profile information

---

## Role-Based Features

### Admin Features
- Inventory management dashboard
- Product CRUD operations
- Order management system
- User account oversight
- Payment method configuration
- System analytics and reporting

### Help Desk Features
- Customer order lookup
- Order status management
- Customer communication tools
- Product information access
- Support ticket management
- Knowledge base access

### Customer Features
- Product browsing and search
- Shopping cart functionality
- Secure checkout process
- Payment options (M-Pesa, Airtel Money, Credit Cards)
- Order tracking
- Profile management
- Product reviews

---

## Testing Your User Roles

You can now test different access levels by logging in with these sample accounts. **Note: You can login using either username or email address.**

### Login Options:
1. **Test Admin Functions:** 
   - Login with: `admin` or `admin@mosolar.co.ke`
   - Access inventory management and full admin features
   
2. **Test Support Features:** 
   - Login with: `support` or `support@mosolar.co.ke`
   - Access customer service and order management capabilities
   
3. **Test Customer Experience:** 
   - Login with: `customer` or `john.mwangi@gmail.com`
   - Experience the complete shopping journey

All accounts are active and ready to use immediately. The login system accepts both username and email for convenience.

---

## Security Notes

- All passwords use secure hashing with Werkzeug
- Role-based access control implemented
- Account status tracking with `account_active` flag
- Session management through Flask-Login
- Database integration with PostgreSQL

The user role system is now fully integrated into your Mo Solar Technologies platform!