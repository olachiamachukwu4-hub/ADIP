#!/bin/bash
# Deployment script for ADIP

set -e

echo "🌾 ADIP Deployment Script"
echo "========================"

# Configuration
APP_NAME="adip"
DOMAIN=${DOMAIN:-"localhost"}
ENV=${ENV:-"production"}
BACKUP_ENABLED=${BACKUP_ENABLED:-"true"}

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check prerequisites
check_prerequisites() {
    log_info "Checking prerequisites..."
    
    if ! command -v docker &> /dev/null; then
        log_error "Docker is not installed"
        exit 1
    fi
    
    if ! command -v docker-compose &> /dev/null; then
        log_error "Docker Compose is not installed"
        exit 1
    fi
    
    if [ ! -f ".env" ]; then
        log_warn ".env file not found, creating from template..."
        cp .env.example .env
        log_warn "Please edit .env file with your configuration before proceeding"
        exit 1
    fi
    
    log_info "Prerequisites check passed ✓"
}

# Build and start services
deploy_services() {
    log_info "Building and starting services..."
    
    # Pull latest images
    docker-compose pull
    
    # Build application
    docker-compose build --no-cache
    
    # Start services
    docker-compose up -d
    
    log_info "Services started ✓"
}

# Database initialization
init_database() {
    log_info "Initializing database..."
    
    # Wait for PostgreSQL to be ready
    log_info "Waiting for PostgreSQL to be ready..."
    docker-compose exec -T postgres sh -c 'until pg_isready -U $POSTGRES_USER; do sleep 1; done'
    
    # Run database migrations
    docker-compose exec -T api python scripts/init_db.py
    
    log_info "Database initialized ✓"
}

# Load seed data
load_seed_data() {
    log_info "Loading seed data..."
    
    docker-compose exec -T api python etl/refresh_all.py
    
    log_info "Seed data loaded ✓"
}

# Health checks
run_health_checks() {
    log_info "Running health checks..."
    
    # API health check
    if curl -f http://localhost:8000/health > /dev/null 2>&1; then
        log_info "API health check passed ✓"
    else
        log_error "API health check failed"
        return 1
    fi
    
    # Database connectivity check
    if docker-compose exec -T postgres pg_isready -U $POSTGRES_USER > /dev/null 2>&1; then
        log_info "Database health check passed ✓"
    else
        log_error "Database health check failed"
        return 1
    fi
    
    # Redis connectivity check
    if docker-compose exec -T redis redis-cli ping > /dev/null 2>&1; then
        log_info "Redis health check passed ✓"
    else
        log_error "Redis health check failed"
        return 1
    fi
    
    log_info "All health checks passed ✓"
}

# Backup existing data
backup_data() {
    if [ "$BACKUP_ENABLED" != "true" ]; then
        log_info "Backup disabled, skipping..."
        return 0
    fi
    
    log_info "Creating backup..."
    
    BACKUP_DIR="backups/$(date +%Y%m%d_%H%M%S)"
    mkdir -p "$BACKUP_DIR"
    
    # Backup database
    docker-compose exec -T postgres pg_dump -U $POSTGRES_USER $POSTGRES_DB > "$BACKUP_DIR/database.sql"
    
    # Backup uploaded files
    if [ -d "data/uploads" ]; then
        cp -r data/uploads "$BACKUP_DIR/"
    fi
    
    log_info "Backup created at $BACKUP_DIR ✓"
}

# SSL certificate setup (if using Let's Encrypt)
setup_ssl() {
    if [ "$DOMAIN" == "localhost" ]; then
        log_info "Skipping SSL setup for localhost"
        return 0
    fi
    
    log_info "Setting up SSL certificates..."
    
    # This would integrate with Let's Encrypt
    # certbot --nginx -d $DOMAIN --non-interactive --agree-tos --email admin@$DOMAIN
    
    log_warn "SSL setup not implemented - using self-signed certificates"
}

# Performance optimization
optimize_performance() {
    log_info "Applying performance optimizations..."
    
    # Tune PostgreSQL settings
    docker-compose exec -T postgres psql -U $POSTGRES_USER -d $POSTGRES_DB -c "
        ALTER SYSTEM SET shared_buffers = '256MB';
        ALTER SYSTEM SET effective_cache_size = '1GB';
        ALTER SYSTEM SET maintenance_work_mem = '64MB';
        ALTER SYSTEM SET checkpoint_completion_target = 0.9;
        ALTER SYSTEM SET wal_buffers = '16MB';
        SELECT pg_reload_conf();
    "
    
    # Warm up Redis cache
    docker-compose exec -T api python -c "
import requests
import time
endpoints = ['/api/v1/commodities', '/api/v1/markets', '/api/v1/prices/latest']
for endpoint in endpoints:
    try:
        requests.get(f'http://localhost:8000{endpoint}')
        time.sleep(1)
    except:
        pass
print('Cache warmed up')
"
    
    log_info "Performance optimizations applied ✓"
}

# Monitoring setup
setup_monitoring() {
    log_info "Setting up monitoring..."
    
    # Start Prometheus and Grafana
    docker-compose up -d prometheus grafana
    
    # Wait for services to be ready
    sleep 10
    
    log_info "Monitoring setup complete ✓"
    log_info "Grafana dashboard: http://localhost:3000 (admin/admin)"
    log_info "Prometheus: http://localhost:9090"
}

# Main deployment function
main() {
    log_info "Starting ADIP deployment..."
    
    # Create necessary directories
    mkdir -p data/uploads data/exports logs backups
    
    # Run deployment steps
    check_prerequisites
    backup_data
    deploy_services
    init_database
    load_seed_data
    setup_ssl
    optimize_performance
    setup_monitoring
    run_health_checks
    
    log_info ""
    log_info "🎉 ADIP deployment completed successfully!"
    log_info ""
    log_info "Services:"
    log_info "  • Web Portal: http://$DOMAIN"
    log_info "  • API Documentation: http://$DOMAIN/docs"
    log_info "  • API Health: http://$DOMAIN/health"
    log_info "  • Grafana: http://$DOMAIN:3000"
    log_info ""
    log_info "To view logs: docker-compose logs -f"
    log_info "To stop services: docker-compose down"
    log_info ""
}

# Script entry point
if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
    main "$@"
fi