# Mo Solar Technologies - Render Deployment Guide

## Quick Deploy to Render

### Prerequisites
1. **GitHub Repository**: Push your code to GitHub
2. **Render Account**: Sign up at [render.com](https://render.com)
3. **Environment Variables**: Prepare your API keys

### Deployment Steps

#### 1. Create PostgreSQL Database
1. Go to Render Dashboard → "New" → "PostgreSQL"
2. Name: `mo-solar-db`
3. Database Name: `mo_solar_technologies`
4. User: `mo_solar_user`
5. Region: Choose closest to your users
6. Instance Type: Free tier or paid based on needs
7. Click "Create Database"
8. **Save the connection string** for later

#### 2. Deploy Web Service
1. Go to Render Dashboard → "New" → "Web Service"
2. Connect your GitHub repository
3. Configure settings:
   - **Name**: `mo-solar-technologies`
   - **Environment**: `Python 3`
   - **Build Command**: `./build.sh`
   - **Start Command**: `gunicorn --bind 0.0.0.0:$PORT --workers 4 main:app`
   - **Instance Type**: Free tier or paid

#### 3. Configure Environment Variables
Add these environment variables in Render:

**Required:**
- `DATABASE_URL`: Use the PostgreSQL connection string from step 1
- `SESSION_SECRET`: Generate a random 32-character string
- `FLASK_ENV`: `production`

**Payment Integration (Optional for testing):**
- `STRIPE_SECRET_KEY`: Your Stripe secret key (sk_live_... for production)
- `MPESA_BUSINESS_SHORTCODE`: Your M-Pesa business shortcode
- `MPESA_CONSUMER_KEY`: Your M-Pesa consumer key
- `MPESA_CONSUMER_SECRET`: Your M-Pesa consumer secret
- `MPESA_PASSKEY`: Your M-Pesa passkey
- `MPESA_CALLBACK_URL`: `https://your-app-name.onrender.com/mpesa/callback`

#### 4. Deploy
1. Click "Create Web Service"
2. Render will automatically build and deploy your app
3. Monitor the build logs for any issues
4. Once deployed, your app will be available at: `https://mo-solar-technologies.onrender.com`

### Post-Deployment Setup

#### 1. Database Migration
The build script automatically creates database tables, but you may need to add initial data:

1. Connect to your PostgreSQL database using the connection string
2. Add payment methods, categories, and initial products as needed

#### 2. Domain Configuration (Optional)
- In Render dashboard, go to your web service
- Under "Settings" → "Custom Domains"
- Add your custom domain (e.g., mo-solar.co.ke)

#### 3. SSL Certificate
- Render automatically provides SSL certificates
- Your app will be available via HTTPS

### Production Environment Features

✅ **Automatic SSL/TLS encryption**
✅ **Auto-scaling based on traffic**
✅ **PostgreSQL database with backups**
✅ **Environment variable management**
✅ **Git-based deployments**
✅ **Build and deployment logs**
✅ **Health checks and monitoring**

### Estimated Costs

**Free Tier:**
- Web Service: Free (with limitations: sleeps after 15 min inactivity)
- PostgreSQL: Free (1GB storage, 1 month retention)

**Paid Tiers:**
- Web Service: $7/month (always on, custom domains)
- PostgreSQL: $7/month (10GB storage, 7-day backups)

### Troubleshooting

**Build Failures:**
- Check build logs in Render dashboard
- Ensure all dependencies in requirements.txt are compatible
- Verify Python version in runtime.txt

**Database Connection Issues:**
- Verify DATABASE_URL environment variable
- Check PostgreSQL database status
- Review connection string format

**Payment Integration:**
- Test with demo/sandbox credentials first
- Verify webhook URLs point to your Render domain
- Check environment variables are set correctly

### Support
- Render Documentation: [render.com/docs](https://render.com/docs)
- Contact support through Render dashboard if needed

## Files Created for Deployment

- `render.yaml`: Render service configuration
- `requirements.txt`: Python dependencies
- `Procfile`: Process definition
- `runtime.txt`: Python version specification
- `build.sh`: Build script for initialization
- `RENDER_DEPLOYMENT.md`: This deployment guide