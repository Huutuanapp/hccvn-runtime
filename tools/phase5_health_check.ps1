# Phase 5 Health Check Results
# Time: $(Get-Date -Format "yyyy-MM-dd HH:mm:ss UTC")

echo "=================================="
echo "CORE SERVICES POD STATUS"
echo "=================================="
kubectl get pods -n hccvn-prod -o wide

echo ""
echo "=================================="
echo "CORE SERVICES STATUS"
echo "=================================="
kubectl get svc -n hccvn-prod

echo ""
echo "=================================="
echo "GRAFANA DASHBOARD STATUS"
echo "=================================="
kubectl get pods -n hccvn-prod -l app=grafana

echo ""
echo "=================================="
echo "DEPLOYMENT READINESS"
echo "=================================="
kubectl get deployments -n hccvn-prod

