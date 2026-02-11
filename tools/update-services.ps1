# Update Kubernetes deployments with new images and database config
# Services: auth, user, dataingestion

Write-Host "Updating service deployments..." -ForegroundColor Cyan

# Update auth service
Write-Host "`n1. Updating auth service..." -ForegroundColor Yellow
kubectl patch deployment hccvn-hccvn-auth -n hccvn-prod --type='strategic' -p='{
  "spec": {
    "template": {
      "spec": {
        "containers": [{
          "name": "auth",
          "image": "hccvn-auth-service:latest",
          "imagePullPolicy": "IfNotPresent",
          "env": [
            {"name": "ENV", "value": "production"},
            {"name": "PORT", "value": "8001"},
            {"name": "POSTGRES_HOST", "value": "host.docker.internal"},
            {"name": "POSTGRES_PORT", "value": "5432"},
            {"name": "POSTGRES_DB", "value": "hccvn_db"},
            {"name": "POSTGRES_USER", "value": "postgres"},
            {"name": "POSTGRES_PASSWORD", "valueFrom": {"secretKeyRef": {"name": "postgres-credentials", "key": "password"}}}
          ]
        }]
      }
    }
  }
}'

# Update user service
Write-Host "`n2. Updating user service..." -ForegroundColor Yellow
kubectl patch deployment hccvn-hccvn-user -n hccvn-prod --type='strategic' -p='{
  "spec": {
    "template": {
      "spec": {
        "containers": [{
          "name": "user",
          "image": "hccvn-user-service:latest",
          "imagePullPolicy": "IfNotPresent",
          "env": [
            {"name": "ENV", "value": "production"},
            {"name": "PORT", "value": "8002"},
            {"name": "POSTGRES_HOST", "value": "host.docker.internal"},
            {"name": "POSTGRES_PORT", "value": "5432"},
            {"name": "POSTGRES_DB", "value": "hccvn_db"},
            {"name": "POSTGRES_USER", "value": "postgres"},
            {"name": "POSTGRES_PASSWORD", "valueFrom": {"secretKeyRef": {"name": "postgres-credentials", "key": "password"}}}
          ]
        }]
      }
    }
  }
}'

# Update data-ingestion service
Write-Host "`n3. Updating data-ingestion service..." -ForegroundColor Yellow
kubectl patch deployment hccvn-hccvn-dataingestion -n hccvn-prod --type='strategic' -p='{
  "spec": {
    "template": {
      "spec": {
        "containers": [{
          "name": "dataingestion",
          "image": "hccvn-data-ingestion-service:latest",
          "imagePullPolicy": "IfNotPresent",
          "env": [
            {"name": "ENV", "value": "production"},
            {"name": "INGESTION_PORT", "value": "8003"},
            {"name": "POSTGRES_HOST", "value": "host.docker.internal"},
            {"name": "POSTGRES_PORT", "value": "5432"},
            {"name": "POSTGRES_DB", "value": "hccvn_db"},
            {"name": "POSTGRES_USER", "value": "postgres"},
            {"name": "POSTGRES_PASSWORD", "valueFrom": {"secretKeyRef": {"name": "postgres-credentials", "key": "password"}}},
            {"name": "MONGO_URI", "value": "mongodb://mongoadmin:mongo123@host.docker.internal:27017/hccvn_ai?authSource=admin"}
          ]
        }]
      }
    }
  }
}'

# Update gateway service
Write-Host "`n4. Updating gateway service..." -ForegroundColor Yellow
kubectl patch deployment hccvn-hccvn-gateway -n hccvn-prod --type='strategic' -p='{
  "spec": {
    "template": {
      "spec": {
        "containers": [{
          "name": "gateway",
          "image": "hccvn-gateway-service:latest",
          "imagePullPolicy": "IfNotPresent"
        }]
      }
    }
  }
}'

Write-Host "`n✅ All services updated!" -ForegroundColor Green
Write-Host "`nWaiting 20 seconds for pods to start..." -ForegroundColor Yellow
Start-Sleep -Seconds 20

Write-Host "`nCurrent pod status:" -ForegroundColor Cyan
kubectl get pods -n hccvn-prod | Select-String -Pattern "auth|user|gateway|ingestion"
