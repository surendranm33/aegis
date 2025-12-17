#!/bin/bash
# AEGIS Deployment Script
# AI Engineering Governance & Intelligence System

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Logo
echo -e "${BLUE}"
echo "    ╔═══════════════════════════════════════════════╗"
echo "    ║                                               ║"
echo "    ║   🛡️  AEGIS - Engineering Intelligence        ║"
echo "    ║       AI Engineering Governance &             ║"
echo "    ║       Intelligence System                     ║"
echo "    ║                                               ║"
echo "    ╚═══════════════════════════════════════════════╝"
echo -e "${NC}"

# Functions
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
        log_error "Docker is not installed. Please install Docker first."
        exit 1
    fi
    
    if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
        log_error "Docker Compose is not installed. Please install Docker Compose first."
        exit 1
    fi
    
    log_info "Prerequisites check passed ✓"
}

# Generate secrets
generate_secrets() {
    log_info "Generating secure secrets..."
    
    if [ ! -f .env ]; then
        SECRET_KEY=$(openssl rand -hex 32)
        DB_PASSWORD=$(openssl rand -hex 16)
        GRAFANA_PASSWORD=$(openssl rand -hex 12)
        
        cat > .env << EOF
# AEGIS Configuration
# Generated on $(date)

# Security
SECRET_KEY=${SECRET_KEY}
DB_PASSWORD=${DB_PASSWORD}
GRAFANA_PASSWORD=${GRAFANA_PASSWORD}

# Optional: GitHub Integration
# GITHUB_TOKEN=ghp_xxxxxxxxxxxx
# GITHUB_ORG=your-org

# Optional: Jira Integration
# JIRA_URL=https://your-company.atlassian.net
# JIRA_EMAIL=your-email@company.com
# JIRA_API_TOKEN=your-jira-token
EOF
        
        log_info "Created .env file with secure secrets"
    else
        log_warn ".env file already exists, skipping secret generation"
    fi
}

# Create data directories
create_directories() {
    log_info "Creating data directories..."
    mkdir -p data
    mkdir -p config/grafana/provisioning/dashboards
    mkdir -p config/grafana/provisioning/datasources
    log_info "Directories created ✓"
}

# Start services
start_services() {
    log_info "Starting AEGIS services..."
    
    if docker compose version &> /dev/null; then
        docker compose up -d
    else
        docker-compose up -d
    fi
    
    log_info "Services started ✓"
}

# Wait for services to be healthy
wait_for_health() {
    log_info "Waiting for services to be healthy..."
    
    local max_attempts=30
    local attempt=1
    
    while [ $attempt -le $max_attempts ]; do
        if curl -s http://localhost:8000/health > /dev/null 2>&1; then
            log_info "API is healthy ✓"
            break
        fi
        
        echo -n "."
        sleep 2
        attempt=$((attempt + 1))
    done
    
    if [ $attempt -gt $max_attempts ]; then
        log_warn "Services may still be starting. Check logs with: docker-compose logs -f"
    fi
}

# Display access information
display_info() {
    echo ""
    echo -e "${GREEN}════════════════════════════════════════════════════════${NC}"
    echo -e "${GREEN}   AEGIS is now running!${NC}"
    echo -e "${GREEN}════════════════════════════════════════════════════════${NC}"
    echo ""
    echo -e "   ${BLUE}Dashboard:${NC}     http://localhost:3000"
    echo -e "   ${BLUE}API Docs:${NC}      http://localhost:8000/docs"
    echo -e "   ${BLUE}Grafana:${NC}       http://localhost:3001"
    echo -e "   ${BLUE}Prometheus:${NC}    http://localhost:9090"
    echo ""
    echo -e "   ${YELLOW}Default Grafana credentials:${NC}"
    echo -e "   Username: admin"
    echo -e "   Password: (check .env file)"
    echo ""
    echo -e "${GREEN}════════════════════════════════════════════════════════${NC}"
    echo ""
    echo -e "   ${BLUE}Useful commands:${NC}"
    echo -e "   • View logs:        docker-compose logs -f"
    echo -e "   • Stop services:    docker-compose down"
    echo -e "   • Restart:          docker-compose restart"
    echo -e "   • Update:           git pull && docker-compose up -d --build"
    echo ""
}

# Main execution
main() {
    case "${1:-deploy}" in
        deploy)
            check_prerequisites
            generate_secrets
            create_directories
            start_services
            wait_for_health
            display_info
            ;;
        stop)
            log_info "Stopping AEGIS services..."
            docker-compose down
            log_info "Services stopped ✓"
            ;;
        restart)
            log_info "Restarting AEGIS services..."
            docker-compose restart
            log_info "Services restarted ✓"
            ;;
        logs)
            docker-compose logs -f
            ;;
        status)
            docker-compose ps
            ;;
        update)
            log_info "Updating AEGIS..."
            git pull
            docker-compose up -d --build
            log_info "Update complete ✓"
            ;;
        *)
            echo "Usage: $0 {deploy|stop|restart|logs|status|update}"
            exit 1
            ;;
    esac
}

main "$@"
