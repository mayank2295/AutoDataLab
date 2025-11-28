# 🚀 Quick Start Guide - AutoDataLab

This guide will get you up and running with the production-grade AutoDataLab system in under 10 minutes.

## ✅ Prerequisites Checklist

Before starting, ensure you have:

- [ ] **Docker Desktop** installed and running
- [ ] **Node.js 18+** installed (`node --version`)
- [ ] **Git** installed (optional, for version control)
- [ ] At least **4GB RAM** available for Docker
- [ ] Ports available: 5173, 8000, 5432, 6379, 9000, 9001

## 🎯 Step-by-Step Setup

### Option A: Windows Quick Start

1. **Open PowerShell in the project root** (`Major_project` folder)

2. **Run the setup script:**

   ```powershell
   .\start-dev.bat
   ```

3. **Start the frontend** (in a new terminal):

   ```powershell
   cd project-frontend
   npm install
   npm run dev
   ```

4. **Open your browser** to http://localhost:5173

### Option B: Manual Setup

1. **Start Docker services:**

   ```powershell
   docker-compose build
   docker-compose up -d
   ```

2. **Wait for services to start** (about 30 seconds)

3. **Verify services are running:**

   ```powershell
   docker-compose ps
   ```

   You should see:
   - postgres (healthy)
   - redis (healthy)
   - minio (healthy)
   - backend (healthy)
   - worker (healthy)

4. **Start the frontend:**

   ```powershell
   cd project-frontend
   npm install
   npm run dev
   ```

5. **Open http://localhost:5173**

## 🧪 Test Your Setup

### 1. Check Backend API

Open http://localhost:8000/docs in your browser. You should see the FastAPI Swagger documentation.

### 2. Upload a Test File

1. Go to http://localhost:5173
2. Click "Upload" in the navigation
3. Drag and drop a CSV file (or click to browse)
4. Click "Upload"
5. You'll be redirected to the job status page
6. Watch the progress bar complete
7. Click "View analysis" to see the results

### 3. Test Sample CSV

Create a test file `test.csv`:

```csv
name,age,city,salary
John,25,NYC,50000
Jane,30,LA,60000
Bob,35,SF,70000
Alice,28,NYC,55000
Charlie,32,LA,65000
```

Upload this file and verify:

- ✅ File uploads successfully
- ✅ Job status shows progress
- ✅ Report is generated
- ✅ Cleaned CSV is downloadable
- ✅ Analysis page shows summary

## 📊 Service Overview

| Service       | URL                        | Credentials           | Purpose                       |
| ------------- | -------------------------- | --------------------- | ----------------------------- |
| Frontend      | http://localhost:5173      | -                     | React UI                      |
| Backend API   | http://localhost:8000      | -                     | FastAPI REST API              |
| API Docs      | http://localhost:8000/docs | -                     | Interactive API documentation |
| MinIO Console | http://localhost:9001      | minioadmin/minioadmin | S3-compatible storage         |
| PostgreSQL    | localhost:5432             | postgres/postgres     | Database                      |
| Redis         | localhost:6379             | -                     | Cache & queue                 |

## 🔍 Viewing Logs

### All services:

```powershell
docker-compose logs -f
```

### Specific service:

```powershell
docker-compose logs -f backend
docker-compose logs -f worker
```

### Frontend logs:

Look in the terminal where you ran `npm run dev`

## 🛑 Stopping Services

### Stop all services:

```powershell
docker-compose down
```

### Stop and remove volumes (database data):

```powershell
docker-compose down -v
```

### Stop frontend:

Press `Ctrl+C` in the terminal running `npm run dev`

## 🐛 Troubleshooting

### Issue: "Port already in use"

**Solution:** Check which service is using the port and stop it:

```powershell
# Check port 8000
netstat -ano | findstr :8000

# Kill process (replace PID)
taskkill /PID <PID> /F
```

Or change the port in `docker-compose.yml`:

```yaml
backend:
  ports:
    - "8001:8000" # Change 8000 to 8001
```

### Issue: "Docker is not running"

**Solution:**

1. Open Docker Desktop
2. Wait for it to fully start
3. Run the setup again

### Issue: "Cannot connect to backend"

**Solution:**

1. Check backend is running: http://localhost:8000
2. Check CORS settings in `backend/app/core/config.py`
3. Verify `.env` files exist
4. Restart backend: `docker-compose restart backend`

### Issue: "Frontend build errors"

**Solution:**

```powershell
cd project-frontend
rm -rf node_modules
npm install
npm run dev
```

### Issue: "Worker not processing jobs"

**Solution:**

```powershell
# Check worker logs
docker-compose logs -f worker

# Restart worker
docker-compose restart worker
```

### Issue: "MinIO connection failed"

**Solution:**

```powershell
# Check MinIO is running
docker-compose ps minio

# Check MinIO logs
docker-compose logs minio

# Access MinIO console
# Open http://localhost:9001
# Login: minioadmin/minioadmin
# Verify bucket exists
```

## 📈 Next Steps

### Immediate (Today)

1. ✅ Complete setup and test upload
2. ✅ Explore the API docs
3. ✅ Try different CSV files
4. ✅ Check MinIO console and see uploaded artifacts

### This Week

1. Customize the data processing pipeline in `backend/app/worker/tasks.py`
2. Add more ML models (currently just profiling)
3. Enhance the frontend UI
4. Add more validation and error handling

### Production Ready

1. Follow [PRODUCTION_GUIDE.md](PRODUCTION_GUIDE.md)
2. Set up AWS infrastructure
3. Implement authentication
4. Deploy to production

## 💡 Development Tips

### Backend Development

- Code changes auto-reload (volume mounted)
- Add print statements for debugging
- Use `docker-compose logs -f backend` to see prints
- Test APIs at http://localhost:8000/docs

### Frontend Development

- Use React DevTools browser extension
- Check browser console for errors
- MSW is configured for mock data (can switch between real/mock)
- Use React Query DevTools (included)

### Adding New Features

1. Backend: Add endpoint in `backend/app/api/`
2. Frontend: Add page in `project-frontend/src/features/`
3. Test locally before committing

## 🎓 Learning Resources

- **FastAPI Tutorial**: https://fastapi.tiangolo.com/tutorial/
- **Celery Basics**: https://docs.celeryproject.org/en/stable/getting-started/first-steps-with-celery.html
- **React Query**: https://tanstack.com/query/latest/docs/react/overview
- **Material-UI**: https://mui.com/material-ui/getting-started/

## 🤝 Getting Help

1. Check logs first: `docker-compose logs -f`
2. Verify all services are healthy: `docker-compose ps`
3. Check the troubleshooting section above
4. Review [PRODUCTION_GUIDE.md](PRODUCTION_GUIDE.md) for architecture details

## ✅ Success Checklist

- [ ] All Docker containers running
- [ ] Backend API accessible at http://localhost:8000
- [ ] Frontend accessible at http://localhost:5173
- [ ] Can upload CSV file
- [ ] Job processes to completion
- [ ] Can view analysis page
- [ ] Can download cleaned CSV
- [ ] Can view HTML report

**If all items are checked, you're ready to start developing! 🎉**

---

**Last Updated**: November 2025
**Version**: 1.0.0
