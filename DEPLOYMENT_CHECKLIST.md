# Deployment Checklist

Use this checklist to verify your deployment is complete and correct.

## Pre-Deployment Checklist

### Configuration Files
- [ ] `backend/Dockerfile` - Multi-stage production Dockerfile
- [ ] `backend/entrypoint.sh` - Startup script with migrations
- [ ] `backend/.dockerignore` - Build optimization
- [ ] `docker-compose.yml` - Development and testing
- [ ] `docker-compose.prod.yml` - Production deployment
- [ ] `.env.production.example` - Production environment template
- [ ] `backend/k8s-deployment.yaml` - Kubernetes configuration

### Documentation
- [ ] `DEPLOYMENT.md` - Comprehensive deployment guide
- [ ] `QUICKSTART.md` - Quick start guide
- [ ] `DEPLOYMENT_SUMMARY.md` - Implementation summary
- [ ] `Makefile` - Command shortcuts
- [ ] `README.md` - Updated with deployment info

### Environment Variables
- [ ] Copy `.env.production.example` to `.env.production`
- [ ] Set `OPENAI_API_KEY` with valid API key
- [ ] Set `CORS_ORIGINS` with your frontend domain(s)
- [ ] Set `DATABASE_PASSWORD` with secure password
- [ ] Set `VITE_API_URL` with your backend URL

## Local Testing Checklist

### Development Environment
- [ ] Run `docker-compose up`
- [ ] Verify PostgreSQL starts (port 5432)
- [ ] Verify backend starts (port 8000)
- [ ] Verify frontend starts (port 5173)
- [ ] Check health endpoint: `curl http://localhost:8000/health`
- [ ] Access API docs: http://localhost:8000/docs
- [ ] Test frontend: http://localhost:5173

### Database Migrations
- [ ] Migrations run automatically on startup
- [ ] Check migration status: `docker-compose exec backend alembic current`
- [ ] Verify tables created: `docker-compose exec postgres psql -U postgres -d complexity_explainer -c "\dt"`

### API Testing
- [ ] Test POST /api/analyze with valid code
- [ ] Test POST /api/analyze with invalid input (empty code)
- [ ] Test GET /health endpoint
- [ ] Verify rate limiting (100 req/min)
- [ ] Check logs for errors: `docker-compose logs backend`

### Frontend Testing
- [ ] Submit code for analysis
- [ ] Verify results display correctly
- [ ] Test with different languages
- [ ] Test with large code snippets (>10k chars)
- [ ] Verify error handling

## Production Deployment Checklist

### Pre-Production
- [ ] Review security settings
- [ ] Verify all secrets are set
- [ ] Test with production environment locally
- [ ] Run full test suite: `make test`
- [ ] Review resource limits
- [ ] Plan rollback strategy

### Docker Compose Production
- [ ] Build images: `make prod-build`
- [ ] Start services: `make prod`
- [ ] Verify all containers running: `docker-compose -f docker-compose.prod.yml ps`
- [ ] Check health: `curl http://your-domain:8000/health`
- [ ] Monitor logs: `make prod-logs`
- [ ] Test API endpoints
- [ ] Test frontend functionality
- [ ] Verify database persistence

### Kubernetes Production
- [ ] Build and push Docker image to registry
- [ ] Update image name in `k8s-deployment.yaml`
- [ ] Create secrets: `kubectl create secret generic backend-secrets ...`
- [ ] Update ConfigMap values if needed
- [ ] Deploy: `kubectl apply -f backend/k8s-deployment.yaml`
- [ ] Verify pods running: `kubectl get pods -l app=complexity-explainer`
- [ ] Check pod logs: `kubectl logs -l app=complexity-explainer`
- [ ] Test service: `kubectl port-forward svc/complexity-explainer-backend-service 8000:80`
- [ ] Verify health: `curl http://localhost:8000/health`
- [ ] Monitor HPA: `kubectl get hpa`

## Post-Deployment Checklist

### Monitoring
- [ ] Set up log aggregation
- [ ] Configure alerting for errors
- [ ] Monitor resource usage (CPU, memory)
- [ ] Track API response times
- [ ] Monitor database connections
- [ ] Set up uptime monitoring

### Security
- [ ] Verify HTTPS is enabled (via reverse proxy)
- [ ] Check CORS settings are restrictive
- [ ] Verify rate limiting is working
- [ ] Review security headers
- [ ] Audit exposed ports
- [ ] Verify secrets are not in logs

### Performance
- [ ] Load test the API
- [ ] Verify auto-scaling works (Kubernetes)
- [ ] Check database query performance
- [ ] Monitor LLM response times
- [ ] Verify caching if implemented
- [ ] Test concurrent requests

### Backup and Recovery
- [ ] Set up automated database backups
- [ ] Test backup restoration
- [ ] Document rollback procedure
- [ ] Test rollback process
- [ ] Set up disaster recovery plan

### Documentation
- [ ] Update deployment documentation with actual values
- [ ] Document any custom configurations
- [ ] Create runbook for common issues
- [ ] Document monitoring and alerting setup
- [ ] Share access credentials securely

## Health Check Verification

### Docker
```bash
# Check container health
docker-compose ps

# Test health endpoint
curl http://localhost:8000/health

# Expected response
{
  "status": "healthy",
  "database": "connected",
  "timestamp": "2024-01-15T10:30:00.000Z"
}
```

### Kubernetes
```bash
# Check pod health
kubectl get pods -l app=complexity-explainer

# All pods should show READY 1/1 and STATUS Running

# Test health endpoint
kubectl port-forward svc/complexity-explainer-backend-service 8000:80
curl http://localhost:8000/health
```

## Troubleshooting Checklist

### Backend Won't Start
- [ ] Check environment variables: `docker-compose config`
- [ ] Verify database is ready: `docker-compose logs postgres`
- [ ] Check backend logs: `docker-compose logs backend`
- [ ] Verify OpenAI API key is valid
- [ ] Check database connection string

### Database Connection Issues
- [ ] Verify PostgreSQL is running
- [ ] Check DATABASE_URL format
- [ ] Test connection: `docker-compose exec backend python -c "from app.database import get_engine; import asyncio; asyncio.run(get_engine().connect())"`
- [ ] Check network connectivity
- [ ] Verify credentials

### Frontend Can't Connect
- [ ] Verify backend is running
- [ ] Check CORS_ORIGINS includes frontend URL
- [ ] Verify VITE_API_URL is correct
- [ ] Test backend directly: `curl http://localhost:8000/health`
- [ ] Check browser console for errors

### Health Check Failing
- [ ] Check application logs
- [ ] Verify database connection
- [ ] Test endpoint manually
- [ ] Check resource limits
- [ ] Verify all dependencies are running

### Performance Issues
- [ ] Check resource usage: `docker stats`
- [ ] Monitor database connections
- [ ] Check LLM response times in logs
- [ ] Verify worker count is appropriate
- [ ] Check for memory leaks
- [ ] Review slow query logs

## Rollback Checklist

### Docker Compose
- [ ] Stop current deployment: `docker-compose down`
- [ ] Checkout previous version: `git checkout <commit>`
- [ ] Restore database backup if needed
- [ ] Start previous version: `docker-compose up -d`
- [ ] Verify health
- [ ] Test functionality

### Kubernetes
- [ ] Check rollout history: `kubectl rollout history deployment/complexity-explainer-backend`
- [ ] Rollback: `kubectl rollout undo deployment/complexity-explainer-backend`
- [ ] Monitor rollback: `kubectl rollout status deployment/complexity-explainer-backend`
- [ ] Verify pods are healthy
- [ ] Test functionality
- [ ] Restore database if needed

## Sign-Off

### Development Team
- [ ] Code reviewed and approved
- [ ] Tests passing
- [ ] Documentation complete
- [ ] Security review completed

### Operations Team
- [ ] Infrastructure provisioned
- [ ] Monitoring configured
- [ ] Backups configured
- [ ] Runbook created

### Stakeholders
- [ ] Deployment plan approved
- [ ] Maintenance window scheduled
- [ ] Communication plan executed
- [ ] Success criteria defined

## Success Criteria

- [ ] All services running and healthy
- [ ] Health checks passing
- [ ] API responding within SLA (<2s)
- [ ] Frontend loading correctly
- [ ] Database queries performing well
- [ ] No errors in logs
- [ ] Monitoring and alerting active
- [ ] Backups configured and tested
- [ ] Documentation up to date
- [ ] Team trained on operations

## Notes

Use this space to document any deployment-specific notes, issues encountered, or deviations from the standard process:

---

**Deployment Date:** _______________

**Deployed By:** _______________

**Version/Commit:** _______________

**Environment:** _______________

**Issues Encountered:** 

---

**Sign-off:**

Developer: _______________ Date: _______________

Operations: _______________ Date: _______________

Manager: _______________ Date: _______________
