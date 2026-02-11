# Phase 7: 24-Hour Stabilization Monitoring Script
# Purpose: Continuous monitoring and verification of production deployment
# Interval: Every 30 minutes for 24 hours
# Author: HCCVN Deployment Team
# Date: January 27, 2026

param(
    [int]$IntervalMinutes = 30,
    [int]$DurationHours = 24,
    [string]$Namespace = "hccvn-prod"
)

$StartTime = Get-Date
$EndTime = $StartTime.AddHours($DurationHours)
$MonitoringLog = "d:\HCCVN-AI\PHASE_7_MONITORING_LOG.txt"
$IterationCount = 0

# Initialize log
@"
====================================================================
PHASE 7: 24-HOUR STABILIZATION MONITORING LOG
====================================================================
Start Time: $StartTime
End Time: $EndTime
Namespace: $Namespace
Monitoring Interval: $IntervalMinutes minutes
Duration: $DurationHours hours

====================================================================

"@ | Out-File -FilePath $MonitoringLog -Encoding UTF8

function Get-DeploymentStatus {
    param([string]$Namespace)
    
    # Get pod status
    $pods = kubectl get pods -n $Namespace -o json | ConvertFrom-Json
    $running_count = 0
    $total_restarts = 0
    
    foreach ($pod in $pods.items) {
        if ($pod.status.phase -eq "Running") { $running_count++ }
        if ($pod.status.containerStatuses) {
            foreach ($container in $pod.status.containerStatuses) {
                $total_restarts += $container.restartCount
            }
        }
    }
    
    return @{
        TotalPods = $pods.items.Count
        RunningPods = $running_count
        TotalRestarts = $total_restarts
        Timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss UTC"
    }
}

function Test-ServiceHealth {
    param([string]$Namespace)
    
    $services = kubectl get svc -n $Namespace -o json | ConvertFrom-Json
    $healthy = 0
    
    foreach ($svc in $services.items) {
        if ($svc.spec.clusterIP -and $svc.spec.clusterIP -ne "None") {
            $healthy++
        }
    }
    
    return @{
        TotalServices = $services.items.Count
        HealthyServices = $healthy
        Timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss UTC"
    }
}

function Check-PodErrors {
    param([string]$Namespace)
    
    $events = kubectl get events -n $Namespace -o json | ConvertFrom-Json
    $errors = @()
    
    foreach ($event in $events.items) {
        if ($event.type -eq "Warning" -or $event.type -eq "Error") {
            $errors += @{
                Type = $event.type
                Reason = $event.reason
                Message = $event.message
                Count = $event.count
            }
        }
    }
    
    return $errors
}

# Monitoring loop
while ((Get-Date) -lt $EndTime) {
    $IterationCount++
    $CurrentTime = Get-Date -Format "yyyy-MM-dd HH:mm:ss UTC"
    
    # Get current status
    $deployment_status = Get-DeploymentStatus -Namespace $Namespace
    $service_health = Test-ServiceHealth -Namespace $Namespace
    $pod_errors = Check-PodErrors -Namespace $Namespace
    
    # Log iteration
    $log_entry = @"

====================================================================
MONITORING ITERATION #$IterationCount - $CurrentTime
====================================================================

POD STATUS:
  Total Pods: $($deployment_status.TotalPods)
  Running: $($deployment_status.RunningPods)
  Total Restarts: $($deployment_status.TotalRestarts)
  Status: $(if ($deployment_status.RunningPods -eq $deployment_status.TotalPods) { 'HEALTHY' } else { 'DEGRADED' })

SERVICE STATUS:
  Total Services: $($service_health.TotalServices)
  Healthy: $($service_health.HealthyServices)
  Status: $(if ($service_health.HealthyServices -eq $service_health.TotalServices) { 'HEALTHY' } else { 'DEGRADED' })

ERROR TRACKING:
  Critical Issues: $(($pod_errors | Where-Object { $_.Type -eq "Error" }).Count)
  Warnings: $(($pod_errors | Where-Object { $_.Type -eq "Warning" }).Count)

RECENT EVENTS:
"@
    
    if ($pod_errors.Count -gt 0) {
        foreach ($error in $pod_errors | Select-Object -First 5) {
            $log_entry += "`n  [$($error.Type)] $($error.Reason): $($error.Message)"
        }
    } else {
        $log_entry += "`n  No errors detected"
    }
    
    # Append to log
    $log_entry | Out-File -FilePath $MonitoringLog -Encoding UTF8 -Append
    
    # Wait for next interval
    if ((Get-Date) -lt $EndTime) {
        Write-Host "[$CurrentTime] Iteration #$IterationCount - Pods: $($deployment_status.RunningPods)/$($deployment_status.TotalPods), Services: $($service_health.HealthyServices)/$($service_health.TotalServices), Errors: $($pod_errors.Count)"
        Start-Sleep -Seconds ($IntervalMinutes * 60)
    }
}

# Final summary
$final_status = Get-DeploymentStatus -Namespace $Namespace
$final_services = Test-ServiceHealth -Namespace $Namespace

$summary = @"

====================================================================
PHASE 7: 24-HOUR MONITORING COMPLETE
====================================================================
End Time: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss UTC')
Total Iterations: $IterationCount
Monitoring Duration: $DurationHours hours

FINAL STATUS:
  Pods Running: $($final_status.RunningPods)/$($final_status.TotalPods)
  Services Healthy: $($final_services.HealthyServices)/$($final_services.TotalServices)
  Total Pod Restarts: $($final_status.TotalRestarts)

DEPLOYMENT STATUS: $(if ($final_status.RunningPods -eq $final_status.TotalPods -and $final_status.TotalRestarts -eq 0) { 'STABLE - PRODUCTION READY' } else { 'DEGRADED - INVESTIGATION REQUIRED' })

====================================================================
"@

$summary | Out-File -FilePath $MonitoringLog -Encoding UTF8 -Append
Write-Host $summary
Write-Host "Monitoring log saved to: $MonitoringLog"
