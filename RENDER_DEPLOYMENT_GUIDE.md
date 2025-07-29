# Mo Solar Technologies - Complete Render.com Deployment Guide

## 🚀 Ready-to-Deploy Setup

Your application is fully prepared for Render deployment with all necessary files configured:

✅ **render.yaml** - Service configuration  
✅ **requirements.txt** - Python dependencies  
✅ **Procfile** - Process definitions  
✅ **runtime.txt** - Python version (3.11.0)  
✅ **build.sh** - Build and initialization script  
✅ **.env.example** - Environment variables template  

## Step-by-Step Deployment Process

### Phase 1: Pre-Deployment Setup

#### 1. Push Code to GitHub (if not already done)
```bash
git add .
git commit -m "Prepare for Render deployment"
git push origin main
```

#### 2. Sign up for Render Account
- Visit [render.com](https://render.com)
- Create free account or sign in with GitHub

### Phase 2: Database Setup

#### 1. Create PostgreSQL Database
1. **Render Dashboard** → **New** → **PostgreSQL**
2. **Configuration:**
   - Name: `mo-solar-db`
   - Database Name: `mo_solar_technologies`
   - User: `mo_solar_user`
   - Region: `US East (Virginia)` (or closest to your users)
   - PostgreSQL Version: `15` (latest)
3. **Plan Selection:**
   - **Free Tier**: $0/month (1GB storage, limited connections)
   - **Starter**: $7/month (10GB storage, backups)
4. Click **Create Database**
5. **⚠️ IMPORTANT**: Copy the **Internal Database URL** - you'll need this

### Phase 3: Web Service Deployment

#### 1. Create Web Service
1. **Render Dashboard** → **New** → **Web Service**
2. **Connect Repository:**
   - Choose **GitHub** and authorize
   - Select your repository
   - Branch: `main`

#### 2. Configure Web Service
**Basic Settings:**
- **Name**: `mo-solar-technologies`
- **Region**: Same as database
- **Branch**: `main`
- **Root Directory**: Leave blank

**Build & Deploy:**
- **Runtime**: `Python 3`
- **Build Command**: `./build.sh`
- **Start Command**: `gunicorn --bind 0.0.0.0:$PORT --workers 4 main:app`

**Plan Selection:**
- **Free Tier**: $0/month (750 hrs/month, sleeps after 15 min)
- **Starter**: $7/month (always on, custom domains)

#### 3. Environment Variables Setup

**Required Variables:**
```env
DATABASE_URL=postgresql://mo_solar_user:password@hostname:5432/mo_solar_technologies
SESSION_SECRET=your-32-character-random-secret-key
FLASK_ENV=production
```

**Payment Integration (Optional for testing):**
```env
# Flutterwave (Credit Cards)
FLUTTERWAVE_PUBLIC_KEY=FLWPUBK_TEST-your_test_key_here
FLUTTERWAVE_SECRET_KEY=FLWSECK_TEST-your_test_secret_here

# M-Pesa (Kenya Mobile Money)
MPESA_BUSINESS_SHORTCODE=174379
MPESA_CONSUMER_KEY=your_consumer_key
MPESA_CONSUMER_SECRET=your_consumer_secret
MPESA_PASSKEY=your_passkey
MPESA_CALLBACK_URL=https://mo-solar-technologies.onrender.com/mpesa/callback
```

**How to Add Environment Variables:**
1. In your web service settings
2. Go to **Environment** tab
3. Click **Add Environment Variable**
4. Add each variable name and value
5. Save changes

### Phase 4: Deploy & Monitor

#### 1. Initial Deployment
1. Click **Create Web Service**
2. Render automatically starts building
3. **Monitor build logs** for any issues
4. Build typically takes 3-5 minutes

#### 2. Post-Deployment Verification
Once deployed, your app will be available at:
`https://mo-solar-technologies.onrender.com`

**Test these features:**
- ✅ Homepage loads with featured products
- ✅ User registration and login
- ✅ Product browsing and search
- ✅ Add to cart functionality
- ✅ Checkout process (with demo payments)

### Phase 5: Production Configuration

#### 1. Custom Domain (Optional)
1. **Web Service** → **Settings** → **Custom Domains**
2. Add domain: `mo-solar.co.ke`
3. Configure DNS records as instructed
4. SSL certificate automatically provided

#### 2. Database Initialization
The build script automatically creates tables, but you may need to add initial data:

**Connect to PostgreSQL:**
```bash
# Use the connection string from Render dashboard
psql "postgresql://username:password@hostname:5432/database"
```

**Add initial data (if needed):**
- Categories for solar products
- Payment methods (M-Pesa, Credit Card)
- Admin user account
- Featured products

#### 3. Production Monitoring
- **Logs**: Available in Render dashboard
- **Metrics**: CPU, memory, response times
- **Alerts**: Set up for downtime or errors

## Cost Breakdown

### Free Tier (Development/Testing)
- **Web Service**: $0/month (limited hours)
- **PostgreSQL**: $0/month (1GB storage)
- **Total**: $0/month

### Production Ready
- **Web Service**: $7/month (Starter plan)
- **PostgreSQL**: $7/month (Starter plan)
- **Total**: $14/month

### High Traffic
- **Web Service**: $25/month (Standard plan)
- **PostgreSQL**: $15/month (Standard plan)
- **Total**: $40/month

## Troubleshooting Guide

### Common Build Issues

**Python Version Error:**
```
Error: Python 3.11.0 not found
```
**Solution**: Update `runtime.txt` to `python-3.11`

**Dependency Installation Failed:**
```
Error: Could not install requirements
```
**Solution**: Check `requirements.txt` for incompatible packages

**Database Connection Error:**
```
Error: could not connect to server
```
**Solution**: Verify `DATABASE_URL` environment variable

### Performance Optimization

**Slow Response Times:**
1. Upgrade to paid plan (removes sleep)
2. Add database connection pooling
3. Enable caching for static assets

**Database Performance:**
1. Add database indexes for frequently queried fields
2. Optimize SQLAlchemy queries
3. Consider database connection pooling

### Security Checklist

✅ **Environment Variables**: All secrets in environment variables  
✅ **HTTPS**: Automatic SSL certificate  
✅ **Database**: PostgreSQL with connection encryption  
✅ **Session Management**: Secure Flask sessions  
✅ **Password Hashing**: Werkzeug secure hashing  

## Support Resources

- **Render Documentation**: [render.com/docs](https://render.com/docs)
- **Support**: Through Render dashboard or email
- **Community**: Render Discord server
- **Status Page**: [status.render.com](https://status.render.com)

## Next Steps After Deployment

1. **Test Payment Integration**: Use sandbox/test credentials
2. **Add Content**: Upload product images and descriptions
3. **Configure Analytics**: Add Google Analytics if needed
4. **Setup Monitoring**: Use tools like UptimeRobot
5. **Performance Testing**: Test with realistic load
6. **Backup Strategy**: Configure database backups

---

**Your Mo Solar Technologies e-commerce platform is ready to power Kenya's solar energy adoption! 🌞**